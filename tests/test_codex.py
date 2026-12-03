# @feature providers
# @spec docs/features/providers.md
# @boundary A scripted JSON-RPC child exercises Codex without subprocesses or credentials.
import json
import os

import pytest

from langbench.providers.api import CodexRuntime, ModelConfig, ProviderError, Purpose, ToolResult


class ScriptedInput:
    def __init__(self, child: "ScriptedChild") -> None:
        self.child = child

    def write(self, data: bytes) -> int:
        self.child.receive(json.loads(data))
        return len(data)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        pass


class ScriptedChild:
    def __init__(
        self,
        index: int,
        refuse_suppression: bool = False,
        native: str | None = None,
        failure: str | None = None,
    ) -> None:
        self.index = index
        self.refuse_suppression = refuse_suppression
        self.native = native
        self.failure = failure
        out_read, self.out_write = os.pipe()
        err_read, self.err_write = os.pipe()
        self.stdout = os.fdopen(out_read, "rb")
        self.stderr = os.fdopen(err_read, "rb")
        self.stdin = ScriptedInput(self)
        self.returncode: int | None = None
        self.messages: list[dict[str, object]] = []

    def emit(self, message: dict[str, object]) -> None:
        os.write(self.out_write, (json.dumps(message) + "\n").encode())

    def receive(self, message: dict[str, object]) -> None:
        self.messages.append(message)
        method = message.get("method")
        result: object = {}
        if method == "initialized":
            return
        if method == "initialize":
            result = {"userAgent": "fake-codex"}
        elif method == "account/read":
            result = {"account": {"type": "chatgpt", "email": "private@example.invalid"}}
        elif method == "mcpServerStatus/list":
            result = {
                "data": [
                    {
                        "name": "private-mcp",
                        "runtimeStatus": None if self.index == 0 else "disabled",
                        "tools": {"hidden": {}} if self.index == 0 else {},
                    }
                ],
                "nextCursor": None,
            }
        elif method == "skills/list":
            result = {
                "data": [
                    {
                        "skills": [
                            {
                                "name": "private-skill",
                                "enabled": self.index == 0 or self.refuse_suppression,
                            }
                        ],
                        "errors": [],
                    }
                ]
            }
        elif method == "thread/start":
            params = message["params"]
            assert isinstance(params, dict)
            assert params["environments"] == []
            assert params["allowProviderModelFallback"] is False
            assert params["serviceTier"] == "default"
            result = {
                "thread": {"id": "fake-thread"},
                "model": "fake-model",
                "instructionSources": [],
                "runtimeWorkspaceRoots": [],
            }
        elif method == "turn/start":
            params = message["params"]
            assert isinstance(params, dict) and params["environments"] == []
            assert params["serviceTier"] == "default"
            self.emit({"id": message["id"], "result": {"turn": {"id": "fake-turn"}}})
            if self.failure == "rpc":
                self.emit(
                    {"id": message["id"], "error": {"code": -32603, "message": "private-secret"}}
                )
                return
            if self.failure == "turn":
                self.emit(
                    {
                        "method": "turn/completed",
                        "params": {
                            "turn": {
                                "status": "failed",
                                "error": {"code": "server_error", "message": "private-secret"},
                            }
                        },
                    }
                )
                return
            if self.native:
                self.emit({"method": "item/started", "params": {"item": {"type": self.native}}})
            else:
                self.emit(
                    {
                        "id": "server-call",
                        "method": "item/tool/call",
                        "params": {
                            "callId": "call-one",
                            "tool": "langbench_shell",
                            "arguments": {"command": "cat solution.py", "stdin": ""},
                        },
                    }
                )
            return
        elif message.get("id") == "server-call":
            self.emit(
                {
                    "method": "thread/tokenUsage/updated",
                    "params": {
                        "tokenUsage": {
                            "total": {
                                "inputTokens": 150,
                                "outputTokens": 50,
                                "cachedInputTokens": 40,
                                "cacheWriteInputTokens": 10,
                                "reasoningOutputTokens": 20,
                                "totalTokens": 200,
                            }
                        }
                    },
                }
            )
            self.emit(
                {
                    "method": "item/completed",
                    "params": {"item": {"type": "agentMessage", "text": "Done"}},
                }
            )
            self.emit(
                {
                    "method": "turn/completed",
                    "params": {"turn": {"status": "completed", "error": None}},
                }
            )
            return
        self.emit({"id": message["id"], "result": result})

    def poll(self) -> int | None:
        return self.returncode

    def terminate(self) -> None:
        if self.returncode is None:
            self.returncode = 0
            os.close(self.out_write)
            os.close(self.err_write)

    def kill(self) -> None:
        self.terminate()

    def wait(self, timeout: float | None = None) -> int:
        return self.returncode or 0


@pytest.fixture
def codex_config() -> ModelConfig:
    return ModelConfig(
        provider="codex",
        model="fake-model",
        reasoning_effort="medium",
        codex=CodexRuntime(version="codex-cli 0.162.1", sha256="a" * 64),
    )


def test_codex_relays_only_dynamic_shell_and_counts_final_usage_once(
    codex_config: ModelConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    import subprocess

    from langbench.providers import codex

    children: list[ScriptedChild] = []
    environments: list[object] = []

    def spawn(args: list[str], **kwargs: object) -> ScriptedChild:
        environments.append(kwargs["env"])
        child = ScriptedChild(len(children))
        children.append(child)
        assert 'model_provider="openai"' in args
        assert "features.code_mode_host=true" in args
        assert "features.code_mode=false" in args
        assert not any(value.startswith("code_mode.enabled=") for value in args)
        if len(children) == 2:
            assert "mcp_servers.private-mcp.enabled=false" in args
            assert any("private-skill" in value for value in args)
        return child

    monkeypatch.setattr(subprocess, "Popen", spawn)
    monkeypatch.setattr(codex, "runtime_identity", lambda: codex_config.codex)
    monkeypatch.setenv("OPENAI_API_KEY", "never-forward-this")
    session = codex.CodexSession(codex_config)
    assert children == [], "construction must not perform I/O before attempt persistence"
    try:
        first = session.turn("Implement TASK.md", (), None, 3)
        assert first.calls[0].command == "cat solution.py"
        assert first.usage is None and first.termination == "tool_use"
        second = session.turn("", (ToolResult(id="call-one", output="public source"),), None, 3)
        assert second.text == "Done" and second.termination == "complete"
        assert second.usage is not None and second.usage.total == 200
        assert second.usage.cached_input == 40 and second.usage.cache_write_input == 10
        assert "private@example.invalid" not in json.dumps(session.trace)
        assert "never-forward-this" not in json.dumps(environments)
    finally:
        session.close()
    assert len(children) == 2
    assert all(child.poll() is not None for child in children)
    assert any(
        message.get("method") == "mcpServerStatus/list"
        and isinstance(parameters := message.get("params"), dict)
        and parameters.get("threadId") == "fake-thread"
        for message in children[-1].messages
    )


def test_codex_suppression_failure_prevents_inference_and_closes_children(
    codex_config: ModelConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    import subprocess

    from langbench.providers import codex

    children: list[ScriptedChild] = []

    def spawn(args: list[str], **kwargs: object) -> ScriptedChild:
        child = ScriptedChild(len(children), refuse_suppression=True)
        children.append(child)
        return child

    monkeypatch.setattr(subprocess, "Popen", spawn)
    monkeypatch.setattr(codex, "runtime_identity", lambda: codex_config.codex)
    session = codex.CodexSession(codex_config, Purpose.ASSESS)
    try:
        with pytest.raises(ProviderError, match="suppression"):
            session.preflight()
    finally:
        session.close()
    assert not any(
        message.get("method") == "turn/start" for child in children for message in child.messages
    )
    assert all(child.poll() is not None for child in children)


def test_codex_runtime_drift_fails_before_starting_child(
    codex_config: ModelConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.providers import codex

    monkeypatch.setattr(
        codex,
        "runtime_identity",
        lambda: CodexRuntime(version="different-version", sha256="b" * 64),
    )
    session = codex.CodexSession(codex_config)
    with pytest.raises(ProviderError, match="runtime changed"):
        session.preflight()
    session.close()


@pytest.mark.parametrize(
    "native_type",
    ["commandExecution", "browserAction", "computerUse", "imageGeneration", "unknownFutureAction"],
)
def test_codex_unexpected_native_event_is_a_provider_failure(
    codex_config: ModelConfig, monkeypatch: pytest.MonkeyPatch, native_type: str
) -> None:
    import subprocess

    from langbench.providers import codex

    children: list[ScriptedChild] = []

    def spawn(args: list[str], **kwargs: object) -> ScriptedChild:
        child = ScriptedChild(len(children), native=native_type)
        children.append(child)
        return child

    monkeypatch.setattr(subprocess, "Popen", spawn)
    monkeypatch.setattr(codex, "runtime_identity", lambda: codex_config.codex)
    session = codex.CodexSession(codex_config)
    try:
        with pytest.raises(ProviderError, match="native"):
            session.turn("Implement TASK.md", (), None, 0.02)
    finally:
        session.close()


def test_codex_close_does_not_replace_attempt_outcome_with_pipe_cleanup_error(
    codex_config: ModelConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    import subprocess

    from langbench.providers import codex

    children: list[ScriptedChild] = []

    def spawn(args: list[str], **kwargs: object) -> ScriptedChild:
        child = ScriptedChild(len(children))
        children.append(child)
        return child

    monkeypatch.setattr(subprocess, "Popen", spawn)
    monkeypatch.setattr(codex, "runtime_identity", lambda: codex_config.codex)
    session = codex.CodexSession(codex_config)
    session.preflight()

    def broken_close() -> None:
        raise BrokenPipeError("a child pipe closed before cleanup")

    monkeypatch.setattr(children[-1].stdin, "close", broken_close)
    session.close()
    session.close()
    assert any(isinstance(entry, dict) and "cleanup" in entry for entry in session.trace)


@pytest.mark.parametrize("failure", ["rpc", "turn"])
def test_codex_does_not_retain_provider_error_bodies(
    codex_config: ModelConfig, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    import subprocess

    from langbench.providers import codex

    children: list[ScriptedChild] = []

    def spawn(args: list[str], **kwargs: object) -> ScriptedChild:
        child = ScriptedChild(len(children), failure=failure)
        children.append(child)
        return child

    monkeypatch.setattr(subprocess, "Popen", spawn)
    monkeypatch.setattr(codex, "runtime_identity", lambda: codex_config.codex)
    session = codex.CodexSession(codex_config)
    try:
        if failure == "rpc":
            with pytest.raises(ProviderError):
                session.turn("Implement TASK.md", (), None, 3)
        else:
            assert session.turn("Implement TASK.md", (), None, 3).termination == "provider_error"
        assert "private-secret" not in json.dumps(session.trace)
    finally:
        session.close()


@pytest.mark.parametrize(
    ("purpose", "field"),
    [
        (Purpose.SUBMIT_SOURCE, "source"),
        (Purpose.SUBMIT_EDITS, "edits"),
    ],
)
def test_codex_source_revisions_have_no_tools_and_report_nonoverlapping_usage(
    codex_config: ModelConfig, monkeypatch: pytest.MonkeyPatch, purpose: Purpose, field: str
) -> None:
    import subprocess

    from langbench.providers import codex

    class SourceChild(ScriptedChild):
        revision = 0

        def receive(self, message: dict[str, object]) -> None:
            if message.get("method") == "thread/start":
                parameters = message["params"]
                assert isinstance(parameters, dict) and parameters["dynamicTools"] == []
            if message.get("method") == "turn/start":
                self.messages.append(message)
                parameters = message["params"]
                assert isinstance(parameters, dict)
                schema = parameters["outputSchema"]
                assert isinstance(schema, dict) and schema["required"] == [field]
                assert schema["additionalProperties"] is False
                self.revision += 1
                input_tokens, output_tokens = (100, 20) if self.revision == 1 else (250, 50)
                self.emit({"id": message["id"], "result": {"turn": {"id": str(self.revision)}}})
                self.emit(
                    {
                        "method": "thread/tokenUsage/updated",
                        "params": {
                            "tokenUsage": {
                                "total": {
                                    "inputTokens": input_tokens,
                                    "outputTokens": output_tokens,
                                    "cachedInputTokens": 0,
                                    "cacheWriteInputTokens": 0,
                                    "reasoningOutputTokens": 0,
                                    "totalTokens": input_tokens + output_tokens,
                                }
                            }
                        },
                    }
                )
                self.emit(
                    {
                        "method": "item/completed",
                        "params": {
                            "item": {
                                "type": "agentMessage",
                                "text": json.dumps(
                                    {
                                        field: f"print({self.revision})\n"
                                        if field == "source"
                                        else []
                                    }
                                ),
                            }
                        },
                    }
                )
                self.emit(
                    {
                        "method": "turn/completed",
                        "params": {"turn": {"status": "completed", "error": None}},
                    }
                )
                return
            super().receive(message)

    children: list[SourceChild] = []

    def spawn(args: list[str], **kwargs: object) -> SourceChild:
        child = SourceChild(len(children))
        children.append(child)
        return child

    monkeypatch.setattr(subprocess, "Popen", spawn)
    monkeypatch.setattr(codex, "runtime_identity", lambda: codex_config.codex)
    session = codex.CodexSession(codex_config, purpose)
    try:
        first = session.turn("Full public contract and starter", (), None, 3)
        second = session.turn("Public compiler/example feedback only", (), None, 3)
        assert first.calls == second.calls == ()
        assert first.usage is not None and first.usage.total == 120
        assert second.usage is not None and second.usage.total == 180
        assert second.cumulative_tokens == 300
        assert json.loads(second.text)[field] == ("print(2)\n" if field == "source" else [])
        assert len(children) == 2, "revisions must reuse one conversation and verified child"
    finally:
        session.close()
