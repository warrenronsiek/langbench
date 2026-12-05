# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint write_analysis
# @boundary Exact historical projections decode into a fixed, fully graded study here.
"""Reproduce post-hoc language and source comparisons without model or program calls."""

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from collections.abc import Sequence
from itertools import combinations
from pathlib import Path
from random import Random
from typing import Literal

from langbench.catalog.models import ProblemDomain, Record, Representation
from langbench.history.dataset import DatasetManifest, FileDigest, ProjectionMeasurement
from scripts.domain_analysis import require
from scripts.source_control_analysis import Report, Statistics

FINAL_PROJECTION = "source-control-v1/reporting/final/attempts.json"
FINAL_PROJECTION_SHA256 = "5ed84e776b01cd955d2ce3f9ca662d1c5bd545c915fa695dd55c0ba32fc54c9f"
FINAL_REPORT_SHA256 = "60e3aceddc2d36a4a844e80161d2a112c8abe82424b98b62a201a499f4877527"
LANGUAGES = ("python", "javascript", "rust", "c", "java")
BOOTSTRAP_DRAWS = 20000
BOOTSTRAP_SEED = 20261205


class Observation(Record):
    id: str
    task: str
    domain: ProblemDomain
    model: str
    language: str
    representation: Representation
    feedback: Literal["raw", "checked"]
    repetition: int
    source_correct: bool
    status: str


class Comparison(Record):
    axis: Literal["language", "representation", "feedback"]
    left: str
    right: str


class FamilyDifference(Record):
    task: str
    domain: ProblemDomain
    pairs: int
    left_correct: int
    right_correct: int


class Interval(Record):
    lower_pp: float
    upper_pp: float


class Effect(Record):
    comparison: Comparison
    language: str | None = None
    pairs: int
    left_correct: int
    right_correct: int
    left_only_correct: int
    right_only_correct: int
    difference_pp: float
    bootstrap_95_interval_pp: Interval
    cluster_sign_flip_p: float
    holm_adjusted_cluster_p: float | None = None
    holm_adjusted_all_contrasts_p: float | None = None
    pair_independence_mcnemar_p: float
    families: tuple[FamilyDifference, ...]


class AccuracyCell(Record):
    model: str
    language: str
    attempts: int
    source_correct: int
    normal_correct: int


class ModelResources(Record):
    model: str
    statistics: Statistics


class Analysis(Record):
    observations: int
    source_correct: int
    inference_status: Literal["post-hoc-exploratory"] = "post-hoc-exploratory"
    bootstrap_draws: int = BOOTSTRAP_DRAWS
    bootstrap_seed: int = BOOTSTRAP_SEED
    language_comparisons: tuple[Effect, ...]
    secondary_comparisons: tuple[Effect, ...]
    feedback_by_language: tuple[Effect, ...]
    model_language_accuracy: tuple[AccuracyCell, ...]
    resource_totals: Statistics
    model_resources: tuple[ModelResources, ...]
    assumptions: tuple[str, ...] = (
        "Models, authored translations and tasks are fixed instruments, not random samples.",
        "The unit resampled or sign-flipped is the whole task family, "
        "retaining all nested observations.",
        "Bootstrap resamples families within domain strata. Mixed-domain comparisons "
        "retain the original 75/25 CS/business pair mixture; source comparisons use CS only.",
        "Intervals are pointwise percentile intervals, not simultaneous confidence intervals.",
        "Exact sign-flip p-values require independent symmetric family-level differences "
        "under the null; assignment was not randomized at family level.",
        "Holm families are ten language contrasts, four secondary source/feedback contrasts, "
        "and five within-language feedback contrasts, separately.",
        "A further Holm sensitivity treats all nineteen reported contrasts as one family.",
        "Pair-independence McNemar p-values are a sensitivity only and ignore shared families.",
        "Few synthetic families and post-hoc choices prevent confirmatory "
        "or universal causal claims.",
    )


def sign_flip_probability(differences: tuple[int, ...]) -> float:
    """Enumerate the exact family-sign distribution, including zero differences."""
    counts: Counter[int] = Counter({0: 1})
    for difference in differences:
        next_counts: Counter[int] = Counter()
        for total, count in counts.items():
            next_counts[total + difference] += count
            next_counts[total - difference] += count
        counts = next_counts
    observed = abs(sum(differences))
    return sum(n for total, n in counts.items() if abs(total) >= observed) / (1 << len(differences))


def bootstrap_interval(families: tuple[FamilyDifference, ...], draws: int) -> Interval:
    require(bool(families) and draws > 0, "Bootstrap requires families and positive draws")
    strata = tuple(
        tuple(f for f in families if f.domain == domain)
        for domain in sorted({f.domain for f in families})
    )
    rng = Random(BOOTSTRAP_SEED)
    samples = []
    for _ in range(draws):
        selected = tuple(f for group in strata for f in rng.choices(group, k=len(group)))
        samples.append(
            100
            * sum(f.left_correct - f.right_correct for f in selected)
            / sum(f.pairs for f in selected)
        )
    samples.sort()

    def percentile(probability: float) -> float:
        position = (len(samples) - 1) * probability
        lower = math.floor(position)
        fraction = position - lower
        return samples[lower] * (1 - fraction) + samples[math.ceil(position)] * fraction

    return Interval(lower_pp=percentile(0.025), upper_pp=percentile(0.975))


def holm(probabilities: tuple[float, ...]) -> tuple[float, ...]:
    order = sorted(range(len(probabilities)), key=probabilities.__getitem__)
    adjusted = [0.0] * len(probabilities)
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(probabilities) - rank) * probabilities[index]))
        adjusted[index] = running
    return tuple(adjusted)


def paired_effect(rows: tuple[Observation, ...], comparison: Comparison) -> Effect:
    def condition(row: Observation) -> str:
        match comparison.axis:
            case "language":
                return row.language
            case "representation":
                return row.representation
            case "feedback":
                return row.feedback

    def coordinate(row: Observation) -> tuple[str | int, ...]:
        return (
            row.model,
            row.task,
            row.repetition,
            "" if comparison.axis == "language" else row.language,
            "" if comparison.axis == "representation" else row.representation,
            "" if comparison.axis == "feedback" else row.feedback,
        )

    left_rows = tuple(row for row in rows if condition(row) == comparison.left)
    right_rows = tuple(row for row in rows if condition(row) == comparison.right)
    left = {coordinate(row): row for row in left_rows}
    right = {coordinate(row): row for row in right_rows}
    require(len(left) == len(left_rows) and len(right) == len(right_rows), "Duplicate coordinate")
    require(bool(left) and left.keys() == right.keys(), "Missing paired coordinates")
    pairs = tuple((row, right[key]) for key, row in sorted(left.items()))
    grouped: dict[str, list[tuple[Observation, Observation]]] = defaultdict(list)
    for a, b in pairs:
        require(a.domain == b.domain, "Paired domains differ")
        grouped[a.task].append((a, b))
    require(
        all(len({a.domain for a, _ in group}) == 1 for group in grouped.values()),
        "Task family spans domains",
    )
    families = tuple(
        FamilyDifference(
            task=task,
            domain=group[0][0].domain,
            pairs=len(group),
            left_correct=sum(a.source_correct for a, _ in group),
            right_correct=sum(b.source_correct for _, b in group),
        )
        for task, group in sorted(grouped.items())
    )
    left_only = sum(a.source_correct and not b.source_correct for a, b in pairs)
    right_only = sum(not a.source_correct and b.source_correct for a, b in pairs)
    discordant = left_only + right_only
    mcnemar = min(
        1.0,
        2
        * sum(math.comb(discordant, k) for k in range(min(left_only, right_only) + 1))
        / (1 << discordant),
    )
    return Effect(
        comparison=comparison,
        language=left_rows[0].language
        if len({r.language for r in left_rows + right_rows}) == 1
        else None,
        pairs=len(pairs),
        left_correct=sum(f.left_correct for f in families),
        right_correct=sum(f.right_correct for f in families),
        left_only_correct=left_only,
        right_only_correct=right_only,
        difference_pp=100 * (left_only - right_only) / len(pairs),
        bootstrap_95_interval_pp=bootstrap_interval(families, BOOTSTRAP_DRAWS),
        cluster_sign_flip_p=sign_flip_probability(
            tuple(f.left_correct - f.right_correct for f in families)
        ),
        pair_independence_mcnemar_p=mcnemar,
        families=families,
    )


def _adjust(effects: tuple[Effect, ...]) -> tuple[Effect, ...]:
    return tuple(
        effect.model_copy(update={"holm_adjusted_cluster_p": probability})
        for effect, probability in zip(
            effects, holm(tuple(e.cluster_sign_flip_p for e in effects)), strict=True
        )
    )


def _tables(analysis: Analysis) -> str:
    sections = []
    for title, effects in (
        ("Language comparisons (left minus right)", analysis.language_comparisons),
        ("Secondary source and feedback comparisons", analysis.secondary_comparisons),
        ("Mandatory checking within language", analysis.feedback_by_language),
    ):
        lines = [
            f"## {title}",
            "",
            "| Left / right | Pairs | Left / right correct | Difference (pp) | "
            "Pointwise family-bootstrap 95% interval (pp) | Family sign-flip p | "
            "Holm p (declared family) | Holm p (all 19) | "
            "Pair-independence McNemar p (sensitivity) |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for effect in effects:
            interval = effect.bootstrap_95_interval_pp
            language = f"{effect.language}: " if effect.language else ""
            lines.append(
                f"| {language}{effect.comparison.left} / {effect.comparison.right} | "
                f"{effect.pairs} | "
                f"{effect.left_correct} / {effect.right_correct} | {effect.difference_pp:+.2f} | "
                f"[{interval.lower_pp:+.2f}, {interval.upper_pp:+.2f}] | "
                f"{effect.cluster_sign_flip_p:.6g} | {effect.holm_adjusted_cluster_p:.6g} | "
                f"{effect.holm_adjusted_all_contrasts_p:.6g} | "
                f"{effect.pair_independence_mcnemar_p:.6g} |"
            )
        sections.append("\n".join(lines))
    return "# Reproduced exploratory white-paper tables\n\n" + "\n\n".join(sections) + "\n"


def write_analysis(project: Path, output: Path) -> Analysis:
    if output.exists():
        raise FileExistsError(output)
    inputs: list[FileDigest] = []

    def read(path: Path) -> bytes:
        raw = path.read_bytes()
        inputs.append(
            FileDigest(
                path=path.relative_to(project).as_posix(),
                sha256=hashlib.sha256(raw).hexdigest(),
                bytes=len(raw),
            )
        )
        return raw

    data = project / "data" / "recorded"
    manifest = DatasetManifest.model_validate_json(read(data / "manifest.json"))
    observations: list[Observation] = []
    ordinals = []
    for shard in manifest.files:
        if shard.table != "projections":
            continue
        raw = read(data / shard.path)
        require(
            len(raw) == shard.bytes and hashlib.sha256(raw).hexdigest() == shard.sha256,
            "Projection shard digest differs",
        )
        for line in raw.splitlines():
            saved = ProjectionMeasurement.model_validate_json(line)
            if saved.source.path != FINAL_PROJECTION:
                continue
            require(saved.source.sha256 == FINAL_PROJECTION_SHA256, "Final projection differs")
            row = saved.measurement
            require(row.recorded and row.graded, "Final projection contains ungraded observation")
            observations.append(
                Observation.model_validate(row.model_dump(include=set(Observation.model_fields)))
            )
            ordinals.append(saved.ordinal)
    rows = tuple(observations)
    require(
        len(rows) == len({r.id for r in rows}) == 6000 and sorted(ordinals) == list(range(6000)),
        "Expected exact 6000 final observations",
    )
    report_path = project / "data" / "analyses" / "source-control-v1" / "report.json"
    raw_report = read(report_path)
    require(
        hashlib.sha256(raw_report).hexdigest() == FINAL_REPORT_SHA256,
        "Final report digest differs",
    )
    report = Report.model_validate_json(raw_report)
    require(
        report.snapshot_mode == "final"
        and report.totals.source_correct == sum(r.source_correct for r in rows) == 2039,
        "Final report and observations differ",
    )
    language_comparisons = _adjust(
        tuple(
            paired_effect(rows, Comparison(axis="language", left=left, right=right))
            for left, right in combinations(LANGUAGES, 2)
        )
    )
    cs = tuple(row for row in rows if row.domain == ProblemDomain.CS)
    secondary = _adjust(
        tuple(
            paired_effect(cs, Comparison(axis="representation", left=left, right=right))
            for left, right in (
                ("plain", "golfed"),
                ("plain", "no-implementation"),
                ("golfed", "no-implementation"),
            )
        )
        + (paired_effect(rows, Comparison(axis="feedback", left="checked", right="raw")),)
    )
    feedback = _adjust(
        tuple(
            paired_effect(
                tuple(r for r in rows if r.language == language),
                Comparison(axis="feedback", left="checked", right="raw"),
            )
            for language in LANGUAGES
        )
    )
    combined = language_comparisons + secondary + feedback
    global_probabilities = holm(tuple(e.cluster_sign_flip_p for e in combined))
    combined = tuple(
        effect.model_copy(update={"holm_adjusted_all_contrasts_p": probability})
        for effect, probability in zip(combined, global_probabilities, strict=True)
    )
    language_end = len(language_comparisons)
    secondary_end = language_end + len(secondary)
    accuracy = tuple(
        AccuracyCell(
            model=model,
            language=language,
            attempts=len(selected),
            source_correct=sum(r.source_correct for r in selected),
            normal_correct=sum(r.source_correct and r.status == "completed" for r in selected),
        )
        for model in sorted({r.model for r in rows})
        for language in LANGUAGES
        for selected in (tuple(r for r in rows if r.model == model and r.language == language),)
    )
    analysis = Analysis(
        observations=len(rows),
        source_correct=sum(r.source_correct for r in rows),
        language_comparisons=combined[:language_end],
        secondary_comparisons=combined[language_end:secondary_end],
        feedback_by_language=combined[secondary_end:],
        model_language_accuracy=accuracy,
        resource_totals=report.totals,
        model_resources=tuple(
            ModelResources(model=g.dimensions["model"], statistics=g.statistics)
            for g in report.groups
            if set(g.dimensions) == {"model"}
        ),
    )
    inputs.append(
        FileDigest(
            path="scripts/whitepaper_analysis.py",
            sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            bytes=len(Path(__file__).read_bytes()),
        )
    )
    output.mkdir(parents=True)
    outputs = {
        "analysis.json": analysis.model_dump_json(indent=2) + "\n",
        "tables.md": _tables(analysis),
    }
    for name, content in outputs.items():
        (output / name).write_text(content)
    (output / "manifest.json").write_text(
        json.dumps(
            {
                "inputs": [item.model_dump() for item in inputs],
                "outputs": [
                    {"path": name, "sha256": hashlib.sha256(content.encode()).hexdigest()}
                    for name, content in outputs.items()
                ],
                "final_projection_path": FINAL_PROJECTION,
                "final_projection_sha256": FINAL_PROJECTION_SHA256,
                "model_program_and_nexus_calls": 0,
            },
            indent=2,
        )
        + "\n"
    )
    return analysis


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Fresh destination directory")
    args = parser.parse_args(argv)
    result = write_analysis(Path(__file__).resolve().parents[1], args.output)
    print(json.dumps({"observations": result.observations, "output": str(args.output)}))


if __name__ == "__main__":
    main()
