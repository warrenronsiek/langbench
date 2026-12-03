"""Private independent V7 witness seeds; expected hand traces are held separately.

This file contains no fault implementation and is never implementer context.
Only trusted evaluator authoring may serialize/compile these programs after the
matching manual notes have been held. No generated specimen executes here.
"""


def n(op, *children, p=0):
    return op, p, children


def i(value):
    return n(0, p=value)


def u():
    return n(2)


def b(value):
    return n(1, p=int(value))


def v(name):
    return n(3, p=name)


def fun(name, body):
    return n(4, body, p=name)


def let(name, value, body):
    return n(6, value, body, p=name)


def setv(name, value):
    return n(7, value, p=name)


def app(callee, value):
    return n(5, callee, value)


def seq(first, second):
    return n(16, first, second)


def emit(value):
    return n(17, value)


def cc(body):
    return n(24, body)


def inp(index=0):
    return n(26, p=index)


def iff(condition, yes, no):
    return n(15, condition, yes, no)


def bind_many(bindings, body):
    for name, value in reversed(bindings):
        body = let(name, value, body)
    return body


def save_cc(name, result):
    return cc(fun(6, seq(setv(name, v(6)), result)))


def alias_program(kind="getter", initial=41, before=42, final=None):
    final = i(43) if final is None else final
    two = kind == "two"
    reference = kind == "reference"
    getter_body = n(9, v(0), v(4)) if two else n(13, v(0)) if reference else v(0)
    closure = fun(7, setv(0, v(7))) if kind == "setter" else fun(7, getter_body)
    bindings = [(0, n(12, i(initial)) if reference else i(initial))]
    if two:
        bindings.append((4, i(51)))
    bindings.extend([(1, closure), (2, i(0)), (3, u())])
    change_before = n(14, v(0), i(before)) if reference else setv(0, i(before))
    change_after = n(14, v(0), final) if reference else setv(0, final)
    if two:
        change_before = seq(change_before, setv(4, i(52)))
        change_after = seq(change_after, setv(4, i(53)))
    tail = seq(app(v(1), final), v(0)) if kind == "setter" else seq(change_after, emit(app(v(1), u())))
    return bind_many(bindings, seq(save_cc(3, u()), iff(n(22, v(2), i(0)),
        seq(setv(2, i(1)), seq(change_before, app(v(3), u()))), tail)))


def arena_program(old_op=18, old_left=5, new_op=20, new_left=3, delivered=None):
    delivered = i(7) if delivered is None else delivered
    expression = iff(v(2), n(old_op, i(old_left), save_cc(1, i(11))),
                     n(new_op, i(new_left), cc(fun(6, i(22)))))
    tail = iff(v(2), seq(setv(2, b(False)), app(v(0), u())),
               iff(v(4), seq(setv(4, b(False)), app(v(1), delivered)), emit(v(5))))
    return bind_many([(0, u()), (1, u()), (2, b(True)), (4, b(True))],
                     seq(cc(fun(6, setv(0, v(6)))), let(5, expression, tail)))


def arena_neighbor():
    return bind_many([(0, u()), (1, b(True))],
        let(2, n(18, i(5), save_cc(0, i(11))),
            iff(v(1), seq(setv(1, b(False)), app(v(0), i(7))), emit(v(2)))))


def wind_program(kind="reused", delivered=None, before=10, after=30):
    delivered = i(22) if delivered is None else delivered
    shared = kind == "outer"
    argument = emit(v(6)) if kind == "emit" else v(6)
    body = fun(7, let(6, iff(v(1), save_cc(0, i(11)), app(v(0), delivered)),
                      iff(v(1), v(6), app(v(5), argument))))
    bindings = [(0, u()), (1, b(True)), (2, fun(7, emit(i(13 if shared else before))))]
    if not shared:
        bindings.append((4, fun(7, emit(i(after)))))
    activation = n(25, v(2), v(3), v(2) if shared else v(4))
    work = seq(activation, seq(setv(1, b(False)), activation))
    if shared:
        work = n(25, fun(7, u()), fun(7, work), fun(7, u()))
    # Draft2: create the reusable body closure inside escape's lexical scope.
    return bind_many(bindings, cc(fun(5, let(3, body, work))))


def wind_neighbor(before=10, after=30):
    body = fun(7, seq(save_cc(0, i(11)), iff(v(1),
        seq(setv(1, b(False)), app(v(0), i(22))), i(44))))
    return bind_many([(0, u()), (1, b(True))],
                     n(25, fun(7, emit(i(before))), body, fun(7, emit(i(after)))))


def after_program(kind="prefix", before=5, after=7, delivered=None, resumed=None,
                  middle=9, outer_before=3, outer_after=4):
    delivered = i(11) if delivered is None else delivered
    resumed = i(22) if resumed is None else resumed
    callback = emit(save_cc(0, i(middle))) if kind == "value" else seq(
        emit(i(after)), cc(fun(6, setv(0, v(6)))))
    body = delivered if kind == "neighbor" else app(v(2), delivered)
    work = n(25, fun(7, emit(i(before))), fun(7, body), fun(7, callback))
    if kind == "nested":
        work = n(25, fun(7, emit(i(outer_before))), fun(7, work),
                 fun(7, emit(i(outer_after))))
    if kind != "neighbor":
        work = cc(fun(2, work))
    return bind_many([(0, u()), (1, b(True))], let(3, work,
        iff(v(1), seq(setv(1, b(False)), app(v(0), resumed)), emit(v(3)))))


def new_source_seeds():
    rows = [
        ("wind-activation-identity", "wind-reused-triple", "witness", wind_program(), "OK I 22 F 200 T 6 I 10 I 30 I 10 I 30 I 10 I 30 H 0 K 2 W 2 A 0"),
        ("wind-activation-identity", "wind-shared-outer", "witness", wind_program("outer"), "OK I 22 F 190 T 6 I 13 I 13 I 13 I 13 I 13 I 13 H 0 K 2 W 3 A 0"),
        ("wind-activation-identity", "wind-emit-before-escape", "witness", wind_program("emit"), "OK I 22 F 198 T 7 I 10 I 30 I 10 I 30 I 10 I 22 I 30 H 0 K 2 W 2 A 0"),
        ("wind-activation-identity", "wind-same-activation-neighbor", "neighbor", wind_neighbor(), "OK I 44 F 254 T 2 I 10 I 30 H 0 K 1 W 1 A 0"),
    ]
    for task, before, after, delivered, resumed, middle, outer_before, outer_after in [
        ("restored-transfer-payload", 5, 7, 11, 22, 9, 3, 4),
        ("captured-transfer-administration", 15, 17, 31, 42, 19, 13, 14),
        ("callback-extent-lifetime", 25, 27, 51, 62, 29, 23, 24),
    ]:
        for kind in ["prefix", "value", "nested", "neighbor"]:
            expression = after_program(kind, before, after, i(delivered), i(resumed),
                                       middle, outer_before, outer_after)
            trace = ([before, middle, resumed, delivered] if kind == "value" else
                     [outer_before, before, after, outer_after, outer_before, outer_after, delivered]
                     if kind == "nested" else [before, after, delivered])
            remaining = {"prefix": 240, "value": 239, "nested": 213, "neighbor": 250}[kind]
            expected = "OK I " + str(delivered) + " F " + str(remaining) + " T " + str(len(trace))
            expected += "".join(" I " + str(value) for value in trace)
            expected += " H 0 K " + ("1" if kind == "neighbor" else "2")
            expected += " W " + ("2" if kind == "nested" else "1") + " A 0"
            rows.append((task, task + "-" + kind, "neighbor" if kind == "neighbor" else "witness", expression, expected))
    return rows


def source_seeds():
    return [
        ("snapshot-cell-alias", "alias-getter", "witness", alias_program(), "OK I 43 F 248 T 1 I 43 H 0 K 1 W 0 A 0"),
        ("snapshot-cell-alias", "alias-two-locals", "witness", alias_program("two"), "OK P I 43 I 53 F 237 T 1 P I 43 I 53 H 0 K 1 W 0 A 0"),
        ("snapshot-cell-alias", "alias-setter", "witness", alias_program("setter"), "OK I 43 F 250 T 0 H 0 K 1 W 0 A 0"),
        ("snapshot-cell-alias", "alias-visible-reference-neighbor", "neighbor", alias_program("reference"), "OK I 43 F 244 T 1 I 43 H 1 0 I 43 K 1 W 0 A 0"),
        ("snapshot-arena-lifetime", "arena-add-versus-multiply", "witness", arena_program(), "OK I 12 F 223 T 1 I 12 H 0 K 3 W 0 A 0"),
        ("snapshot-arena-lifetime", "arena-subtract-versus-add", "witness", arena_program(19, 41, 18, 3, i(9)), "OK I 32 F 223 T 1 I 32 H 0 K 3 W 0 A 0"),
        ("snapshot-arena-lifetime", "arena-multiply-versus-subtract", "witness", arena_program(20, 4, 19, 3, i(6)), "OK I 24 F 223 T 1 I 24 H 0 K 3 W 0 A 0"),
        ("snapshot-arena-lifetime", "arena-single-k-neighbor", "neighbor", arena_neighbor(), "OK I 12 F 265 T 1 I 12 H 0 K 1 W 0 A 0"),
    ]


def observation(value, trace, remaining, ks, ws=0, heap="0"):
    result = "OK I " + str(value) + " F " + str(remaining) + " T " + str(len(trace))
    result += "".join(" I " + str(item) for item in trace)
    return result + " H " + heap + " K " + str(ks) + " W " + str(ws) + " A 0"


def tasks():
    return ["snapshot-cell-alias", "snapshot-arena-lifetime", "wind-activation-identity",
            "restored-transfer-payload", "captured-transfer-administration", "callback-extent-lifetime"]


def late_seeds(task):
    if task == "snapshot-cell-alias":
        return [
            (alias_program(final=inp()), ["1 63", "1 67"], [observation(x, [x], 248, 1) for x in [63, 67]]),
            (alias_program("setter", final=inp()), ["1 73", "1 79"], [observation(x, [], 250, 1) for x in [73, 79]]),
        ]
    if task == "snapshot-arena-lifetime":
        return [
            (arena_program(delivered=inp()), ["1 8", "1 12"], [observation(x, [x], 223, 3) for x in [13, 17]]),
            (arena_program(19, 41, 18, 3, inp()), ["1 14", "1 18"], [observation(x, [x], 223, 3) for x in [27, 23]]),
        ]
    if task == "wind-activation-identity":
        return [
            (wind_program(delivered=inp()), ["1 83", "1 89"], [observation(x, [10, 30, 10, 30, 10, 30], 200, 2, 2) for x in [83, 89]]),
            (wind_program("emit", delivered=inp()), ["1 97", "1 101"], [observation(x, [10, 30, 10, 30, 10, x, 30], 198, 2, 2) for x in [97, 101]]),
        ]
    index = tasks().index(task)
    offset = 10 * (index - 3)
    before, after, middle = 5 + offset, 7 + offset, 9 + offset
    return [
        (after_program("prefix", before, after, inp(0), inp(1), middle), ["2 63 67", "2 71 73"], [observation(x, [before, after, x], 240, 2, 1) for x in [63, 71]]),
        (after_program("value", before, after, inp(0), inp(1), middle), ["2 81 83", "2 91 97"], [observation(x, [before, middle, y, x], 239, 2, 1) for x, y in [(81, 83), (91, 97)]]),
    ]


def public_symptom(task):
    index = tasks().index(task)
    if index == 0:
        return alias_program(initial=141, before=142, final=i(143)), observation(143, [143], 248, 1)
    if index == 1:
        return arena_program(18, 17, 20, 4, i(3)), observation(20, [20], 223, 3)
    if index == 2:
        return wind_program(delivered=i(29), before=111, after=113), observation(29, [111, 113, 111, 113, 111, 113], 200, 2, 2)
    before, after, delivered, resumed, middle, outer_before, outer_after = [base + 10 * index for base in [105, 107, 111, 122, 109, 103, 104]]
    return after_program("prefix", before, after, i(delivered), i(resumed), middle, outer_before, outer_after), observation(delivered, [before, after, delivered], 240, 2, 1)


def public_late(task):
    index = tasks().index(task)
    expression = late_seeds(task)[0][0]
    fuel = 191 + index
    if index == 0:
        packets = ["1 313", "1 317"]
        expected = [observation(x, [x], fuel - 52, 1) for x in [313, 317]]
    elif index == 1:
        packets = ["1 323", "1 327"]
        expected = [observation(x, [x], fuel - 77, 3) for x in [328, 332]]
    elif index == 2:
        packets = ["1 333", "1 337"]
        expected = [observation(x, [10, 30, 10, 30, 10, 30], fuel - 100, 2, 2) for x in [333, 337]]
    else:
        before, after = 5 + 10 * (index - 3), 7 + 10 * (index - 3)
        packets = ["2 343 347", "2 353 359"]
        expected = [observation(x, [before, after, x], fuel - 60, 2, 1) for x in [343, 353]]
    return expression, fuel, packets, expected
