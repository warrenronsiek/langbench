"""Fresh synthetic public inputs, with hand observables before oracle execution.

This is evaluator authoring data. It is never placed in an implementer packet.
"""


def node(op, *children, payload=0):
    return op, payload, children


def integer(value):
    return node(0, payload=value)


def variable(name):
    return node(3, payload=name)


def function(name, body):
    return node(4, body, payload=name)


def program(expression, fuel):
    records = []

    def visit(expression):
        op, payload, children = expression
        child_ids = [visit(child) for child in children]
        identity = len(records)
        records.append([op, payload, *child_ids, *([-1] * (3 - len(child_ids)))])
        return identity

    visit(expression)
    return " ".join(map(str, [len(records), fuel, *(item for row in records for item in row)]))


def public_inputs():
    old_literal = program(integer(47), 19)
    old_let = program(node(6, integer(6), node(18, variable(2), integer(4)), payload=2), 31)
    input_program = program(node(26, payload=1), 23)
    wind_program = program(node(25,
        function(2, node(17, integer(9))), function(2, node(26, payload=0)),
        function(2, node(17, integer(8)))), 57)
    abortive = program(node(18, integer(4), node(24,
        function(0, node(5, variable(0), integer(13))))), 61)
    ir = "2 1 17 0 1 -1 -1 0 0 3 0 0 34 1 30 0"
    returned_k = program(node(9, node(24, function(3, variable(3))), node(26, payload=0)), 43)
    ref_k = program(node(6, node(12, node(26, payload=0)),
        node(16, node(17, node(13, variable(0))),
             node(9, variable(0), node(24, function(1, variable(1))))), payload=0), 71)
    rows = [
        ("public-old-literal", "0 " + old_literal,
         ["OK I 47 F 18 T 0 H 0"], "One legacy AST entry; no extended effects."),
        ("public-old-compiled-let", "1 " + old_let,
         ["OK I 10 F 26 T 0 H 0"], "Five old AST entries; LET has no old binding charge."),
        ("public-indexed-input", "2 " + input_program + " 2 17 -4",
         ["OK I -4 F 22 T 0 H 0 K 0 W 0 A 0"], "INPUT index1 returns the second late value after one entry."),
        ("public-normal-wind", "2 " + wind_program + " 1 -6",
         ["OK I -6 F 39 T 2 I 9 I 8 H 0 K 0 W 1 A 0"],
         "Five WIND setup events, five before events, three body events, five after events."),
        ("public-compiled-abortive", "3 " + abortive + " 0",
         ["OK I 17 F 49 T 0 H 0 K 1 W 0 A 0"],
         "Seven AST entries plus capture, closure APPLY, parameter, K APPLY and commit; abort supplies13 to ADD."),
        ("public-direct-ir-input", "4 " + str(len(ir.split())) + " " + ir + " 2 91 -29",
         ["OK I -29 F 16 T 0 H 0 K 0 W 0 A 0"], "Direct IR has one TICK, INPUT1 and RETURN."),
        ("public-late-pair-and-k", "5 " + returned_k + " 1 6 1 -12",
         ["OK P K 0 I 6 F 35 T 0 H 0 K 1 W 0 A 0",
          "OK P K 0 I -12 F 35 T 0 H 0 K 1 W 0 A 0"],
         "Five AST entries plus capture/APPLY/parameter per run; each fresh run allocatesK0 and reads its own input."),
        ("public-fresh-ref-trace-and-k", "5 " + ref_k + " 1 -5 1 14",
         ["OK P R 0 K 0 F 54 T 1 I -5 H 1 0 I -5 K 1 W 0 A 0",
          "OK P R 0 K 0 F 54 T 1 I 14 H 1 0 I 14 K 1 W 0 A 0"],
         "Seventeen events per run: twelve AST entries plus LET binding, EMIT append, capture/APPLY/parameter. Each fresh run getsR0/K0."),
    ]
    return [dict(id=identity, stdin=stdin, manual_runs=observables,
                 manual_derivation=derivation,
                 origin="fresh synthetic public input authored by catalog assembler before public oracle evaluation")
            for identity, stdin, observables, derivation in rows]
