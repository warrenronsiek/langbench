# @feature catalog
# @feature execution
# @spec docs/features/catalog.md
# @spec docs/features/execution.md
"""Exercise Java metadata and the normal isolated compiler and grader."""

import json
from pathlib import Path

import pytest

from langbench.catalog.models import Language
from langbench.catalog.store import Catalog
from langbench.execution.grading import compile_submission, grade
from langbench.execution.sandbox import DockerSandbox

BUILD = "javac --release 21 -encoding UTF-8 -d /work/classes Runner.java solution.java"
RUN = "java -XX:+UseSerialGC -Xms16m -Xmx128m -cp /work/classes Runner"
STARTER = "class Solution { static String solve(String input) { return input; } }\n"
REFERENCE = (
    "class Solution { static String solve(String input) { "
    "return input.toUpperCase(java.util.Locale.ROOT); } }\n"
)
RUNNER = """import java.io.*;
import java.nio.charset.StandardCharsets;

public class Runner {
    public static void main(String[] args) throws IOException {
        var reader = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        var writer = new PrintWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8));
        for (String line; (line = reader.readLine()) != null;) {
            writer.println(Solution.solve(line));
        }
        writer.flush();
    }
}
"""


@pytest.fixture
def java_catalog(tmp_path: Path) -> Catalog:
    root = tmp_path / "catalog"
    task = root / "letter-case"
    variant = task / "variants/java/plain"
    starter = variant / "starter"
    reference = variant / "reference"
    starter.mkdir(parents=True)
    reference.mkdir()
    (task / "task.json").write_text(
        json.dumps(
            {
                "id": "letter-case",
                "title": "Uppercase letters",
                "domain": "cs",
                "cases": [
                    {
                        "id": "uppercase",
                        "kind": "feature",
                        "requirement": "uppercase",
                        "stdin": "café",
                        "stdout": "CAFÉ",
                    }
                ],
            }
        )
    )
    (task / "contract.md").write_text("Return the uppercase form of each input line.\n")
    (variant / "variant.json").write_text(
        json.dumps(
            {
                "task": "letter-case",
                "language": "java",
                "representation": "plain",
                "source": "solution.java",
                "build": BUILD,
                "run": RUN,
            }
        )
    )
    (starter / "Runner.java").write_text(RUNNER)
    (starter / "solution.java").write_text(STARTER)
    (reference / "solution.java").write_text(REFERENCE)
    return Catalog(root)


def test_java_variant_materializes_only_the_public_sources(
    java_catalog: Catalog, tmp_path: Path
) -> None:
    variant = java_catalog.variant("letter-case/java/plain")
    workspace = tmp_path / "public"
    java_catalog.materialize(variant, workspace)
    assert {p.name for p in workspace.iterdir()} == {"TASK.md", "Runner.java", "solution.java"}
    assert (workspace / "Runner.java").read_text() == RUNNER
    assert (workspace / "solution.java").read_text() == STARTER
    assert variant.build == BUILD and variant.run == RUN
    assert variant.language == "java"
    assert tuple(Language) == ("python", "javascript", "rust", "c")


@pytest.mark.integration
def test_java_native_type_check_and_utf8_grade(java_catalog: Catalog) -> None:
    variant = java_catalog.variant("letter-case/java/plain")
    sandbox = DockerSandbox("langbench-runtime:java-v1", output_limit=8192)
    broken = "class Solution { static String solve(String input) { return 42; } }"
    failed = compile_submission(java_catalog, variant, broken, sandbox)
    assert failed.status == "exited" and failed.exit_code == 1
    assert "incompatible types" in failed.stderr
    assert compile_submission(java_catalog, variant, REFERENCE, sandbox).exit_code == 0
    graded = grade(java_catalog, variant, REFERENCE, sandbox)
    assert graded.success and graded.cases[0].actual == "CAFÉ"
