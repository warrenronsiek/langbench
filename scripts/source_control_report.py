# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint write_report
# @boundary Closed tables and exact historical business materials supply each comparison.
"""Render the closed study, separating fresh CS contrasts from historical business controls."""

import argparse
import hashlib
import json
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

from pydantic import TypeAdapter

from langbench.catalog.models import ProblemDomain, Record, Representation, SpecimenLanguage
from langbench.catalog.store import Catalog
from langbench.cli import _save_new
from langbench.experiments.plan import Plan, tree_digest
from scripts.continuation_analysis import SavedSnapshot
from scripts.domain_analysis import require
from scripts.domain_analysis import summarize as summarize_api
from scripts.feedback_analysis import ArmObservation, FeedbackReport
from scripts.haiku_analysis import Observation as CliObservation
from scripts.haiku_analysis import Report as CliReport
from scripts.haiku_analysis import summarize as summarize_cli
from scripts.source_control_analysis import Feedback, Observation, Report, paired, summarize
from scripts.source_control_matrix import Transport
from scripts.source_control_publish import validate_report
from scripts.source_control_run import Study

Comparability = Literal["file-interface-matched-historical", "legacy-shell-confounded"]


class ParentVersion(Record):
    report_sha256: str
    rows_sha256: str
    inventory_sha256: str


API_PARENT = ParentVersion(
    report_sha256="c23b460bf5beed3afffe5646c77702b0aef117b79b31f042a6da1a703044a1f0",
    rows_sha256="3066103b937f6c51f1a24c14c850e3f6a948bdbb5a414d54c02594a0bb147f9d",
    inventory_sha256="791ccfe53510bdbff9f8b873edc0e5ecd065f162e5632f749f1601e9ca1f39f2",
)
CLI_PARENT = ParentVersion(
    report_sha256="1d2f781bce8d90fbadf1bdb7ab2e4b8b771a32ce262433e19cf38a972e6f5cdd",
    rows_sha256="b0a97e564797132a37742bc73b79ffde68ffcd8db92c8e75326ced67d4142718",
    inventory_sha256="d7717755c08937630b90162e7ed1b3aba6068658f074501f14242a47be71e7d4",
)


def read_parent_table(
    directory: Path, version: ParentVersion, inputs: SavedSnapshot
) -> tuple[bytes, bytes]:
    report = inputs.read(directory / "report.json")
    rows = inputs.read(directory / "attempts.json")
    inventory = inputs.read(directory / "inputs.json")
    require(
        tuple(hashlib.sha256(raw).hexdigest() for raw in (report, rows, inventory))
        == (version.report_sha256, version.rows_sha256, version.inventory_sha256),
        "Historical table version changed from its approved immutable parent",
    )
    return report, rows


class Baseline(Record):
    id: str
    model: str
    task: str
    language: SpecimenLanguage
    feedback: Feedback
    representation: Literal["plain", "golfed"]
    repetition: int
    transport: Transport
    interaction: Literal["workspace-edit", "agentic-shell"]
    recorded: bool
    graded: bool
    source_correct: bool | None
    status: str


class BusinessPair(Record):
    model: str
    task: str
    language: str
    feedback: Feedback
    representation: str
    repetition: int
    transport: Transport
    baseline_id: str
    fresh_id: str
    comparability: Comparability
    baseline_recorded: bool
    fresh_recorded: bool
    baseline_status: str
    fresh_status: str
    baseline_correct: bool | None
    fresh_correct: bool | None
    both_graded: bool


def business_pairs(
    fresh: list[Observation], historical: list[Baseline]
) -> tuple[BusinessPair, ...]:
    def key(row: Observation | Baseline) -> tuple[str, str, str, str, str, int]:
        return row.transport, row.model, row.task, str(row.language), row.feedback, row.repetition

    controls = [r for r in fresh if r.domain == ProblemDomain.BUSINESS]
    require(
        all(r.representation == Representation.NO_IMPLEMENTATION for r in controls),
        "Business controls must have no implementation",
    )
    current = {key(r): r for r in controls}
    require(len(current) == len(controls), "Duplicate fresh business coordinate")
    result = []
    for representation in ("plain", "golfed"):
        previous = [r for r in historical if r.representation == representation]
        old = {key(r): r for r in previous}
        require(len(old) == len(previous), "Duplicate historical business coordinate")
        require(current.keys() == old.keys(), "Historical and fresh business populations differ")
        for coordinate, now in sorted(current.items()):
            before = old[coordinate]
            comparability: Comparability = "file-interface-matched-historical"
            if before.interaction == "agentic-shell":
                require(
                    before.transport == "openrouter"
                    and before.feedback == "checked"
                    and str(before.language) != "java",
                    "Unexpected historical shell interface",
                )
                comparability = "legacy-shell-confounded"
            result.append(
                BusinessPair(
                    model=now.model,
                    task=now.task,
                    language=str(now.language),
                    feedback=now.feedback,
                    representation=representation,
                    repetition=now.repetition,
                    transport=now.transport,
                    baseline_id=before.id,
                    fresh_id=now.id,
                    comparability=comparability,
                    baseline_recorded=before.recorded,
                    fresh_recorded=now.recorded,
                    baseline_status=before.status,
                    fresh_status=now.status,
                    baseline_correct=before.source_correct,
                    fresh_correct=now.source_correct,
                    both_graded=before.graded and now.graded,
                )
            )
    return tuple(result)


def business_identity(current: Catalog, parents: tuple[Catalog, ...], inputs: SavedSnapshot) -> int:
    families = [task for task in current.tasks if task.domain == ProblemDomain.BUSINESS]
    require(len(families) == 10, "Expected ten business families")
    for task in families:
        for parent in parents:
            for filename in ("task.json", "contract.md"):
                require(
                    inputs.read(current.root / task.id / filename)
                    == inputs.read(parent.root / task.id / filename),
                    "Historical business cases or public contract changed",
                )
            for old in (v for v in parent.variants() if v.task == task.id):
                new = current.variant(f"{task.id}/{old.language}/no-implementation")
                require(
                    (old.source, old.build, old.run) == (new.source, new.build, new.run),
                    "Business transport commands changed",
                )
                before = parent.directory(old) / "starter"
                after = current.directory(new) / "starter"
                names = {
                    p.relative_to(before)
                    for p in before.rglob("*")
                    if p.is_file() and p.relative_to(before).as_posix() != old.source
                }
                new_names = {
                    p.relative_to(after)
                    for p in after.rglob("*")
                    if p.is_file() and p.relative_to(after).as_posix() != new.source
                }
                require(names == new_names, "Business public file inventory changed")
                for name in names:
                    require(
                        inputs.read(before / name) == inputs.read(after / name),
                        "Historical business README or caller changed",
                    )
    return sum(len(task.cases) for task in families)


def load_baselines(
    api_path: Path,
    cli_path: Path,
    catalogs: tuple[Catalog, ...],
    study: Study,
    inputs: SavedSnapshot,
) -> list[Baseline]:
    api_report_bytes, api_rows = read_parent_table(api_path, API_PARENT, inputs)
    cli_report_bytes, cli_rows = read_parent_table(cli_path, CLI_PARENT, inputs)
    api_report = FeedbackReport.model_validate_json(api_report_bytes)
    api = TypeAdapter(list[ArmObservation]).validate_json(api_rows)
    cli_report = CliReport.model_validate_json(cli_report_bytes)
    cli = TypeAdapter(list[CliObservation]).validate_json(cli_rows)
    require(
        api_report.snapshot_mode == cli_report.snapshot_mode == "final"
        and len(api) == 4800
        and len(cli) == 1200
        and api_report.totals == summarize_api([r.row for r in api])
        and cli_report.totals == summarize_cli(cli),
        "Historical final tables differ",
    )
    configurations = {
        transport: Plan.model_validate_json(
            inputs.read(next(a.plan for a in study.arms if a.transport == transport))
        ).config
        for transport in ("openrouter", "haiku")
    }
    parent_digests = {tree_digest(c.root) for c in catalogs}
    interactions: dict[str, str] = {}
    for directory, transport in ((api_path, "openrouter"), (cli_path, "haiku")):
        inventory = TypeAdapter(list[dict[str, str | int]]).validate_json(
            inputs.read(directory / "inputs.json")
        )
        found = 0
        for binding in inventory:
            path = Path(str(binding["path"]))
            if path.name != "plan.json":
                continue
            raw = inputs.read(path)
            require(
                hashlib.sha256(raw).hexdigest() == binding["sha256"],
                "Historical frozen plan binding changed",
            )
            plan = Plan.model_validate_json(raw)
            require(
                plan.catalog_digest in parent_digests
                and plan.config.models == configurations[transport].models
                and plan.config.budget == configurations[transport].budget,
                "Historical model, budget or catalog differs",
            )
            feedback = "checked" if plan.config.completion == "compile-gated" else "raw"
            prefix = "java" if all("/java/" in a.variant for a in plan.attempts) else "legacy"
            label = f"{prefix}-{feedback}"
            if transport == "openrouter":
                require(
                    label not in interactions or interactions[label] == plan.config.interaction,
                    "Historical interaction definitions conflict",
                )
                interactions[label] = plan.config.interaction
            else:
                require(plan.config.interaction == "workspace-edit", "Haiku interface differs")
            found += 1
        require(found >= (4 if transport == "openrouter" else 2), "Historical plans missing")
    result = []
    for saved in api:
        row = saved.row
        if row.domain != ProblemDomain.BUSINESS:
            continue
        result.append(
            Baseline.model_validate(
                {
                    **row.model_dump(
                        include={
                            "id",
                            "model",
                            "task",
                            "language",
                            "representation",
                            "repetition",
                            "recorded",
                            "graded",
                            "source_correct",
                            "status",
                        }
                    ),
                    "transport": "openrouter",
                    "feedback": saved.arm.rsplit("-", 1)[1],
                    "interaction": interactions[saved.arm],
                }
            )
        )
    require(set(configurations["haiku"].models) == {"haiku55"}, "Implicit Haiku label differs")
    for row_cli in cli:
        if row_cli.domain != ProblemDomain.BUSINESS:
            continue
        result.append(
            Baseline.model_validate(
                {
                    **row_cli.model_dump(
                        include={
                            "id",
                            "task",
                            "language",
                            "representation",
                            "repetition",
                            "recorded",
                            "graded",
                            "source_correct",
                            "status",
                        }
                    ),
                    "model": "haiku55",
                    "transport": "haiku",
                    "feedback": row_cli.arm,
                    "interaction": "workspace-edit",
                }
            )
        )
    require(
        len(result) == 3000 and len({r.id for r in result}) == 3000,
        "Historical business population differs",
    )
    return result


def table(headers: tuple[str, ...], rows: Sequence[tuple[str, ...]]) -> str:
    return "\n".join(
        "| " + " | ".join(row) + " |" for row in [headers, tuple("---" for _ in headers), *rows]
    )


def outcome_table(rows: list[Observation], factors: tuple[str, ...]) -> str:
    groups: dict[tuple[str, ...], list[Observation]] = defaultdict(list)
    for row in rows:
        groups[tuple(str(getattr(row, factor)) for factor in factors)].append(row)
    values = []
    for key, group in sorted(groups.items()):
        counts = summarize(group)
        values.append(
            (
                *key,
                f"{counts.source_correct}/{counts.scheduled}",
                str(counts.graded),
                str(counts.scheduled - counts.graded),
                str(counts.normal_completed),
            )
        )
    return table((*factors, "Correct/scheduled", "Graded", "Ungraded", "Normal completion"), values)


def narrative(report: Report, rows: list[Observation], pairs: tuple[BusinessPair, ...]) -> str:
    primary = []
    comparisons = [("cs", c) for c in report.contrasts if c.axis == "source"] + [
        (domain, paired([r for r in rows if r.domain == domain], "feedback", "raw", "checked"))
        for domain in ("cs", "business")
    ]
    for domain, contrast in comparisons:
        primary.append(
            (
                domain,
                contrast.axis,
                contrast.left,
                contrast.right,
                str(contrast.scheduled_pairs),
                str(contrast.both_graded),
                str(contrast.unavailable_pairs),
                str(contrast.left_only_success),
                str(contrast.right_only_success),
            )
        )
    grouped: dict[tuple[str, ...], list[BusinessPair]] = defaultdict(list)
    for pair in pairs:
        grouped[(pair.model, pair.feedback, pair.representation, pair.comparability)].append(pair)
    secondary = []
    for key, group in sorted(grouped.items()):
        both = [p for p in group if p.both_graded]
        secondary.append(
            (
                *key,
                str(len(group)),
                str(len(both)),
                str(len(group) - len(both)),
                str(sum(p.baseline_correct is True for p in group)),
                str(sum(p.fresh_correct is True for p in group)),
                str(sum(p.baseline_correct is True and p.fresh_correct is False for p in both)),
                str(sum(p.baseline_correct is False and p.fresh_correct is True for p in both)),
            )
        )
    api = []
    cli = []
    for model in sorted({r.model for r in rows}):
        model_rows = [r for r in rows if r.model == model]
        counts = summarize(model_rows)
        if any(r.transport == "openrouter" for r in model_rows):
            api.append(
                (
                    model,
                    str(counts.scheduled),
                    str(counts.api_requests),
                    str(counts.api_known_tokens_lower_bound),
                    str(counts.api_reported_charge_subtotal),
                    str(counts.api_unavailable_request_charges),
                    str(counts.api_unavailable_token_requests),
                    str(counts.api_unavailable_trace_rows),
                )
            )
        if any(r.transport == "haiku" for r in model_rows):
            cli.append(
                (
                    model,
                    str(counts.scheduled),
                    str(counts.cli_requests),
                    str(counts.cli_known_tokens),
                    str(counts.cli_estimated_usd_subtotal),
                    str(counts.cli_unavailable_usage_requests),
                    str(counts.cli_unavailable_estimate_requests),
                    str(counts.cli_unavailable_trace_rows),
                    "Unavailable",
                )
            )
    return (
        "\n\n".join(
            (
                "# Source contribution and corrected CS evaluation",
                "This study evaluates the code environment as the experimental condition. It asks "
                "whether existing plain or golfed source helps an implementing model when "
                "the public feature request, policy, fixed caller and examples remain available. "
                "Correctness requires all 65 evaluator cases. No LLM judge is used.",
                "## Design and denominators",
                f"All {report.totals.scheduled} scheduled attempts are recorded; "
                f"{report.totals.graded} "
                "are graded. The fresh CS population contains 4,500 attempts: ten tasks × five "
                "languages × three source conditions × five models × two feedback policies × three "
                "repetitions. Business contributes 1,500 fresh no-implementation attempts. These "
                "populations have different weights, so an overall success rate or an unadjusted "
                "source-arm average would not answer the source-contribution question.",
                "The 21 CS inputs that duplicated public examples were replaced before freezing "
                "this study. Business cases, contracts, READMEs, callers and public examples "
                "are byte-equivalent to the historical catalogs. No-implementation starters "
                "retain only the required entry point and an empty or zero placeholder.",
                "Raw editing exposes file operations only and withholds compiler and execution "
                "feedback. Checked completion requires a native syntax/compiler pass; a failed "
                "check may return build diagnostics within the original budget. Private behavioral "
                "grading occurs after editing. A passing build is not semantic correctness.",
                "## Fresh results by model, domain and source",
                outcome_table(rows, ("model", "domain", "representation", "feedback")),
                "## Fresh results by language",
                outcome_table(rows, ("domain", "language", "representation", "feedback")),
                "Counts retain scheduled denominators and every ungraded observation. Normal "
                "completion reports the harness status separately from semantic correctness.",
                "## Primary matched comparisons",
                "Source comparisons below use only the fresh CS population. Feedback comparisons "
                "pair identical model, task, language, source and repetition coordinates. "
                "The left-only/right-only counts use pairs with both grades available.",
                table(
                    (
                        "Domain",
                        "Axis",
                        "Left",
                        "Right",
                        "Scheduled pairs",
                        "Both graded",
                        "Unavailable",
                        "Left only correct",
                        "Right only correct",
                    ),
                    primary,
                ),
                "## Secondary historical business comparisons",
                "Each historical plain/golfed business attempt is joined to the fresh "
                "no-implementation attempt with the same model, task, language, feedback and "
                "repetition. The same new control appears once against each old source condition; "
                "these are two comparisons, not twice as many independent new observations. "
                "All 3,000 historical pairs remain present, including unavailable grades.",
                "File-interface-matched rows cover all raw arms, checked Java OpenRouter "
                "and both Haiku arms. These are descriptive comparisons across separate "
                "execution "
                "epochs, not randomized causal estimates. The old checked non-Java OpenRouter "
                "attempts had shell access; those rows are shell-confounded and excluded "
                "from any clean source-effect interpretation.",
                table(
                    (
                        "Model",
                        "Feedback",
                        "Old source",
                        "Comparability",
                        "Pairs",
                        "Both graded",
                        "Unavailable",
                        "Old correct",
                        "Noimpl correct",
                        "Old only correct",
                        "Noimpl only correct",
                    ),
                    secondary,
                ),
                "## Resources for the new study only",
                "API USD is the provider-reported subtotal over captured requests. Missing charges "
                "and token usage remain explicit; a subtotal is not a complete charge total when "
                "any component is unavailable. Historical baseline spend is not added again.",
                table(
                    (
                        "Model",
                        "Scheduled",
                        "API requests",
                        "Known tokens ≥",
                        "Reported USD subtotal",
                        "Missing charges",
                        "Missing token requests",
                        "Missing traces",
                    ),
                    api,
                ),
                "Subscription CLI token counts and estimate subtotals have their own table. "
                "They do not establish subscription billed USD and are not added to API charges.",
                table(
                    (
                        "Model",
                        "Scheduled",
                        "CLI requests",
                        "Known tokens",
                        "CLI USD estimate subtotal",
                        "Missing usage",
                        "Missing estimates",
                        "Missing traces",
                        "Billed USD",
                    ),
                    cli,
                ),
                "## Interpretation and reproducibility",
                "These are twenty authored task families crossed with models and environments, "
                "not 6,000 independent problems. High no-implementation success would show that "
                "the current detailed documentation can suffice without existing source; it "
                "would not show that readability is unimportant in broader maintenance work. "
                "Language differences include compiler, syntax, ecosystem and representation "
                "effects. Mandatory checking does not isolate type-system strength, and compiler "
                "diagnostics can help only when they reach another editing request.",
                "The machine-readable primary report and observation table retain outcomes, "
                "statuses, accounting and fresh pair IDs. `business-secondary.json` retains "
                "every historical matched ID and its comparability classification. "
                "`narrative-inputs.json` binds all source and table inputs and every narrative "
                "output. Rendering makes no model, program, grading or Nexus calls.",
            )
        )
        + "\n"
    )


def write_report(
    final: Path,
    study_path: Path,
    api_path: Path,
    cli_path: Path,
    legacy_catalog: Path,
    java_catalog: Path,
    output: Path,
) -> Path:
    inputs = SavedSnapshot()
    report = Report.model_validate_json(inputs.read(final / "report.json"))
    rows = TypeAdapter(list[Observation]).validate_json(inputs.read(final / "attempts.json"))
    validate_report(report, rows)
    inputs.read(final / "inputs.json")
    study = Study.model_validate_json(inputs.read(study_path))
    current = Catalog(study.catalog)
    parents = (Catalog(legacy_catalog), Catalog(java_catalog))
    for catalog in (current, *parents):
        for path in sorted(catalog.root.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                inputs.read(path)
    cases = business_identity(current, parents, inputs)
    historical = load_baselines(api_path, cli_path, parents, study, inputs)
    inputs.read(api_path / "manifest.json")
    inputs.read(cli_path.parents[1] / "independent-outcome-audit/receipt.json")
    pairs = business_pairs(rows, historical)
    require(len(pairs) == 3000, "Expected 3000 historical business comparisons")
    clean = sum(p.comparability == "file-interface-matched-historical" for p in pairs)
    require(clean == 2040, "Historical interface population differs")
    text = narrative(report, rows, pairs)
    secondary = (
        json.dumps(
            {
                "scope": "secondary-historical-business",
                "approved_parent_versions": {
                    "openrouter": API_PARENT.model_dump(),
                    "haiku": CLI_PARENT.model_dump(),
                },
                "business_cases_verified": cases,
                "scheduled_pairs": len(pairs),
                "file_interface_matched_historical_pairs": clean,
                "shell_confounded_pairs": len(pairs) - clean,
                "pairs": [p.model_dump(mode="json") for p in pairs],
                "model_program_grading_and_nexus_calls": 0,
            },
            indent=2,
        )
        + "\n"
    )
    for source in (
        Path(__file__),
        Path(__file__).with_name("source_control_publish.py"),
        Path(__file__).with_name("source_control_analysis.py"),
        Path(__file__).with_name("domain_analysis.py"),
        Path(__file__).with_name("haiku_analysis.py"),
        Path(__file__).with_name("feedback_analysis.py"),
        Path(__file__).with_name("continuation_analysis.py"),
        Path(__file__).with_name("source_control_run.py"),
        Path(__file__).with_name("source_control_matrix.py"),
    ):
        inputs.read(source)
    for evidence in inputs.files.values():
        require(
            hashlib.sha256(Path(evidence.path).read_bytes()).hexdigest() == evidence.sha256,
            "Narrative input changed during rendering",
        )
    outputs = {"report.md": text, "business-secondary.json": secondary}
    manifest = (
        json.dumps(
            {
                "inputs": [e.model_dump() for _, e in sorted(inputs.files.items())],
                "outputs": {
                    name: {
                        "sha256": hashlib.sha256(raw.encode()).hexdigest(),
                        "bytes": len(raw.encode()),
                    }
                    for name, raw in outputs.items()
                },
                "model_program_grading_and_nexus_calls": 0,
            },
            indent=2,
        )
        + "\n"
    )
    require(
        not any((output / name).exists() for name in (*outputs, "narrative-inputs.json")),
        "Narrative output already exists",
    )
    for name, raw in {**outputs, "narrative-inputs.json": manifest}.items():
        _save_new(output / name, raw)
    return output / "report.md"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("final", "study", "api", "haiku", "legacy-catalog", "java-catalog", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(
        write_report(
            args.final,
            args.study,
            args.api,
            args.haiku,
            args.legacy_catalog,
            args.java_catalog,
            args.output,
        )
    )


if __name__ == "__main__":
    main()
