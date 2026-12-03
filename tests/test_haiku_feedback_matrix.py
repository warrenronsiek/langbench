# @feature experiments
# @spec docs/features/experiments.md
"""Check paired slot custody without a provider, runtime, or registered plan."""

import pytest

from langbench.experiments.plan import Attempt
from scripts.haiku_feedback_matrix import verify_attempt_pairs


def _attempt(identifier: str, repetition: int) -> Attempt:
    return Attempt(
        id=identifier, variant="cs-cache/java/plain", model="haiku55", repetition=repetition
    )


def test_matches_coordinates_not_attempt_ids_and_rejects_missing_pairs() -> None:
    raw = (_attempt("r0", 0), _attempt("r1", 1))
    checked = (_attempt("c1", 1), _attempt("c0", 0))
    expected = {("cs-cache/java/plain", "haiku55", 0), ("cs-cache/java/plain", "haiku55", 1)}
    assert verify_attempt_pairs(raw, checked, expected) == 2
    with pytest.raises(ValueError, match="exact scheduled coordinates"):
        verify_attempt_pairs(raw, (checked[0], checked[0]), expected)
    with pytest.raises(ValueError, match="distinct attempt IDs"):
        verify_attempt_pairs(raw, (_attempt("r0", 0), checked[0]), expected)
