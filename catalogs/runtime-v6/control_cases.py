"""Evaluator-only authored programs; manual witnesses precede oracle/native output.

These are synthetic tests of the draft bounded control language, not production
incidents. A repeated Python subtree is serialized again as distinct source nodes.
"""

import json
import random
from pathlib import Path


def node(op, *children, payload=0):
    return op, payload, children


def integer(value):
    return node(0, payload=value)


def variable(name):
    return node(3, payload=name)


def function(parameter, body):
    return node(4, body, payload=parameter)


def let(name, value, body):
    return node(6, value, body, payload=name)


def assign(name, value):
    return node(7, value, payload=name)


def app(callee, argument):
    return node(5, callee, argument)


def seq(first, second):
    return node(16, first, second)


def emit(value):
    return node(17, value)


def callcc(procedure):
    return node(24, procedure)


def wind(before, body, after):
    return node(25, before, body, after)


def program(expression, fuel=300):
    records = []

    def visit(expression):
        op, payload, children = expression
        ids = [visit(child) for child in children]
        index = len(records)
        records.append([op, payload, *ids, *([-1] * (3 - len(ids)))])
        return index

    visit(expression)
    assert len(records) <= 48, len(records)
    return " ".join(map(str, [len(records), fuel, *(x for row in records for x in row)]))


def counter_tail():
    return seq(assign(1, node(18, variable(1), integer(1))),
               node(15, node(21, variable(1), integer(3)),
                    app(variable(0), variable(1)), variable(1)))


def saved_continuation():
    return callcc(function(2, seq(assign(0, variable(2)), integer(20))))


def authored():
    # Exact full outputs below were reasoned from draft 1 before either oracle
    # or native new-feature implementation existed. Keep revisions transparent.
    cases = [
        ("abortive-result", node(18, integer(10), callcc(function(
            0, seq(emit(integer(1)), app(variable(0), integer(7)))))),
         "OK I 17 F 284 T 1 I 1 H 0 K 1 W 0 A 0",
         "CALLCC invocation abandons its call site and supplies7 to pendingADD;16events."),
        ("returned-k", callcc(function(0, variable(0))),
         "OK K 0 F 294 T 0 H 0 K 1 W 0 A 0",
         "Captureidentity0 survives ordinary return;6events."),
        ("capture-before-typecheck", callcc(integer(5)),
         "ERROR TYPE F 296 T 0 H 0 K 1 W 0 A 0",
         "ASTcc,integer,capture,APPLY; K allocated before noncallable error."),
        ("ordinary-wind", wind(function(0, emit(integer(1))),
                                function(0, emit(integer(2))),
                                function(0, emit(integer(3)))),
         "OK I 2 F 280 T 3 I 1 I 2 I 3 H 0 K 0 W 1 A 0",
         "WIND+3lambdas+Walloc=5; each callback5events; bodyresult retained."),
        ("eager-wind-operands", wind(integer(0), emit(integer(2)), emit(integer(3))),
         "ERROR TYPE F 290 T 2 I 2 I 3 H 0 K 0 W 1 A 0",
         "All3operands complete before Walloc and before-APPLY type check;10events."),
        ("fatal-active-body", wind(function(0, emit(integer(1))),
                                    function(0, node(23, integer(0))),
                                    function(0, emit(integer(3)))),
         "ERROR TYPE F 286 T 1 I 1 H 0 K 0 W 1 A 1 0",
         "5setup+5before+4body events; fatalTYPE leavesW0 active, noaftercleanup."),
        ("missing-input", node(26, payload=3),
         "ERROR INPUT F 299 T 0 H 0 K 0 W 0 A 0",
         "Missing INPUT fails after its sole ASTentry."),
        ("multishot-live-unclosed-binding", let(0, node(2), let(1, integer(0),
            seq(saved_continuation(), counter_tail()))),
         "OK I 3 F 246 T 0 H 0 K 1 W 0 A 0",
         "Prefix16events, two14event loops then10event finish. Binder1 assignedbut"
         " never captured by source lambda; K must share its location, not rollback."),
        ("reenter-same-wind-multishot", let(0, node(2), let(1, integer(0), seq(
            wind(function(3, emit(integer(10))), function(3, saved_continuation()),
                 function(3, emit(integer(30)))), counter_tail()))),
         "OK I 3 F 209 T 6 I 10 I 30 I 10 I 30 I 10 I 30 H 0 K 1 W 1 A 0",
         "Prefixthroughnormalafter33events; each repeat adds14+5before+5after;"
         "finaltail10 =>91events. ReentrykeepsW0 and replaysbefore/after."),
    ]
    return [{"id": identity, "program": program(expression),
             "inputs": "0", "mode2_stdin": "2 " + program(expression) + " 0",
             "manual_expected": expected, "manual_derivation": derivation,
             "origin": "root-authored synthetic hand trace, contract draft1"}
            for identity, expression, expected, derivation in cases]


def authored_hooks():
    # Hand-derived before running these cases against either implementation.
    phase_tail = node(15, variable(2),
                      seq(assign(2, node(1, payload=0)), app(variable(1), integer(7))),
                      variable(5))
    save_after = callcc(function(4, seq(assign(1, variable(4)), integer(0))))
    escape_before = callcc(function(0, wind(
        function(1, app(variable(0), integer(7))), integer(8),
        function(1, emit(integer(3))))))
    exit_after = function(1, seq(emit(integer(30)), app(variable(0), integer(9))))
    ordinary_exit = wind(function(1, emit(integer(10))), function(1, integer(7)), exit_after)
    escape_after = callcc(function(0, seq(ordinary_exit, emit(integer(40)))))
    reentrant_before = function(3, node(15, variable(2), emit(integer(10)),
                                        app(variable(0), integer(90))))
    save_and_exit = callcc(function(4, seq(assign(1, variable(4)),
                                          app(variable(0), integer(20)))))
    reentrant_extent = wind(reentrant_before, function(3, save_and_exit),
                            function(3, emit(integer(30))))
    reentrant_tail = node(15, variable(2),
                          seq(assign(2, node(1, payload=0)), app(variable(1), integer(7))),
                          integer(99))
    reentrant = let(1, node(2), let(2, node(1, payload=1),
                    seq(callcc(function(0, reentrant_extent)), reentrant_tail)))
    after_extent = wind(function(3, emit(integer(10))),
                        function(3, app(variable(0), integer(20))),
                        function(3, seq(save_after, emit(integer(30)))))
    pending_after = let(1, node(2), let(2, node(1, payload=1),
                        let(5, callcc(function(0, after_extent)), phase_tail)))
    before_extent = wind(function(3, seq(save_after, emit(integer(10)))),
                         function(3, integer(20)), function(3, emit(integer(30))))
    saved_before = let(1, node(2), let(2, node(1, payload=1),
                       let(5, before_extent, phase_tail)))
    cases = [
        ("escape-before-body-typecheck", escape_before,
         "OK I 7 F 283 T 0 H 0 K 1 W 1 A 0",
         "5outercc+5windsetup+7beforeevents. Escape prevents both bodytypecheck"
         " andafter;Wallocatedbeforebefore,neveractivated."),
        ("escape-normal-after-abandons-return", escape_after,
         "OK I 9 F 270 T 2 I 10 I 30 H 0 K 1 W 1 A 0",
         "5outercc+1seq+5windsetup+5before+3body+11after=30. Newtransfer"
         " abandonsnormalwindreturnandpendingemit40."),
        ("reentrant-before-abandons-enter-transfer", reentrant,
         "OK I 99 F 235 T 2 I 10 I 30 H 0 K 2 W 1 A 0",
         "7prefix+5outercc+5windsetup+7before+14body+6exit=44;tail9,"
         "reentrybefore8,newcommit1,tailfalse3 =>65. BeforeinvokesK0 while"
         " enteringK1;W0isnotinstalledandtheolderpendingtransferisabandoned."),
        ("capture-after-restores-pending-transfer", pending_after,
         "OK I 20 F 237 T 3 I 10 I 30 I 30 H 0 K 2 W 1 A 0",
         "7prefix+5outercc+5windsetup+5before+6body+12afterprefix+3emit"
         "+1commit+1letbind+9tail+1resumecommit+3emit+1restoredcommit"
         "+1letbind+3tailfalse=63. SavedafterK restores pending K0transfer"
         " withitsoriginalvalue20, not its ownnewargument7."),
        ("capture-before-retains-allocated-wid", saved_before,
         "OK I 20 F 239 T 4 I 10 I 30 I 10 I 30 H 0 K 1 W 1 A 0",
         "7prefix+5windsetup+12beforeprefix+3emit+3body+5after+1letbind"
         "+9tail+1resumecommit+3emit+3body+5after+1letbind+3tailfalse=61."
         " Resumingcapturedpre-entrycallbackactivatessameW0;noallocationreplay."),
    ]
    return [{"id": identity, "program": program(expression), "inputs": "0",
             "mode2_stdin": "2 " + program(expression) + " 0",
             "manual_expected": expected, "manual_derivation": derivation,
             "origin": "root-authored synthetic hook hand trace before evaluating these cases"}
            for identity, expression, expected, derivation in cases]


def generated_programs():
    """Deterministic grammar, bounded by the actual48-node source domain.

    These cases are not independent task families. Grammar rejection is solely
    the published size limit; no output/reference/implementer score is consulted.
    """
    rng = random.Random(271828)

    def term(depth, continuations=(), integers=()):
        if continuations and rng.randrange(7) == 0:
            return app(variable(rng.choice(continuations)), integer(rng.randint(-20, 20)))
        if depth == 0:
            if integers and rng.randrange(3) == 0:
                return variable(rng.choice(integers))
            if rng.randrange(5) == 0:
                return node(26, payload=0)
            return integer(rng.randint(-20, 20))
        choice = rng.randrange(6)
        if choice == 0:
            return node(rng.choice((18, 19, 20)), term(depth - 1, continuations, integers),
                        term(depth - 1, continuations, integers))
        if choice == 1:
            available = sorted(set(range(4)) - set(continuations))
            if available:
                k = rng.choice(available)
                return callcc(function(k, term(depth - 1, continuations + (k,), integers)))
            return integer(5)
        if choice == 2:
            before = term(0, continuations, integers)
            after = term(0, continuations, integers)
            return wind(function(7, emit(before)),
                        function(7, term(depth - 1, continuations, integers)),
                        function(7, emit(after)))
        if choice == 3:
            name = 4 + depth % 3
            return let(name, term(depth - 1, continuations, integers),
                       term(depth - 1, continuations, integers + (name,)))
        if choice == 4:
            return seq(emit(term(depth - 1, continuations, integers)),
                       term(depth - 1, continuations, integers))
        return app(function(7, term(depth - 1, continuations, integers + (7,))),
                   term(0, continuations, integers))

    rows = []
    rejected_size = 0
    seen = set()
    while len(rows) < 40:
        expression = callcc(function(0, term(3, (0,))))
        fuel = rng.choice((25, 60, 120, 300))
        try:
            encoded = program(expression, fuel)
        except AssertionError:
            rejected_size += 1
            continue
        if encoded in seen:
            continue
        seen.add(encoded)
        index = len(rows)
        rows.append({"id": f"grammar-{index:03d}", "program": encoded,
                     "inputs": "0" if index % 11 == 0 else "1 " + str(rng.randint(-20, 20)),
                     "origin": "root-authored seeded typed control grammar271828, no output selection"})
    return rows, rejected_size


def control_seed_inventory():
    """Freeze authored source inputs before consulting native implementation outputs."""
    manuals = authored() + authored_hooks()
    rows = [{"id": row["id"], "program": row["program"], "inputs": row["inputs"],
             "origin": row["origin"]} for row in manuals]
    for row in manuals:
        spent = 300 - int(row["manual_expected"].split(" F ")[1].split()[0])
        for fuel in sorted({0, max(0, spent - 1), spent}):
            tokens = row["program"].split()
            tokens[1] = str(fuel)
            rows.append({"id": row["id"] + f"-fuel-{fuel}",
                         "program": " ".join(tokens), "inputs": row["inputs"],
                         "origin": "prospective boundary of root-hand-derived event count"})
    generated, rejected = generated_programs()
    return {"purpose": "Input-only prospective seed inventory, not a final benchmark catalog",
            "manual_seed_count": len(manuals), "grammar_seed": 271828,
            "grammar_size_rejections": rejected, "programs": rows + generated}


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "results/control-v6-development"
    path = out / "manual-witnesses-draft1.json"
    if path.exists():
        raise SystemExit("Refusing to overwrite prior manual expectations")
    path.write_text(json.dumps(authored(), indent=2) + "\n")
    print(path)
