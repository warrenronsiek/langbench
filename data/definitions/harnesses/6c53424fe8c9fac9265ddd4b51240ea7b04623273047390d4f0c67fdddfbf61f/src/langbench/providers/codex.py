# @feature providers
# @spec docs/features/providers.md
# @entrypoint CodexSession
# @boundary Version-pinned Codex JSON-RPC and cumulative thread accounting are external protocols.
"""Use managed ChatGPT login while all specimen execution stays in the Docker harness."""

import hashlib
import json
import os
import re
import selectors
import shutil
import subprocess
import time
from collections import deque
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

from pydantic import BaseModel, Field, JsonValue, ValidationError

from langbench.providers.api import (
    JUDGE_PROMPT,
    SHELL_SCHEMA,
    SOURCE_PROMPT,
    SOURCE_SCHEMA,
    SYSTEM_PROMPT,
    TOOL_DESCRIPTION,
    CodexRuntime,
    ModelConfig,
    ProviderError,
    Purpose,
    ShellInput,
    ToolCall,
    ToolResult,
    Turn,
    Usage,
)


class RpcMessage(BaseModel):
    id: int | str | None = None
    method: str | None = None
    params: dict[str, JsonValue] = Field(default_factory=dict)
    result: dict[str, JsonValue] | None = None
    error: JsonValue = None


class Account(BaseModel):
    type: str


class AccountReply(BaseModel):
    account: Account | None = None


class McpServer(BaseModel):
    name: str
    tools: dict[str, JsonValue] = Field(default_factory=dict)
    runtimeStatus: str | None = None


class McpInventory(BaseModel):
    data: tuple[McpServer, ...]
    nextCursor: str | None = None


class Skill(BaseModel):
    name: str
    enabled: bool = True


class SkillGroup(BaseModel):
    skills: tuple[Skill, ...] = ()
    errors: tuple[JsonValue, ...] = ()


class SkillInventory(BaseModel):
    data: tuple[SkillGroup, ...]


class ThreadIdentity(BaseModel):
    id: str


class ThreadReply(BaseModel):
    thread: ThreadIdentity
    model: str
    instructionSources: tuple[str, ...] = ()
    runtimeWorkspaceRoots: tuple[str, ...] = ()


class DynamicCall(BaseModel):
    callId: str
    tool: str
    arguments: JsonValue


class Item(BaseModel):
    type: str
    text: str = ""
    phase: str | None = None


class FinishedTurn(BaseModel):
    status: Literal["completed", "failed", "interrupted"]


class CumulativeUsage(BaseModel):
    inputTokens: int = Field(ge=0)
    outputTokens: int = Field(ge=0)
    cachedInputTokens: int = Field(ge=0)
    cacheWriteInputTokens: int = Field(default=0, ge=0)
    reasoningOutputTokens: int = Field(ge=0)
    totalTokens: int = Field(ge=0)

    def usage(self) -> Usage:
        if self.totalTokens != self.inputTokens + self.outputTokens:
            raise ValueError("inconsistent Codex token totals")
        return Usage(
            input=self.inputTokens,
            output=self.outputTokens,
            cached_input=self.cachedInputTokens,
            cache_write_input=self.cacheWriteInputTokens,
            reasoning_output=self.reasoningOutputTokens,
        )


def runtime_identity() -> CodexRuntime:
    """Identify the installed executable without reading stored authentication."""
    executable = shutil.which("codex")
    if executable is None:
        raise ProviderError("Codex executable unavailable")
    try:
        path = Path(executable).resolve(strict=True)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        result = subprocess.run(
            [str(path), "--version"], capture_output=True, text=True, check=False, timeout=10
        )
        if result.returncode != 0:
            raise ProviderError("Codex version check failed")
        return CodexRuntime(version=result.stdout.strip(), sha256=digest)
    except (OSError, subprocess.SubprocessError, ValidationError):
        raise ProviderError("Codex runtime inspection failed") from None


class CodexSession:
    def __init__(self, config: ModelConfig, purpose: Purpose = Purpose.IMPLEMENT) -> None:
        self.config = config
        self.trace: list[JsonValue] = []
        self._purpose = purpose
        self._directory: TemporaryDirectory[str] | None = None
        self._process: subprocess.Popen[bytes] | None = None
        self._selector: selectors.BaseSelector | None = None
        self._buffer = bytearray()
        self._lines: deque[bytes] = deque()
        self._sequence = 0
        self._thread: str | None = None
        self._pending: tuple[int | str, str] | None = None
        self._cumulative: Usage | None = None
        self._reported_cumulative: Usage | None = None
        self._finished = False

    def preflight(self) -> None:
        if self._thread is not None:
            return
        try:
            if runtime_identity() != self.config.codex:
                raise ProviderError("Codex runtime changed after experiment freeze")
            self._directory = TemporaryDirectory(prefix="langbench-codex-")
            self._launch((), ())
            servers, skills = self._inventory()
            self._stop_process()
            self._launch(
                tuple(server.name for server in servers), tuple(skill.name for skill in skills)
            )
            assert self._directory is not None
            parameters: dict[str, JsonValue] = {
                "model": self.config.model,
                "serviceTier": "default",
                "cwd": self._directory.name,
                "ephemeral": True,
                "approvalPolicy": "never",
                "sandbox": "read-only",
                "environments": [],
                "runtimeWorkspaceRoots": [],
                "selectedCapabilityRoots": [],
                "allowProviderModelFallback": False,
                "baseInstructions": {
                    Purpose.IMPLEMENT: SYSTEM_PROMPT,
                    Purpose.ASSESS: JUDGE_PROMPT,
                    Purpose.SUBMIT_SOURCE: SOURCE_PROMPT,
                }[self._purpose],
                "developerInstructions": "",
                "dynamicTools": [
                    {
                        "type": "function",
                        "name": "langbench_shell",
                        "description": TOOL_DESCRIPTION,
                        "inputSchema": SHELL_SCHEMA,
                    }
                ]
                if self._purpose == Purpose.IMPLEMENT
                else [],
            }
            self.trace.append({"thread_start": parameters})
            thread = ThreadReply.model_validate(self._request("thread/start", parameters))
            if thread.model != self.config.model:
                raise ProviderError("Codex selected a different model")
            if thread.instructionSources or thread.runtimeWorkspaceRoots:
                raise ProviderError("Codex context suppression could not be verified")
            self._thread = thread.thread.id
            verified_servers, verified_skills = self._inventory()
            if any(
                server.tools or server.runtimeStatus != "disabled" for server in verified_servers
            ):
                raise ProviderError("Codex MCP suppression could not be verified")
            if any(skill.enabled for skill in verified_skills):
                raise ProviderError("Codex skill suppression could not be verified")
            self.trace.append(
                {
                    "preflight": {
                        "auth_type": "chatgpt",
                        "callable_mcp_tools": 0,
                        "enabled_skills": 0,
                        "instruction_sources": 0,
                        "model": thread.model,
                    }
                }
            )
        except (OSError, subprocess.SubprocessError, ValidationError, ValueError) as error:
            self.close()
            raise ProviderError(f"Codex startup failed ({type(error).__name__})") from None
        except ProviderError:
            self.close()
            raise

    def _launch(self, server_names: tuple[str, ...], skill_names: tuple[str, ...]) -> None:
        assert self._directory is not None
        overrides = {
            "model_provider": '"openai"',
            "forced_login_method": '"chatgpt"',
            "mcp_servers": "{}",
            "project_doc_max_bytes": "0",
            "skills.include_instructions": "false",
            "skills.bundled.enabled": "false",
            "cloud.skills.enabled": "false",
            "orchestrator.mcp.enabled": "false",
            "features.skip_host_skill_discovery": "true",
            "features.code_mode_host": "true",
            "web_search": '"disabled"',
            "tools.update_plan.enabled": "false",
            "tools.experimental_request_user_input.enabled": "false",
            "include_apps_instructions": "false",
            "include_permissions_instructions": "false",
            "include_collaboration_mode_instructions": "false",
        }
        for feature in (
            "hooks",
            "apps",
            "plugins",
            "remote_plugin",
            "memories",
            "multi_agent",
            "multi_agent_v2",
            "shell_tool",
            "unified_exec",
            "view_image",
            "browser_use",
            "browser_use_external",
            "computer_use",
            "image_generation",
            "skill_search",
            "skill_mcp_dependency_install",
            "code_mode",
            "tool_suggest",
            "workspace_dependencies",
            "goals",
            "sleep_tool",
            "unbounded_connection_retries",
        ):
            overrides["features." + feature] = "false"
        for name in server_names:
            if re.fullmatch(r"[A-Za-z0-9_-]+", name) is None:
                raise ProviderError("Codex MCP name cannot be safely overridden")
            overrides["mcp_servers." + name + ".enabled"] = "false"
        overrides["skills.config"] = (
            "["
            + ",".join(
                "{name=" + json.dumps(name) + ",enabled=false}" for name in sorted(set(skill_names))
            )
            + "]"
        )
        arguments = ["codex", "app-server", "--stdio", "--strict-config"]
        for name, value in overrides.items():
            arguments.extend(("-c", name + "=" + value))
        environment = {
            name: os.environ[name]
            for name in ("HOME", "PATH", "USER", "LOGNAME", "TMPDIR", "SHELL", "CODEX_HOME")
            if name in os.environ
        }
        self._process = subprocess.Popen(
            arguments,
            cwd=self._directory.name,
            env=environment,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        assert self._process.stdout is not None and self._process.stderr is not None
        self._selector = selectors.DefaultSelector()
        self._selector.register(self._process.stdout, selectors.EVENT_READ, "stdout")
        self._selector.register(self._process.stderr, selectors.EVENT_READ, "stderr")
        self._buffer.clear()
        self._lines.clear()
        self._request(
            "initialize",
            {
                "clientInfo": {"name": "langbench", "title": "LangBench", "version": "0.1.0"},
                "capabilities": {"experimentalApi": True},
            },
        )
        self._send({"method": "initialized", "params": {}})
        account = AccountReply.model_validate(
            self._request("account/read", {"refreshToken": False})
        )
        if account.account is None or account.account.type != "chatgpt":
            raise ProviderError("Codex managed ChatGPT authentication is required")

    def _inventory(self) -> tuple[tuple[McpServer, ...], tuple[Skill, ...]]:
        servers: list[McpServer] = []
        cursor: str | None = None
        for _ in range(16):
            parameters: dict[str, JsonValue] = {"cursor": cursor, "limit": 100}
            if self._thread is not None:
                parameters["threadId"] = self._thread
            page = McpInventory.model_validate(self._request("mcpServerStatus/list", parameters))
            servers.extend(page.data)
            cursor = page.nextCursor
            if cursor is None:
                break
        else:
            raise ProviderError("Codex MCP inventory exceeds preflight bound")
        assert self._directory is not None
        inventory = SkillInventory.model_validate(
            self._request("skills/list", {"cwds": [self._directory.name], "forceReload": True})
        )
        if any(group.errors for group in inventory.data):
            raise ProviderError("Codex skill suppression inventory is incomplete")
        return tuple(servers), tuple(skill for group in inventory.data for skill in group.skills)

    def _send(self, packet: dict[str, JsonValue]) -> None:
        if self._process is None or self._process.stdin is None:
            raise ProviderError("Codex process unavailable")
        try:
            self._process.stdin.write((json.dumps(packet) + "\n").encode())
            self._process.stdin.flush()
        except OSError:
            raise ProviderError("Codex pipe write failed") from None

    def _receive(self, deadline: float) -> RpcMessage:
        assert self._selector is not None
        while not self._lines:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ProviderError("Codex response deadline exceeded")
            for key, _ in self._selector.select(min(remaining, 0.1)):
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    self._selector.unregister(key.fileobj)
                    continue
                if key.data == "stderr":
                    continue  # Remote/configuration error text must not expose stored credentials.
                self._buffer.extend(chunk)
                if len(self._buffer) > 4_194_304:
                    raise ProviderError("Codex protocol message exceeds size limit")
                while b"\n" in self._buffer:
                    line, _, rest = self._buffer.partition(b"\n")
                    self._buffer = bytearray(rest)
                    self._lines.append(bytes(line))
            if not self._selector.get_map() and not self._lines:
                raise ProviderError("Codex process exited before completing its response")
        try:
            return RpcMessage.model_validate_json(self._lines.popleft())
        except ValidationError:
            raise ProviderError("Codex returned an invalid protocol message") from None

    def _request(self, method: str, parameters: dict[str, JsonValue]) -> dict[str, JsonValue]:
        self._sequence += 1
        identifier = self._sequence
        self._send({"id": identifier, "method": method, "params": parameters})
        deadline = time.monotonic() + 20
        while True:
            packet = self._receive(deadline)
            if packet.id == identifier:
                if packet.error is not None or packet.result is None:
                    raise ProviderError("Codex metadata request failed")
                return packet.result
            if packet.id is not None and packet.method is not None:
                raise ProviderError("Codex requested a capability during preflight")

    def turn(
        self, prompt: str, results: tuple[ToolResult, ...], max_output: int | None, timeout: float
    ) -> Turn:
        if max_output is not None:
            raise ProviderError("Codex does not support a per-response output-token cap")
        self.preflight()
        if self._finished and self._purpose != Purpose.SUBMIT_SOURCE:
            raise ProviderError("Codex turn already finished")
        deadline = time.monotonic() + timeout
        try:
            if self._pending is not None:
                rpc_id, call_id = self._pending
                if len(results) != 1 or results[0].id != call_id or prompt:
                    raise ProviderError("Codex expected the pending tool result")
                packet: dict[str, JsonValue] = {
                    "id": rpc_id,
                    "result": {
                        "contentItems": [{"type": "inputText", "text": results[0].output}],
                        "success": True,
                    },
                }
                self._pending = None
            else:
                if results:
                    raise ProviderError("Codex has no pending tool call")
                self._sequence += 1
                packet = {
                    "id": self._sequence,
                    "method": "turn/start",
                    "params": {
                        "threadId": self._thread,
                        "input": [{"type": "text", "text": prompt}],
                        "environments": [],
                        "runtimeWorkspaceRoots": [],
                        "model": self.config.model,
                        "serviceTier": "default",
                        "effort": self.config.reasoning_effort,
                    },
                }
                if self._purpose == Purpose.SUBMIT_SOURCE:
                    parameters = packet["params"]
                    assert isinstance(parameters, dict)
                    parameters["outputSchema"] = SOURCE_SCHEMA
            self.trace.append({"request": packet})
            self._send(packet)
            text: list[str] = []
            usage_observed = False
            while True:
                message = self._receive(deadline)
                if message.method and message.method.startswith("account/"):
                    continue
                if message.error is not None:
                    code = message.error.get("code") if isinstance(message.error, dict) else None
                    self.trace.append(
                        {"rpc_error": {"code": code if isinstance(code, int) else None}}
                    )
                    raise ProviderError("Codex model request failed")
                if message.method == "turn/completed":
                    completed = message.params.get("turn")
                    if isinstance(completed, dict) and completed.get("error") is not None:
                        message = message.model_copy(
                            update={
                                "params": {
                                    **message.params,
                                    "turn": {**completed, "error": {"omitted": True}},
                                }
                            }
                        )
                self.trace.append({"event": message.model_dump(mode="json", exclude_none=True)})
                if message.method == "model/rerouted":
                    raise ProviderError("Codex rerouted the requested model")
                if message.method == "thread/tokenUsage/updated":
                    usage = message.params.get("tokenUsage")
                    if not isinstance(usage, dict):
                        raise ProviderError("Codex returned invalid token accounting")
                    self._cumulative = CumulativeUsage.model_validate(usage.get("total")).usage()
                    usage_observed = True
                elif message.method == "item/tool/call":
                    if message.id is None or self._purpose != Purpose.IMPLEMENT:
                        raise ProviderError("Codex requested an unexpected tool")
                    call = DynamicCall.model_validate(message.params)
                    if call.tool != "langbench_shell":
                        raise ProviderError("Codex requested an unexpected tool")
                    self._pending = (message.id, call.callId)
                    try:
                        arguments = ShellInput.model_validate(call.arguments)
                        tool = ToolCall(id=call.callId, name="shell", **arguments.model_dump())
                    except ValidationError:
                        tool = ToolCall(
                            id=call.callId, name="shell", error="expected shell(command, stdin)"
                        )
                    return Turn(
                        text="\n".join(text),
                        calls=(tool,),
                        usage=None,
                        model=self.config.model,
                        stop="tool_use",
                        termination="tool_use",
                        cumulative_tokens=self._cumulative.total if self._cumulative else None,
                    )
                elif message.method in ("item/started", "item/completed"):
                    item = Item.model_validate(message.params.get("item"))
                    if item.type not in (
                        "userMessage",
                        "agentMessage",
                        "reasoning",
                        "dynamicToolCall",
                        "contextCompaction",
                        "functionCallOutput",
                        "plan",
                    ):
                        raise ProviderError("Codex emitted an unexpected native capability event")
                    if message.method == "item/completed" and item.type == "agentMessage":
                        if self._purpose == Purpose.SUBMIT_SOURCE and item.phase == "commentary":
                            continue
                        text.append(item.text)
                elif message.method == "turn/completed":
                    ended = FinishedTurn.model_validate(message.params.get("turn"))
                    self._finished = True
                    reported_usage = self._cumulative
                    if self._purpose == Purpose.SUBMIT_SOURCE:
                        if not usage_observed:
                            reported_usage = None
                        elif self._cumulative is not None:
                            previous = self._reported_cumulative
                            if previous is not None:
                                reported_usage = Usage(
                                    input=self._cumulative.input - previous.input,
                                    output=self._cumulative.output - previous.output,
                                    cached_input=(self._cumulative.cached_input or 0)
                                    - (previous.cached_input or 0),
                                    cache_write_input=self._cumulative.cache_write_input
                                    - previous.cache_write_input,
                                    reasoning_output=(self._cumulative.reasoning_output or 0)
                                    - (previous.reasoning_output or 0),
                                )
                            self._reported_cumulative = self._cumulative
                    return Turn(
                        text="\n".join(text),
                        calls=(),
                        usage=reported_usage,
                        model=self.config.model,
                        stop=ended.status,
                        termination="complete" if ended.status == "completed" else "provider_error",
                        cumulative_tokens=self._cumulative.total if self._cumulative else None,
                    )
                elif message.id is not None and message.method is not None:
                    raise ProviderError("Codex requested an unexpected client capability")
        except (OSError, ValidationError, ValueError):
            raise ProviderError("Codex turn transport or envelope failure") from None

    def _stop_process(self) -> None:
        process, self._process = self._process, None
        if process is not None:
            try:
                if process.poll() is None:
                    process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)
            except (OSError, subprocess.SubprocessError):
                self.trace.append({"cleanup": "Codex child cleanup could not be verified"})
            finally:
                for stream in (process.stdin, process.stdout, process.stderr):
                    if stream is not None:
                        try:
                            stream.close()
                        except OSError:
                            self.trace.append({"cleanup": "Codex pipe cleanup failed"})
        if self._selector is not None:
            self._selector.close()
            self._selector = None

    def close(self) -> None:
        self._stop_process()
        if self._directory is not None:
            try:
                self._directory.cleanup()
            except OSError:
                self.trace.append({"cleanup": "Codex temporary directory cleanup failed"})
            self._directory = None
