# @feature experiments
# @spec docs/features/experiments.md
# @boundary A fake local CLI returns recorded stream JSON; candidate code runs inside Docker.
"""Exercise both Haiku workspace arms from the CLI transport to the final Java grader."""

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Literal

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.execution.sandbox import CommandResult, DockerSandbox
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.experiments.runner import run_attempt

MODEL = "claude-haiku-5-5"
VERSION = "2.1.319"
BUILD = "javac --release 21 -encoding UTF-8 -d /work/classes Runner.java solution.java"
RUN = "java -XX:+UseSerialGC -Xms16m -Xmx128m -cp /work/classes Runner"
HIDDEN_INPUT = "hidden-evaluator-marker-7a9d"
STARTER = "class Solution { static String solve(String input) { return input; } }\n"
BROKEN = "class Solution { static String solve(String input) { return 42; } } // initial\r\n"
EDITED = BROKEN.replace("// initial", "// edited")
REPAIRED = EDITED.replace("42", "input.toUpperCase(java.util.Locale.ROOT)")
ACTIONS = (
    {"operation": "list_files", "arguments": {}},
    {"operation": "read_file", "arguments": {"path": "TASK.md", "offset": 0}},
    {"operation": "write_solution", "arguments": {"source": BROKEN}},
    {"operation": "replace_text", "arguments": {"old": "// initial", "new": "// edited"}},
    None,
    {
        "operation": "replace_text",
        "arguments": {"old": "42", "new": "input.toUpperCase(java.util.Locale.ROOT)"},
    },
    None,
)


def _catalog(root: Path) -> Catalog:
    task = root / "upper-case"
    variant = task / "variants/java/plain"
    starter = variant / "starter"
    starter.mkdir(parents=True)
    (variant / "reference").mkdir()
    (task / "task.json").write_text(
        json.dumps(
            {
                "id": "upper-case",
                "title": "Uppercase an input line",
                "domain": "cs",
                "cases": [
                    {
                        "id": "uppercase",
                        "kind": "feature",
                        "requirement": "uppercase the line",
                        "stdin": HIDDEN_INPUT,
                        "stdout": HIDDEN_INPUT.upper(),
                    }
                ],
            }
        )
    )
    (task / "contract.md").write_text("Return the uppercase form of the input line.\n")
    (variant / "variant.json").write_text(
        json.dumps(
            {
                "task": "upper-case",
                "language": "java",
                "representation": "plain",
                "source": "solution.java",
                "build": BUILD,
                "run": RUN,
            }
        )
    )
    (starter / "Runner.java").write_text(
        """
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

public class Runner {
    public static void main(String[] args) throws Exception {
        var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        for (String line; (line = input.readLine()) != null; ) {
            System.out.println(Solution.solve(line));
        }
    }
}
"""
    )
    (starter / "solution.java").write_text(STARTER)
    (variant / "reference/solution.java").write_text(REPAIRED)
    return Catalog(root)


def _fake_cli(directory: Path, capture: Path) -> Path:
    directory.mkdir()
    executable = directory / "claude"
    executable.write_text(
        f"#!{sys.executable}\n"
        f"MODEL = {MODEL!r}\n"
        f"VERSION = {VERSION!r}\n"
        f"CAPTURE = {str(capture)!r}\n"
        f"ACTIONS = {ACTIONS!r}\n"
        """
import json
import os
import sys
from pathlib import Path

if "--version" in sys.argv:
    print(f"{VERSION} (Claude Code)")
    raise SystemExit(0)
if "auth" in sys.argv and "status" in sys.argv:
    print(json.dumps({
        "loggedIn": True,
        "authMethod": "claude.ai",
        "apiProvider": "firstParty",
        "subscriptionType": "pro",
    }))
    raise SystemExit(0)

record = Path(CAPTURE)
index = len(record.read_text().splitlines()) if record.exists() else 0
packet = json.load(sys.stdin)
with record.open("a") as stream:
    print(json.dumps({
        "argv": sys.argv[1:],
        "packet": packet,
        "cwd_files": sorted(p.name for p in Path.cwd().iterdir()),
        "forwards_key": "ANTHROPIC_API_KEY" in os.environ,
        "output_cap": os.environ.get("CLAUDE_CODE_MAX_OUTPUT_TOKENS"),
    }), file=stream)
action = ACTIONS[index]
structured = {"actions": [action] if action is not None else [], "text": ""}
for event in (
    {
        "type": "system", "subtype": "init", "session_id": "fixture-session",
        "claude_code_version": VERSION, "cwd": os.getcwd(), "model": MODEL,
        "tools": ["StructuredOutput"], "plugins": [], "skills": [],
        "mcp_servers": [], "apiKeySource": "none",
    },
    {
        "type": "assistant", "session_id": "fixture-session", "parent_tool_use_id": None,
        "message": {
            "id": f"message-{index}", "model": MODEL, "stop_reason": "tool_use",
            "content": [
                {"type": "tool_use", "id": f"call-{index}",
                 "name": "StructuredOutput", "input": structured},
            ],
        },
    },
    {
        "type": "result", "subtype": "success", "is_error": False, "num_turns": 2,
        "duration_ms": 1, "duration_api_ms": 1, "session_id": "fixture-session",
        "result": "", "stop_reason": "tool_use", "permission_denials": [],
        "structured_output": structured, "total_cost_usd": 0.001,
        "usage": {
            "input_tokens": 20, "output_tokens": 8,
            "cache_read_input_tokens": 2, "cache_creation_input_tokens": 1,
        },
        "modelUsage": {
            MODEL: {
                "inputTokens": 20, "outputTokens": 8, "cacheReadInputTokens": 2,
                "cacheCreationInputTokens": 1, "costUSD": 0.001,
            }
        },
    },
):
    print(json.dumps(event))
"""
    )
    executable.chmod(0o700)
    return executable


@pytest.mark.integration
@pytest.mark.parametrize("completion", ["model-stop", "compile-gated"])
def test_haiku_java_workspace_first_completion_and_repair(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    completion: Literal["model-stop", "compile-gated"],
) -> None:
    catalog = _catalog(tmp_path / "catalog")
    capture = tmp_path / "cli-inputs.jsonl"
    executable = _fake_cli(tmp_path / "bin", capture)
    monkeypatch.setenv("PATH", os.pathsep.join((str(executable.parent), os.environ["PATH"])))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fixture-must-not-be-forwarded")
    config = ExperimentConfig.model_validate(
        {
            "name": "haiku-workspace-fixture",
            "interaction": "workspace-edit",
            "completion": completion,
            "models": {
                "haiku": {
                    "provider": "claude-cli",
                    "model": MODEL,
                    "reasoning_effort": "low",
                    "claude_cli": {
                        "version": VERSION,
                        "sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
                    },
                }
            },
            "budget": {"runtime_output_bytes": 8192, "max_output_tokens": 8192},
            "repetitions": 1,
        }
    )
    image = DockerSandbox("langbench-runtime:java-v1").image
    plan = freeze(config, catalog, image)
    destination = tmp_path / "attempt"
    native_commands: list[tuple[int, str, bool]] = []
    run_in_docker = DockerSandbox.run

    def record_native_command(
        self: DockerSandbox,
        workspace: Path,
        command: str,
        stdin: str = "",
        timeout: float = 20,
    ) -> CommandResult:
        dispatched = len(capture.read_text().splitlines()) if capture.exists() else 0
        native_commands.append((dispatched, command, bool(stdin)))
        return run_in_docker(self, workspace, command, stdin, timeout)

    monkeypatch.setattr(DockerSandbox, "run", record_native_command)

    def reject_http(request: httpx.Request) -> httpx.Response:
        pytest.fail("Haiku subscription fixture must use the CLI subprocess")

    with httpx.Client(transport=httpx.MockTransport(reject_http)) as client:
        result = run_attempt(plan, plan.attempts[0], catalog, destination, "", client)

    assert result.status == "completed", result.error
    assert result.grade is not None
    inputs = [json.loads(line) for line in capture.read_text().splitlines()]
    checked = completion == "compile-gated"
    assert len(inputs) == len(result.turns) == (7 if checked else 5)
    for request in inputs:
        argv = request["argv"]
        assert {"--safe-mode", "--strict-mcp-config", "--no-session-persistence"} <= set(argv)
        assert argv[argv.index("--tools") + 1] == ""
        assert json.loads(argv[argv.index("--mcp-config") + 1]) == {"mcpServers": {}}
        assert request["output_cap"] == "8192"
    assert all(not request["cwd_files"] and not request["forwards_key"] for request in inputs)
    assert all(HIDDEN_INPUT not in json.dumps(request["packet"]).lower() for request in inputs)
    transcript = json.dumps(inputs[4]["packet"])
    assert "TASK.md" in transcript and "Return the uppercase form" in transcript
    assert [turn.calls[0].name for turn in result.turns[:4]] == [
        "list_files",
        "read_file",
        "write_solution",
        "replace_text",
    ]
    assert result.cost_usd is None
    assert result.known_tokens == 31 * len(inputs)
    assert result.grade.success is checked
    saved_tools = json.loads((destination / "tools.json").read_bytes())
    assert [json.loads(tool["output"])["applied_source_sha256"] for tool in saved_tools[2:4]] == [
        hashlib.sha256(source.encode()).hexdigest() for source in (BROKEN, EDITED)
    ]
    if checked:
        assert native_commands == [
            (5, BUILD, False),
            (7, BUILD, False),
            (7, BUILD, False),
            (7, RUN, True),
        ]
        assert len(result.compilation_checks) == 2
        failed, passed = result.compilation_checks
        assert failed.build.exit_code != 0 and "incompatible types" in failed.build.stderr
        assert passed.build.exit_code == 0
        assert failed.source_sha256 == hashlib.sha256(EDITED.encode()).hexdigest()
        assert passed.source_sha256 == result.source_digest
        assert "compilation_feedback" in json.dumps(inputs[5]["packet"])
        assert "incompatible types" in json.dumps(inputs[5]["packet"])
        assert result.grade.cases[0].actual == HIDDEN_INPUT.upper()
        assert (destination / "submission.txt").read_bytes() == REPAIRED.encode()
    else:
        assert native_commands == [(5, BUILD, False)]
        assert result.compilation_checks == ()
        assert not (destination / "compilation").exists()
        assert "compilation_feedback" not in json.dumps(inputs)
        assert result.grade.build.exit_code != 0 and result.grade.execution is None
        assert (destination / "submission.txt").read_bytes() == EDITED.encode()
