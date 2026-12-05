# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic matched conversations test cluster inference and population guards.
from pathlib import Path

import pytest

from langbench.catalog.models import ProblemDomain
from scripts.whitepaper_analysis import (
    Comparison,
    FamilyDifference,
    Observation,
    bootstrap_interval,
    holm,
    paired_effect,
    sign_flip_probability,
    write_analysis,
)


def observation(identifier: str, language: str, success: bool, **changes: object) -> Observation:
    return Observation.model_validate(
        {
            "id": identifier,
            "task": "cs-orders",
            "domain": "cs",
            "model": "fixed-instrument",
            "language": language,
            "representation": "plain",
            "feedback": "raw",
            "repetition": 0,
            "source_correct": success,
            "status": "completed",
            **changes,
        }
    )


def test_language_pairing_keeps_task_and_repetition_and_reports_discordance() -> None:
    rows = (
        observation("a", "python", True),
        observation("b", "rust", False),
        observation("c", "python", False, repetition=1),
        observation("d", "rust", True, repetition=1),
    )
    result = paired_effect(rows, Comparison(axis="language", left="python", right="rust"))
    assert result.pairs == 2
    assert (result.left_correct, result.right_correct) == (1, 1)
    assert (result.left_only_correct, result.right_only_correct) == (1, 1)
    assert result.difference_pp == 0
    assert result.cluster_sign_flip_p == 1
    assert len(result.families) == 1
    with pytest.raises(ValueError, match="paired coordinates"):
        paired_effect(rows[:-1], Comparison(axis="language", left="python", right="rust"))
    with pytest.raises(ValueError, match="Duplicate"):
        paired_effect(rows + rows[:1], Comparison(axis="language", left="python", right="rust"))


def test_a_task_family_cannot_silently_span_bootstrap_domain_strata() -> None:
    rows = (
        observation("a", "python", True),
        observation("b", "rust", False),
        observation("c", "python", True, repetition=1, domain="business"),
        observation("d", "rust", False, repetition=1, domain="business"),
    )
    with pytest.raises(ValueError, match="Task family spans domains"):
        paired_effect(rows, Comparison(axis="language", left="python", right="rust"))


def test_cluster_test_does_not_count_repeated_conversations_as_families() -> None:
    assert sign_flip_probability((100, 0)) == 1
    assert sign_flip_probability((1,) * 8) == 2 / 256
    assert sign_flip_probability((0, 0)) == 1


def test_bootstrap_preserves_domain_mixture_and_cluster_sizes() -> None:
    families = (
        FamilyDifference(
            task="cs-a", domain=ProblemDomain.CS, pairs=3, left_correct=3, right_correct=0
        ),
        FamilyDifference(
            task="cs-b", domain=ProblemDomain.CS, pairs=3, left_correct=3, right_correct=0
        ),
        FamilyDifference(
            task="business-a",
            domain=ProblemDomain.BUSINESS,
            pairs=1,
            left_correct=0,
            right_correct=1,
        ),
    )
    interval = bootstrap_interval(families, 500)
    assert interval.lower_pp == pytest.approx(500 / 7)
    assert interval.upper_pp == pytest.approx(500 / 7)


def test_holm_controls_the_declared_comparison_family_without_reordering() -> None:
    assert holm((0.02, 0.9, 0.01)) == pytest.approx((0.04, 0.9, 0.03))


def test_resource_report_requires_its_exact_approved_byte_version(tmp_path: Path) -> None:
    project = Path(__file__).resolve().parents[1]
    changed = tmp_path / "changed"
    (changed / "data").mkdir(parents=True)
    (changed / "data" / "recorded").symlink_to(project / "data" / "recorded")
    report = changed / "data" / "analyses" / "source-control-v1" / "report.json"
    report.parent.mkdir(parents=True)
    report.write_bytes((project / report.relative_to(changed)).read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Final report digest differs"):
        write_analysis(changed, tmp_path / "rejected")
    assert not (tmp_path / "rejected").exists()


def test_committed_study_analysis_reproduces_language_and_source_denominators(
    tmp_path: Path,
) -> None:
    project = Path(__file__).resolve().parents[1]
    result = write_analysis(project, tmp_path / "analysis")
    assert result.observations == 6000
    assert result.source_correct == 2039
    assert len(result.language_comparisons) == 10
    assert all(c.pairs == 1200 and len(c.families) == 20 for c in result.language_comparisons)
    plain = next(c for c in result.secondary_comparisons if c.comparison.right == "golfed")
    assert (plain.pairs, plain.left_correct, plain.right_correct) == (1500, 640, 583)
    assert (plain.left_only_correct, plain.right_only_correct) == (155, 98)
    assert len(plain.families) == 10
    feedback = result.secondary_comparisons[-1]
    assert (feedback.left_correct, feedback.right_correct) == (1030, 1009)
    assert (feedback.left_only_correct, feedback.right_only_correct) == (212, 191)
    assert result.feedback_by_language[0].language == "python"
    for effect in result.language_comparisons:
        assert effect.holm_adjusted_all_contrasts_p is not None
        assert effect.holm_adjusted_cluster_p is not None
        assert effect.holm_adjusted_all_contrasts_p >= effect.holm_adjusted_cluster_p
    assert (tmp_path / "analysis" / "analysis.json").exists()
    with pytest.raises(FileExistsError):
        write_analysis(project, tmp_path / "analysis")
