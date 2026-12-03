"""Strict saved-output categories; no specimen execution in these tests."""
import runpy
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("verify_faults.py")
IR = "IR 2 1 80 0 1 -1 -1 0 0 2 1 7 30 0"
OBS = "OK I 7 F 50 T 1 I 2 H 1 0 I 9 K 1 W 1 A 0"


@pytest.mark.parametrize("actual,expected_category", [
    (IR + " RUN " + OBS.replace("I 7", "I 8"), "state_effect"),
    (IR + " RUN " + OBS.replace("F 50", "F 49"), "fuel_only"),
    (IR + " RUN " + OBS.replace("W 1 A 0", "W 2 A 0"), "metadata_only"),
    (IR + " RUN ERROR FUEL F 0 T 1 I 2 H 1 0 I 9 K 1 W 1 A 0", "fuel_termination_only"),
    ("IR_ERROR STORAGE", "ir_rejection"),
])
def test_strict_categories_do_not_certify_serializer_or_fuel_failures(actual, expected_category):
    module = runpy.run_path(str(SCRIPT))
    parser = module["parser"]()
    row = module["classify"]({"stdin": "3 data", "stdout": IR + " RUN " + OBS}, actual, parser)
    assert row["category"] == expected_category


def test_both_mode5_runs_and_opaque_continuation_identity_are_preserved():
    module = runpy.run_path(str(SCRIPT))
    parser = module["parser"]()
    expected = IR + " RUN1 " + OBS + " RUN2 " + OBS
    actual = IR + " RUN1 " + OBS + " RUN2 " + OBS.replace("0 I 9", "0 I 10")
    assert module["classify"]({"stdin": "5 data", "stdout": expected}, actual, parser)["category"] == "state_effect"
    k = OBS.replace("OK I 7", "OK K 0").replace("K 1 W", "K 2 W")
    assert module["classify"]({"stdin": "2 data", "stdout": k}, k.replace("OK K 0", "OK K 1"), parser)["category"] == "identity_only"


@pytest.mark.parametrize("reason", ["LENGTH", "OPERAND"])
def test_declared_typed_ir_errors_are_wellformed_exact_observations(reason):
    module = runpy.run_path(str(SCRIPT))
    line = "IR_ERROR " + reason
    row = module["classify"]({"stdin": "4 data", "stdout": line}, line, module["parser"]())
    assert row["wellformed"] and row["passed"]
