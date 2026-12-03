# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic outcomes exercise paired denominators without inference or programs.
from langbench.catalog.models import Language, ProblemDomain, Representation
from scripts.source_control_analysis import Feedback, Observation, paired, summarize


def row(
    identifier: str, feedback: Feedback, representation: str, correct: bool | None
) -> Observation:
    return Observation(
        id=identifier,
        arm=identifier,
        population="no-implementation" if representation == "no-implementation" else "cs-existing",
        transport="openrouter",
        feedback=feedback,
        model="probe",
        task="cs-ledger",
        domain=ProblemDomain.CS,
        language=Language.PYTHON,
        representation=Representation(representation),
        repetition=0,
        recorded=correct is not None,
        graded=correct is not None,
        status="completed" if correct is not None else "pending",
        source_correct=correct,
        program_outcome="exact_success" if correct else "ungraded",
    )


def test_pairing_retains_missing_partners_in_denominator() -> None:
    observations = [row("raw", "raw", "plain", True), row("checked", "checked", "plain", None)]
    contrast = paired(observations, "feedback", "raw", "checked")
    assert contrast.scheduled_pairs == 1
    assert contrast.both_graded == 0 and contrast.unavailable_pairs == 1
    assert contrast.left_correct == 1 and contrast.right_correct == 0
    assert summarize(observations).scheduled == 2
    assert summarize(observations).graded == 1


def test_cs_source_contrast_does_not_pool_business_or_golfed() -> None:
    observations = [
        row("plain", "raw", "plain", True),
        row("stub", "raw", "no-implementation", False),
        row("golf", "raw", "golfed", False),
    ]
    contrast = paired(observations, "source", "plain", "no-implementation")
    assert contrast.scheduled_pairs == 1 and contrast.left_only_success == 1
    assert contrast.left_correct == 1 and contrast.right_correct == 0
