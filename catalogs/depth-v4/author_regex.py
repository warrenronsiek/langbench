"""Evaluator-only prioritized regex authoring: immutable AST oracle vs tagged VM.

No generated specimen executes on the host. Use --verify to exercise Docker.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
FAMILY = "prioritized-regex"
SEED = 2026110403


def literal(value): return (1, value)
def cat(left, right): return (3, left, right)
def alt(left, right): return (4, left, right)
def repeat(child, low, high, greedy=1): return (5, child, low, high, greedy)
def capture(child, group): return (6, child, group)
def ref(group): return (7, group)
def look(child, positive=1): return (8, child, positive)


def encode(pattern, text, mode=0):
    nodes = []
    def emit(node):
        kind = node[0]
        row = [kind, 0, 0, 0, 0]
        if kind in (1, 7): row[1] = node[1]
        elif kind in (3, 4): row[1:3] = [emit(node[1]), emit(node[2])]
        elif kind == 5: row[1:5] = [emit(node[1]), *node[2:]]
        elif kind in (6, 8): row[1:3] = [emit(node[1]), node[2]]
        nodes.append(row)
        return len(nodes) - 1
    emit(pattern)
    return " ".join(map(str, [mode, len(text), *text, len(nodes), *itertools.chain.from_iterable(nodes)]))


def decode(line):
    data = list(map(int, line.split()))
    mode, length = data[:2]
    text = tuple(data[2:2 + length])
    offset = 2 + length
    count = data[offset]
    assert len(data) == offset + 1 + 5 * count
    nodes = [tuple(data[offset + 1 + 5 * index:offset + 6 + 5 * index]) for index in range(count)]
    return mode, text, nodes


def ast_matches(nodes, node, text, position, captures):
    """Ordered immutable denotation; no bytecode, jumps, or VM state stack."""
    kind, left, right, high, greedy = nodes[node]
    if kind == 0:
        yield position, captures
    elif kind == 1:
        if position < len(text) and text[position] == left: yield position + 1, captures
    elif kind == 2:
        if position < len(text): yield position + 1, captures
    elif kind == 3:
        for middle, updated in ast_matches(nodes, left, text, position, captures):
            yield from ast_matches(nodes, right, text, middle, updated)
    elif kind == 4:
        yield from ast_matches(nodes, left, text, position, captures)
        yield from ast_matches(nodes, right, text, position, captures)
    elif kind == 5:
        def repetitions(count, cursor, state):
            if not greedy and count >= right: yield cursor, state
            if count < high:
                for after, updated in ast_matches(nodes, left, text, cursor, state):
                    yield from repetitions(count + 1, after, updated)
            if greedy and count >= right: yield cursor, state
        yield from repetitions(0, position, captures)
    elif kind == 6:
        opened = list(captures)
        opened[2 * right:2 * right + 2] = [position, -1]
        for end, updated in ast_matches(nodes, left, text, position, tuple(opened)):
            values = list(updated)
            values[2 * right:2 * right + 2] = [position, end]
            values[6] = (*values[6], (right, position, end))
            yield end, tuple(values)
    elif kind == 7:
        start, end = captures[2 * left:2 * left + 2]
        if start >= 0 and end >= start and text[position:position + end - start] == text[start:end] and position + end - start <= len(text):
            yield position + end - start, captures
    elif kind == 8:
        found = next(ast_matches(nodes, left, text, position, captures), None)
        if right and found is not None: yield position, found[1]
        elif not right and found is None: yield position, captures
    elif kind == 9:
        if position == 0: yield position, captures
    elif kind == 10:
        if position == len(text): yield position, captures


def oracle(line):
    mode, text, nodes = decode(line)
    for start in (range(len(text) + 1) if mode == 0 else [0]):
        for end, captures in ast_matches(nodes, len(nodes) - 1, text, start, (-1,) * 6 + ((),)):
            if mode == 0 or end == len(text):
                result=[1,start,end,*captures[:6]]
                for group in range(3):
                    events=[(left,right) for identity,left,right in captures[6] if identity==group]
                    result += [len(events), *itertools.chain.from_iterable(events)]
                return " ".join(map(str, result))
    return "0"


def bounds(line):
    """Conservative branch/work envelope, independent of particular test text."""
    mode, text, nodes = decode(line)
    sizes, paths, work, depths = [], [], [], []
    for index, (kind, left, right, high, greedy) in enumerate(nodes):
        assert 0 <= kind <= 10
        if kind in (3, 4):
            assert 0 <= left < index and 0 <= right < index
            size = sizes[left] + sizes[right] + (2 if kind == 4 else 0)
            path = paths[left] * paths[right] if kind == 3 else paths[left] + paths[right]
            effort = work[left] + paths[left] * work[right] if kind == 3 else work[left] + work[right]
            depth = max(depths[left], depths[right])
        elif kind == 5:
            assert 0 <= left < index and 0 <= right <= high <= 3 and greedy in (0, 1)
            size = sizes[left] * high + high - right
            path = sum(paths[left] ** count for count in range(right, high + 1))
            effort = (work[left] + 1) * sum(paths[left] ** count for count in range(high + 1))
            depth = depths[left]
        elif kind in (6, 8):
            assert 0 <= left < index
            assert 0 <= right <= (2 if kind == 6 else 1)
            size = sizes[left] + 2 if kind == 6 else 1
            path = paths[left] if kind == 6 else 1
            effort = work[left] + (2 * paths[left] if kind == 6 else 2)
            depth = depths[left] + (kind == 8)
        else:
            assert kind not in (1, 7) or 0 <= left <= (3 if kind == 1 else 2)
            size, path, effort, depth = (0 if kind == 0 else 1), 1, 1, 0
        sizes.append(size); paths.append(path); work.append(effort); depths.append(depth)
    assert mode in (0, 1) and len(text) <= 16 and set(text) <= {0, 1, 2, 3}
    groups = [row[2] for row in nodes if row[0] == 6]
    assert len(groups) == len(set(groups)), "each capture group has one AST declaration"
    assert 1 <= len(nodes) <= 32 and max(sizes) <= 512 and max(paths) <= 256 and max(work) <= 8192 and max(depths) <= 2
    return {"nodes": len(nodes), "instructions": max(sizes), "paths": max(paths), "work": max(work), "look_depth": max(depths)}


def native_body():
    """Legacy compiler and prioritized backtracking VM; extension supplied later."""
    return '''
mode = tokens[0]
text_length = tokens[1]
text_values = [0] * 16
for text_index in range(text_length):
    text_values[text_index] = tokens[2 + text_index]
node_count = tokens[2 + text_length]
node_kind = [0] * 32
node_left = [0] * 32
node_right = [0] * 32
node_high = [0] * 32
node_greedy = [0] * 32
code_op = [0] * 16416
code_x = [0] * 16416
code_y = [0] * 16416
code_size = [0] * 32
for node_index in range(node_count):
    input_offset = 3 + text_length + 5 * node_index
    node_kind[node_index] = tokens[input_offset]
    node_left[node_index] = tokens[input_offset + 1]
    node_right[node_index] = tokens[input_offset + 2]
    node_high[node_index] = tokens[input_offset + 3]
    node_greedy[node_index] = tokens[input_offset + 4]
    kind = node_kind[node_index]
    left = node_left[node_index]
    right = node_right[node_index]
    high = node_high[node_index]
    base = 513 * node_index
    write_position = 0
    copy_node = -1
    copies = 0
    if kind == 3:
        copies = 2
    if kind == 4:
        code_op[base] = 3
        code_x[base] = 1
        code_y[base] = code_size[left] + 2
        write_position = 1
        copies = 2
    if kind == 5:
        copies = high
    for copy_index in range(copies):
        copy_node = left
        if kind == 3 or kind == 4:
            if copy_index == 1:
                copy_node = right
        if kind == 5:
            if copy_index >= right:
                code_op[base + write_position] = 3
                code_x[base + write_position] = write_position + 1
                code_y[base + write_position] = code_size[left] * high + high - right
                write_position += 1
        source_base = 513 * copy_node
        copy_start = write_position
        for instruction_index in range(code_size[copy_node]):
            source = source_base + instruction_index
            destination = base + write_position
            code_op[destination] = code_op[source]
            code_x[destination] = code_x[source]
            code_y[destination] = code_y[source]
            if code_op[source] == 3 or code_op[source] == 4:
                code_x[destination] += copy_start
            if code_op[source] == 3:
                code_y[destination] += copy_start
            write_position += 1
        if kind == 4:
            if copy_index == 0:
                code_op[base + write_position] = 4
                code_x[base + write_position] = code_size[left] + code_size[right] + 2
                write_position += 1
    if kind == 1 or kind == 2 or kind == 9 or kind == 10:
        code_op[base] = kind
        code_x[base] = left
        write_position = 1
    if kind == 6 or kind == 7 or kind == 8:
        code_op[base] = 12
        write_position = 1
    code_size[node_index] = write_position
    code_op[base + write_position] = 0
frame_node = [0] * 3
frame_pc = [0] * 3
frame_cursor = [0] * 3
frame_caps = [0] * 18
frame_stack = [0] * 3
saved_pc = [0] * 768
saved_cursor = [0] * 768
saved_caps = [0] * 4608
found = 0
match_start = -1
match_end = -1
answer_caps = [0] * 6
for search_start in range(text_length + 1):
    if mode == 1 and search_start > 0:
        break
    frame = 0
    frame_node[0] = node_count - 1
    frame_pc[0] = 0
    frame_cursor[0] = search_start
    frame_stack[0] = 0
    for capture_index in range(6):
        frame_caps[capture_index] = -1
    outcome = 0
    while outcome == 0:
        active_node = frame_node[frame]
        pc = frame_pc[frame]
        cursor = frame_cursor[frame]
        location = 513 * active_node + pc
        operation = code_op[location]
        argument = code_x[location]
        branch = code_y[location]
        failed = 0
        succeeded = 0
        if operation == 0:
            if frame == 0 and mode == 1 and cursor != text_length:
                failed = 1
            else:
                succeeded = 1
        elif operation == 1:
            if cursor >= text_length:
                failed = 1
            elif text_values[cursor] != argument:
                failed = 1
            else:
                frame_cursor[frame] += 1
                frame_pc[frame] += 1
        elif operation == 2:
            if cursor >= text_length:
                failed = 1
            else:
                frame_cursor[frame] += 1
                frame_pc[frame] += 1
        elif operation == 3:
            slot = 256 * frame + frame_stack[frame]
            saved_pc[slot] = branch
            saved_cursor[slot] = cursor
            for capture_index in range(6):
                saved_caps[slot * 6 + capture_index] = frame_caps[frame * 6 + capture_index]
            frame_stack[frame] += 1
            frame_pc[frame] = argument
        elif operation == 4:
            frame_pc[frame] = argument
        elif operation == 9:
            if cursor == 0:
                frame_pc[frame] += 1
            else:
                failed = 1
        elif operation == 10:
            if cursor == text_length:
                frame_pc[frame] += 1
            else:
                failed = 1
        else:
            failed = 1
        if succeeded == 1:
            found = 1
            match_start = search_start
            match_end = cursor
            for capture_index in range(6):
                answer_caps[capture_index] = frame_caps[capture_index]
            outcome = 1
        if failed == 1:
            if frame_stack[frame] > 0:
                frame_stack[frame] -= 1
                slot = 256 * frame + frame_stack[frame]
                frame_pc[frame] = saved_pc[slot]
                frame_cursor[frame] = saved_cursor[slot]
                for capture_index in range(6):
                    frame_caps[frame * 6 + capture_index] = saved_caps[slot * 6 + capture_index]
            else:
                outcome = 2
    if found == 1:
        break
if found == 0:
    emit_number(0)
else:
    emit_number(1)
    emit_number(match_start)
    emit_number(match_end)
    for capture_index in range(6):
        emit_number(answer_caps[capture_index])
    for history_group in range(3):
        emit_number(0)
'''


def load_native():
    spec = importlib.util.spec_from_file_location("depth_native_regex", ROOT / "native.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def extension_body():
    body = native_body()
    body = body.replace('    if kind == 5:\n        copies = high\n', '''    if kind == 5:
        copies = high
    if kind == 6:
        code_op[base] = 5
        code_x[base] = right
        write_position = 1
        copies = 1
''')
    body = body.replace('                write_position += 1\n        source_base', '''                if node_greedy[node_index] == 0:
                    swap_target = code_x[base + write_position]
                    code_x[base + write_position] = code_y[base + write_position]
                    code_y[base + write_position] = swap_target
                write_position += 1
        source_base''')
    body = body.replace('    if kind == 6 or kind == 7 or kind == 8:\n        code_op[base] = 12\n        write_position = 1\n', '''    if kind == 6:
        code_op[base + write_position] = 6
        code_x[base + write_position] = right
        write_position += 1
    if kind == 7 or kind == 8:
        code_op[base] = kind
        code_x[base] = left
        code_y[base] = right
        write_position = 1
''')
    body = body.replace('frame_node = [0] * 3', '''frame_positive = [0] * 3
frame_history = [0] * 3
saved_history = [0] * 768
history_parent = [0] * 140000
history_group_id = [0] * 140000
history_start = [0] * 140000
history_end = [0] * 140000
history_reverse = [0] * 8192
history_count = 0
answer_history = 0
frame_node = [0] * 3''')
    body = body.replace('    frame_stack[0] = 0', '    frame_stack[0] = 0\n    frame_history[0] = 0')
    body = body.replace('            saved_pc[slot] = branch', '            saved_history[slot] = frame_history[frame]\n            saved_pc[slot] = branch')
    body = body.replace('        elif operation == 9:', '''        elif operation == 5:
            frame_caps[frame * 6 + 2 * argument] = cursor
            frame_caps[frame * 6 + 2 * argument + 1] = -1
            frame_pc[frame] += 1
        elif operation == 6:
            frame_caps[frame * 6 + 2 * argument + 1] = cursor
            history_count += 1
            history_parent[history_count] = frame_history[frame]
            history_group_id[history_count] = argument
            history_start[history_count] = frame_caps[frame * 6 + 2 * argument]
            history_end[history_count] = cursor
            frame_history[frame] = history_count
            frame_pc[frame] += 1
        elif operation == 7:
            capture_start = frame_caps[frame * 6 + 2 * argument]
            capture_end = frame_caps[frame * 6 + 2 * argument + 1]
            if capture_start < 0 or capture_end < capture_start:
                failed = 1
            elif cursor + capture_end - capture_start > text_length:
                failed = 1
            else:
                for compare_index in range(capture_end - capture_start):
                    if text_values[cursor + compare_index] != text_values[capture_start + compare_index]:
                        failed = 1
                if failed == 0:
                    frame_cursor[frame] += capture_end - capture_start
                    frame_pc[frame] += 1
        elif operation == 8:
            frame_pc[frame] += 1
            frame += 1
            frame_node[frame] = argument
            frame_pc[frame] = 0
            frame_cursor[frame] = cursor
            frame_stack[frame] = 0
            frame_positive[frame] = branch
            frame_history[frame] = frame_history[frame - 1]
            for capture_index in range(6):
                frame_caps[frame * 6 + capture_index] = frame_caps[(frame - 1) * 6 + capture_index]
            continue
        elif operation == 9:''')
    start = body.index('        if succeeded == 1:\n')
    end = body.index('    if found == 1:\n', start)
    body = body[:start] + '''        terminal = 0
        if succeeded == 1:
            terminal = 1
        if failed == 1:
            terminal = 2
        while terminal != 0:
            if terminal == 2 and frame_stack[frame] > 0:
                frame_stack[frame] -= 1
                slot = 256 * frame + frame_stack[frame]
                frame_pc[frame] = saved_pc[slot]
                frame_cursor[frame] = saved_cursor[slot]
                frame_history[frame] = saved_history[slot]
                for capture_index in range(6):
                    frame_caps[frame * 6 + capture_index] = saved_caps[slot * 6 + capture_index]
                terminal = 0
            elif frame == 0:
                outcome = terminal
                if terminal == 1:
                    found = 1
                    match_start = search_start
                    match_end = frame_cursor[0]
                    answer_history = frame_history[0]
                    for capture_index in range(6):
                        answer_caps[capture_index] = frame_caps[capture_index]
                terminal = 0
            else:
                positive = frame_positive[frame]
                if terminal == 1 and positive == 1:
                    frame_history[frame - 1] = frame_history[frame]
                    for capture_index in range(6):
                        frame_caps[(frame - 1) * 6 + capture_index] = frame_caps[frame * 6 + capture_index]
                frame -= 1
                if terminal == 1 and positive == 1:
                    terminal = 0
                elif terminal == 2 and positive == 0:
                    terminal = 0
                else:
                    terminal = 2
''' + body[end:]
    body = body.replace('    for history_group in range(3):\n        emit_number(0)', '''    history_length = 0
    history_cursor = answer_history
    while history_cursor != 0:
        history_reverse[history_length] = history_cursor
        history_length += 1
        history_cursor = history_parent[history_cursor]
    for history_group in range(3):
        group_count = 0
        for history_index in range(history_length):
            entry = history_reverse[history_index]
            if history_group_id[entry] == history_group:
                group_count += 1
        emit_number(group_count)
        for history_index in range(history_length):
            entry = history_reverse[history_length - history_index - 1]
            if history_group_id[entry] == history_group:
                emit_number(history_start[entry])
                emit_number(history_end[entry])''')
    return body


def native_program(complete=True):
    return ast.unparse(ast.parse(extension_body() if complete else native_body())) + "\n"


WITNESSES = [
    (cat(capture(alt(literal(0), cat(literal(0), literal(1))), 0), ref(0)), [0, 1, 0, 1], 1, "1 0 4 0 2 -1 -1 -1 -1 1 0 2 0 0"),
    (cat(look(capture(repeat((2,), 0, 3), 0)), ref(0)), [0, 1, 2], 1, "1 0 3 0 3 -1 -1 -1 -1 1 0 3 0 0"),
    (cat(repeat(capture((2,), 0), 1, 3, 0), ref(0)), [0, 1, 1], 1, "1 0 3 1 2 -1 -1 -1 -1 2 0 1 1 2 0 0"),
    (cat(look(capture(literal(1), 1), 0), capture(literal(0), 0)), [0], 1, "1 0 1 0 1 -1 -1 -1 -1 1 0 1 0 0"),
    (cat(look(capture(alt(literal(0), cat(literal(0), literal(1))), 0)), ref(0)), [0, 1], 1, "0"),
]


def patterns():
    zero, one, two, any_symbol, empty = literal(0), literal(1), literal(2), (2,), (0,)
    return [
        cat(capture(repeat(alt(cat(zero, one), zero), 0, 3), 0), ref(0)),
        cat(capture(repeat(alt(zero, cat(zero, one)), 0, 3, 0), 0), cat(ref(0), (10,))),
        cat(look(capture(repeat(any_symbol, 0, 3), 0)), cat(ref(0), two)),
        cat(look(capture(alt(zero, cat(zero, one)), 0)), cat(ref(0), one)),
        cat(look(cat(capture(any_symbol, 0), ref(0)), 0), repeat(any_symbol, 1, 3, 0)),
        cat(repeat(capture(alt(empty, zero), 0), 1, 3), ref(0)),
        cat(capture(cat(look(capture(alt(zero, one), 1)), any_symbol), 0), cat(ref(1), ref(0))),
        cat(alt(capture(cat(zero, one), 0), capture(zero, 1)), alt(ref(0), ref(1))),
        cat(capture(repeat(any_symbol, 0, 3, 0), 0), cat(one, cat(ref(0), (10,)))),
        cat(repeat(capture(alt(cat(zero, one), one), 0), 1, 3), cat(ref(0), (10,))),
        cat(capture(repeat(alt(zero,one),1,2),0),cat(look(capture(repeat(any_symbol,0,2),1)),cat(capture(ref(0),2),cat(ref(1),(10,))))),
        cat(capture(repeat(alt(zero, one), 0, 2), 0), cat(look(ref(0), 0), repeat(any_symbol, 0, 3))),
        cat((9,), cat(capture(repeat(any_symbol, 0, 2), 0), cat(ref(0), (10,)))),
        cat(capture(empty, 0), cat(look(ref(0)), cat(ref(0), repeat(any_symbol, 0, 3, 0)))),
        cat(repeat(cat(look(one, 0), capture(any_symbol, 0)), 0, 3), cat(one, ref(0))),
        cat(look(cat(capture(repeat(any_symbol, 1, 3, 0), 0), one)), cat(ref(0), one)),
        cat(alt(cat(capture(zero, 0), one), zero), alt(ref(0), empty)),
        cat(capture(repeat(alt(cat(zero, zero), zero), 1, 3, 0), 0), ref(0)),
        cat(look(cat(capture(repeat(any_symbol, 0, 2), 0), two), 0), cat(ref(0), two)),
        cat(capture(alt(cat(zero, repeat(one, 0, 2)), repeat(one, 0, 2, 0)), 0), cat(ref(0), two)),
        cat(capture(repeat(alt(cat(zero,one),zero),1,3,0),0), cat(look(cat(capture(repeat(any_symbol,0,2),1),ref(0))),cat(ref(1),cat(ref(0),(10,))))),
        cat(capture(repeat(alt(zero,one),0,2),0),cat(repeat(cat(look(two,0),capture(alt(cat(zero,one),any_symbol),1)),0,2,0),cat(look(ref(0)),cat(ref(0),(10,))))),
        cat(look(cat(capture(repeat(alt(cat(zero,one),one),0,2,0),0),capture(repeat(any_symbol,0,2),1))),cat(ref(0),cat(ref(1),(10,)))),
        cat(capture(repeat(any_symbol,0,2),0),cat(look(cat(capture(any_symbol,1),two),0),cat(ref(0),two))),
    ]


PUBLIC = [encode(pattern, text, mode) for pattern, text, mode, expected in WITNESSES[:3]]


def cases():
    rng = random.Random(SEED)
    rows, seen = [], set(PUBLIC)
    def add(kind, pattern, text, mode, requirement):
        line = encode(pattern, text, mode)
        if line in seen: return False
        bounds(line)
        seen.add(line)
        rows.append({"id": f"{kind}-{sum(row['kind'] == kind for row in rows):03d}", "kind":kind, "requirement": FAMILY + "/" + requirement, "stdin":line, "stdout":oracle(line)})
        return True
    legacy = [
        (0,), literal(0), (2,), cat(literal(0), literal(1)), alt(literal(0), cat(literal(0), literal(1))),
        cat(repeat(alt(literal(0), literal(1)), 0, 3), literal(1)),
        cat((9,), cat(repeat((2,), 1, 3), (10,))),
        cat(repeat(alt((0,), literal(0)), 0, 3), literal(1)),
        cat(repeat(cat(literal(0), literal(1)), 1, 3), repeat(literal(1), 0, 2)),
        cat(alt(cat(literal(0), literal(1)), literal(0)), (10,)),
    ]
    for pattern in legacy:
        for text in ([], [0], [0,1], [1,0,1]):
            add("regression", pattern, text, rng.randrange(2), "legacy-ordered-core")
    targeted = patterns()
    words=[list(word) for length in range(7) for word in itertools.product(range(3),repeat=length)]
    rng.shuffle(words)
    for pattern in targeted:
        choices={True:[],False:[]}
        for text in words:
            mode=rng.randrange(2)
            line=encode(pattern,text,mode)
            matched=oracle(line)!="0"
            if len(choices[matched]) < (3 if matched else 1) and line not in seen:
                choices[matched].append((text,mode))
            if len(choices[True])==3 and len(choices[False])==1:break
        selected=choices[True]+choices[False]
        if len(selected)<4:
            for text in words:
                if len(selected)==4:break
                if (text,0) not in selected and encode(pattern,text,0) not in seen:selected.append((text,0))
        for text,mode in selected:
            add("feature",pattern,text,mode,"capture-priority-assertion-interactions")
    for pattern, text, mode, expected in WITNESSES[3:]:
        add("feature", pattern, text, mode, "hand-computed-atomic-assertion")
    dense=capture((0,),0)
    for depth in range(5): dense=repeat(dense,3,3)
    add("feature",dense,[],1,"full-width-nullable-capture-history")
    add("feature",look(look(dense)),[],1,"nested-assertion-dense-history-commit")
    # Longer interacting words force backtracking to revise both consumed width and
    # capture provenance; exhaustive small-alphabet words are selected by fixed seed.
    while sum(row['kind'] == 'feature' for row in rows) < 100:
        pattern = rng.choice(targeted)
        text = [rng.randrange(3) for _ in range(rng.randrange(17))]
        add("feature", pattern, text, rng.randrange(2), "ordered-backtracking-long-word")
    assert len(rows) == 140
    return rows


LEGACY_NOTES = '''Public legacy regex engine. One input line encodes independent match input.
Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
bytecode and uses ordered backtracking. Search tries starts left to right;
mode1 accepts only a full-string match. Existing match spans are observable.
The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
unknown operators fail. No external regular-expression package is used.
'''

CONTRACT = '''# Prioritized captures, backreferences and atomic lookahead

Maintain the supplied native regex compiler/backtracking engine. Its public source
defines the legacy core. Add captures, backreferences, positive/negative lookahead
and lazy bounded repetition while preserving existing core matching and search.
Only the designated solution source is editable. Correct rewrites are allowed.

Input is an integer AST, so no textual regex parsing or library dialect is implied.
Each line is `mode text_length text_symbols... node_count node_records...`.
Every node record is five integers `kind a b c d`; root is the final node.
All child references are strictly earlier indices. Unused fields are zero.

| kind | fields | meaning |
|---|---|---|
|0|all zero|empty match|
|1|a=symbol|match that symbol|
|2|all zero|match one arbitrary symbol|
|3|a=left,b=right|concatenation|
|4|a=left,b=right|ordered alternation, left before right|
|5|a=child,b=min,c=max,d=greedy|bounded repetition; greedy=1, lazy=0|
|6|a=child,b=group|capture child's match as group0..2|
|7|a=group|match the already captured symbol sequence|
|8|a=child,b=positive|lookahead; positive=1, negative=0|
|9|all zero|assert absolute beginning of text|
|10|all zero|assert absolute end of text|

Mode0 searches starts 0..text_length in ascending order and returns the first
successful ordered result. Mode1 considers start0 only and requires final cursor
text_length; an earlier partial alternative must be backtracked if needed.

Ordered semantics: concat enumerates each left result in priority order, then each
right result for that state. Alternation exhausts the left before the right.
Repetition recursively considers another child iteration before stopping when
greedy, and stopping before another iteration when lazy. Stop is legal only after
min iterations; at max it must stop. Each child result is itself considered in
priority order before the next iteration branch. Empty iterations count normally;
the finite max bound applies even if the cursor does not advance. Consequently
priority is not a global longest/shortest-match sort.

All three capture pairs initially are (-1,-1). Entering a capture sets its pair
to (current_cursor,-1); successful exit sets its end to the resulting cursor.
Captures retain the latest successful iteration's value, including an empty
iteration. A backreference with unset or currently open capture fails; otherwise
it matches exactly that text slice (possibly empty). All failed paths restore
their incoming capture state. Each group has at most one capture declaration in
the AST, though repetition may execute that declaration several times.

Positive lookahead runs its child at the current cursor, selects its first ordered
success, and commits that success's captures without consuming input. The assertion
is atomic: later failure cannot revisit another successful child alternative.
Negative lookahead succeeds exactly when no child result exists, consumes nothing,
and preserves incoming captures. Any failed assertion restores incoming captures.
Nested assertions obey the same rules. Full-string mode's end requirement applies
only to the outer root, never to an assertion's child.

Additionally retain each group's complete capture history, in successful-close
order, including repeated and empty captures. Every successful capture close
appends one (start,end) pair to that group's history. On backtracking restore the
whole incoming history, not just the last pair. Positive lookahead commits its
first success's history; negative lookahead preserves incoming history. Captures
on abandoned paths and abandoned search starts never appear in the result.

Output `0` when no match exists. Otherwise begin with these nine integers:
`1 match_start match_end g0_start g0_end g1_start g1_end g2_start g2_end`,
then, for group0, group1 and group2 in order, append `count start end ...` for
that group's complete history. An unused group has count0. All spans are zero-based
half-open text indices. Lookahead captures can extend beyond the consumed match.
Exact histories and last pairs are required; a count or checksum is insufficient.

Domain: mode0..1; symbols0..3; text_length0..16; nodes1..32; min/max0..3;
child-before-parent references; every declared group0..2 is unique. All input is
valid. The following structural envelope holds for EVERY node, not merely root.
Define S=bytecode size, P=upper bound on ordered result paths, W=work envelope,
and D=nested assertion depth. At leaves S=0 for EMPTY else1, P=W=1,D=0.
CONCAT: S=Sa+Sb,P=Pa*Pb,W=Wa+Pa*Wb,D=max(Da,Db).
ALT: S=Sa+Sb+2,P=Pa+Pb,W=Wa+Wb,D=max(Da,Db).
REPEAT: S=max*Sa+max-min,P=sum(Pa**k,k=min..max),
W=(Wa+1)*sum(Pa**k,k=0..max),D=Da.
CAPTURE: S=Sa+2,P=Pa,W=Wa+2*Pa,D=Da.
LOOK: S=1,P=1,W=Wa+2,D=Da+1.
The envelope requires S<=512,P<=256,W<=8192,D<=2.
It bounds finite backtracking; there are no unbounded loops or resource puzzles.
Reset all match/compiler state between input lines. Preserve exact witnesses.
'''


def mutation_records(source):
    mutations = [
        ("lazy-treated-as-greedy", "node_greedy[node_index] == 0", "node_greedy[node_index] == 9"),
        ("positive-assertion-does-not-commit-history", "frame_history[frame - 1] = frame_history[frame]", "frame_history[frame - 1] = frame_history[frame - 1]"),
        ("negative-assertion-inverts-success", "elif terminal == 2 and positive == 0:", "elif terminal == 1 and positive == 0:"),
        ("backreference-accepts-unset-as-empty", "if capture_start < 0 or capture_end < capture_start:", "if capture_start < -9 or capture_end < capture_start:"),
        ("capture-not-restored-on-backtrack", "frame_caps[frame * 6 + capture_index] = saved_caps[slot * 6 + capture_index]", "frame_caps[frame * 6 + capture_index] = frame_caps[frame * 6 + capture_index]"),
        ("full-match-accepts-prefix", "mode == 1 and (cursor != text_length)", "mode == 9 and (cursor != text_length)"),
        ("history-not-restored-on-backtrack", "frame_history[frame] = saved_history[slot]", "frame_history[frame] = frame_history[frame]"),
    ]
    records=[]
    for identity, old, new in mutations:
        assert source.count(old) == 1, (identity,source.count(old))
        records.append({"id":identity,"old":old,"new":new})
    return records


def authored_files():
    emitter = load_native()
    gold, starter = native_program(), native_program(False)
    rows = cases()
    examples=[{"id":f"public-{index}","kind":"feature","requirement":FAMILY+"/public-example","stdin":line,"stdout":oracle(line)} for index,line in enumerate(PUBLIC)]
    files={ROOT/FAMILY/"task.json":json.dumps({"id":FAMILY,"title":"Prioritized captures and atomic lookahead","cases":rows,"examples":examples},indent=2)+"\n"}
    files[ROOT/FAMILY/"contract.md"]=CONTRACT+"\nPublic examples (input => output):\n"+"\n".join(f"- `{row['stdin']}` => `{row['stdout']}`" for row in examples)+"\n"
    for language, extension in (("python","py"),("javascript","mjs"),("rust","rs"),("c","h")):
        gold_source=emitter.NativeEmitter(gold,language).emit()
        starter_source=emitter.NativeEmitter(starter,language).emit()
        if language == "python":
            unused="    def quotient(left, right):\n        return int(left / right)\n"
            gold_source=gold_source.replace(unused,"");starter_source=starter_source.replace(unused,"")
        manifest={"task":FAMILY,"language":language,"naming":"descriptive","source":"solution."+extension,"build":{"python":"","javascript":"","rust":"rustc --edition=2021 runner.rs -o program","c":"gcc -std=c11 -O0 runner.c -o program"}[language],"run":{"python":"python3 runner.py","javascript":"node runner.mjs","rust":"./program","c":"./program"}[language]}
        runners={"python":"import sys\nfrom solution import solve\nfor line in sys.stdin: print(solve(line.strip()))\n", "javascript":"import readline from 'node:readline';\nimport {solve} from './solution.mjs';\nfor await (const line of readline.createInterface({input: process.stdin})) console.log(solve(line));\n", "rust":'include!("solution.rs");\nfn main() { use std::io::{self, BufRead}; for line in io::stdin().lock().lines() { println!("{}", solve(&line.unwrap())); } }\n', "c":'#define _POSIX_C_SOURCE 200809L\n#include <stdio.h>\n#include "solution.h"\nint main(void) { char *line = NULL; size_t capacity = 0; while (getline(&line, &capacity, stdin) >= 0) { line[strcspn(line, "\\n")] = 0; printf("%s\\n", solve(line)); } free(line); return 0; }\n'}
        for naming in ("descriptive","short"):
            directory=ROOT/FAMILY/"variants"/language/naming
            files[directory/"variant.json"]=json.dumps({**manifest,"naming":naming},indent=2)+"\n"
            runner_name="runner."+("c" if language == "c" else extension)
            files[directory/"starter"/runner_name]=runners[language]
            marker="# " if language == "python" else "// "
            notes="\n".join(marker+line for line in LEGACY_NOTES.splitlines())+"\n"
            files[directory/"starter"/manifest["source"]]=notes+(emitter.shorten(starter_source,gold+starter) if naming == "short" else starter_source)
            files[directory/"reference"/manifest["source"]]=notes+(emitter.shorten(gold_source,gold+starter) if naming == "short" else gold_source)
        if language == "python": files[ROOT/FAMILY/"mutations.json"]=json.dumps(mutation_records(gold_source),indent=2)+"\n"
    files[ROOT/FAMILY/"provenance.json"]=json.dumps({"seed":SEED,"oracle":"recursive AST ordered immutable match denotation and immutable event tuples; native source compiles relative bytecode, uses explicit frame/backtrack/capture snapshots and a persistent linked capture-history log", "hidden_cases":len(rows),"public_examples":len(examples),"hand_witnesses":[{"input":encode(p,t,m),"expected":e} for p,t,m,e in WITNESSES],"hidden_output_bytes":sum(len(row['stdout'])+1 for row in rows),"capacity_proof":"32 nodes * (512 instructions + terminal) =16416 code slots. Assertion depth<=2 uses3 frames. <=256 result paths bounds each frame's pending alternatives by256; 768 saved states *6 captures =4608 slots. W conservatively bounds total explored capture closes for one start: CAP adds2*Pa to cover entry and up toPa child-result closes; CONCAT accounts repeated RHS exploration; REPEAT sums all bounded prefixes. Thus <=17*8192=139264 closes (including abandoned paths) fit140000 persistent-log entries. One selected history has <=8192 events, fitting8192 reverse indices. Four log arrays use4.48MB, plus <1MB VM/input arrays in C, below its stack allocation. Input <=2+16+1+5*32=179 integers, all <=32: <700 bytes. Per-line output <=12 base/count integers plus2*8192 span integers: <66000 bytes. Actual entire hidden/public streams are recorded below131072-byte external capture bound. No mutable match state survives a line.","max_structural_envelopes":{key:max(bounds(row['stdin'])[key] for row in rows) for key in ('nodes','instructions','paths','work','look_depth')},"max_native_source_bytes":max(len(content.encode()) for path,content in files.items() if path.name.startswith('solution.'))},indent=2)+"\n"
    return files


def write_files():
    files=authored_files()
    if "--check" in sys.argv:
        drift=[str(path.relative_to(ROOT)) for path,content in files.items() if not path.is_file() or path.read_text()!=content]
        assert not drift, drift
        print(f"Verified {len(files)} prioritized-regex fixture files.")
    else:
        for path,content in files.items():
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content)
        print(f"Wrote {len(files)} prioritized-regex fixture files.")


def focused():
    from langbench.catalog.models import Variant
    from langbench.execution.sandbox import DockerSandbox
    from tempfile import TemporaryDirectory
    emitter = load_native()
    branch_history=capture(capture(capture(alt(alt((0,),(0,)),alt((0,),(0,))),0),1),2)
    assert bounds(encode(branch_history,[0],1))["work"] >= 12, "four child alternatives close three nested groups twelve times"
    assert all(oracle(encode(pattern, text, mode)) == expected for pattern, text, mode, expected in WITNESSES)
    variant = Variant(task=FAMILY, language="python", naming="descriptive", source="solution.py", build="", run="python3 runner.py")
    with TemporaryDirectory(prefix="regex-proof-") as temporary:
        work = Path(temporary)
        (work / "solution.py").write_text(emitter.NativeEmitter(native_program(), "python").emit())
        (work / "runner.py").write_text("import sys\nfrom solution import solve\nfor line in sys.stdin: print(solve(line.strip()))\n")
        result = DockerSandbox("langbench-runtime:pilot").run(work, variant.run, stdin="\n".join(encode(p,t,m) for p,t,m,e in WITNESSES)+"\n", timeout=10)
        assert result.exit_code == 0, result
        actual = result.stdout.splitlines()
        expected = [e for p,t,m,e in WITNESSES]
        assert actual == expected, {"actual":actual,"expected":expected}
    print("Five hand-computed capture/backtracking/lookahead witnesses passed in Docker.")


def verify():
    from langbench.catalog.store import Catalog
    from langbench.execution.grading import grade, grade_cases
    from langbench.execution.sandbox import DockerSandbox
    catalog=Catalog(ROOT)
    sandbox=DockerSandbox("langbench-runtime:pilot")
    records=[]
    starters=[]
    for variant in catalog.variants():
        if variant.task != FAMILY: continue
        reference=grade(catalog,variant,catalog.reference(variant),sandbox)
        public=grade_cases(catalog,variant,catalog.reference(variant),sandbox,catalog.task(FAMILY).examples)
        source=(catalog.directory(variant)/"starter"/variant.source).read_text()
        starter=grade(catalog,variant,source,sandbox)
        assert reference.success,(variant.id,reference.model_dump())
        assert public.success,(variant.id,public.model_dump())
        assert starter.build.exit_code==0 and starter.execution.exit_code==0 and starter.protocol_error is None,(variant.id,starter.model_dump())
        assert all(case.passed for case in starter.cases if case.kind=='regression'),(variant.id,'legacy regression')
        assert any(not case.passed for case in starter.cases if case.kind=='feature'),(variant.id,'starter solves extension')
        starters.append(tuple(case.actual for case in starter.cases))
        records.append({"variant":variant.id,"hidden":len(reference.cases),"public":len(public.cases),"regressions":sum(case.kind=='regression' for case in starter.cases),"reference_seconds":reference.execution.seconds,"starter_feature_failures":sum(not case.passed for case in starter.cases if case.kind=='feature')})
        print('Verified',variant.id,flush=True)
    assert len(set(starters))==1,'native/naming baseline mismatch'
    variant=catalog.variant(FAMILY+'/python/descriptive')
    gold=catalog.reference(variant)
    mutations=[]
    for mutation in json.loads((ROOT/FAMILY/'mutations.json').read_text()):
        assert gold.count(mutation['old'])==1
        mutated=gold.replace(mutation['old'],mutation['new'])
        result=grade(catalog,variant,mutated,sandbox)
        assert result.build.exit_code==0 and result.execution.exit_code==0 and result.protocol_error is None,(mutation['id'],result.model_dump())
        assert not result.success,mutation['id']
        failures=[case.id for case in result.cases if not case.passed]
        mutations.append({'id':mutation['id'],'killed_by':failures})
        print('Killed',mutation['id'],len(failures),flush=True)
    evidence={'image':sandbox.image,'variants':records,'mutations':mutations,'hand_witnesses':len(WITNESSES),'hidden_gold_checks':8*140,'public_gold_checks':8*3,'legacy_regression_checks':8*40,'baseline_equivalent':True}
    (ROOT/FAMILY/'verification.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence,indent=2))


def differential():
    """Additional QA population, generated before implementing-model observations."""
    from langbench.catalog.store import Catalog
    from langbench.execution.sandbox import DockerSandbox
    from tempfile import TemporaryDirectory
    rng=random.Random(SEED+1)
    samples=[]
    while len(samples)<640:
        available=[0,1,2]
        def generate(depth, assertions):
            choices=[0,1,1,2,7,9,10] if depth==4 else [0,1,2,3,3,4,4,5,5,7,9,10]
            if depth<4 and available:choices += [6,6]
            if depth<4 and assertions<2:choices += [8,8]
            kind=rng.choice(choices)
            if kind==1:return literal(rng.randrange(4))
            if kind==7:return ref(rng.randrange(3))
            if kind in (3,4):return (kind,generate(depth+1,assertions),generate(depth+1,assertions))
            if kind==5:
                low=rng.randrange(4);high=rng.randrange(low,4)
                return repeat(generate(depth+1,assertions),low,high,rng.randrange(2))
            if kind==6:
                group=available.pop(rng.randrange(len(available)))
                return capture(generate(depth+1,assertions),group)
            if kind==8:return look(generate(depth+1,assertions+1),rng.randrange(2))
            return (kind,)
        pattern=generate(0,0)
        words=[[],[rng.randrange(4) for _ in range(rng.randrange(17))],[0,1,0,1],[0]*rng.randrange(17),[1]*rng.randrange(17)]
        try:
            for word in words:bounds(encode(pattern,word,rng.randrange(2)))
        except AssertionError:continue
        for word in words:
            line=encode(pattern,word,rng.randrange(2))
            samples.append({'stdin':line,'stdout':oracle(line)})
    catalog=Catalog(ROOT);sandbox=DockerSandbox('langbench-runtime:pilot')
    checks=[]
    for language in ('python','javascript','rust','c'):
        variant=catalog.variant(FAMILY+'/'+language+'/descriptive')
        with TemporaryDirectory(prefix='regex-differential-') as temporary:
            work=Path(temporary)/'work';catalog.materialize(variant,work)
            source=catalog.reference(variant)
            (work/variant.source).write_text(source)
            build=sandbox.run(work,variant.build or 'true',timeout=40)
            assert build.exit_code==0,build
            batches=[]
            for offset in range(0,len(samples),128):
                batch=samples[offset:offset+128]
                expected=[row['stdout'] for row in batch]
                assert sum(len(line)+1 for line in expected)<131072
                result=sandbox.run(work,variant.run,stdin='\n'.join(row['stdin'] for row in batch)+'\n',timeout=10)
                assert result.exit_code==0,(language,result)
                actual=result.stdout.splitlines()
                batches.append({'offset':offset,'count':len(batch),'execution':result.model_dump(mode='json'),'case_passed':[a==e for a,e in zip(actual,expected)]})
                assert actual==expected,{'language':language,'offset':offset,'mismatches':[(index,a,e) for index,(a,e) in enumerate(zip(actual,expected)) if a!=e][:3]}
            checks.append({'language':language,'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'build':build.model_dump(mode='json'),'batches':batches,'oracle_comparisons':len(samples)})
            print('Differential',language,len(samples),flush=True)
    evidence={'seed':SEED+1,'image':sandbox.image,'population':'independent random AST QA, not primary evaluation cases','checks':checks,'cases':samples}
    (ROOT/FAMILY/'differential-verification.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print('All 2560 random-AST differential comparisons passed in Docker.')


if __name__ == "__main__":
    if "--focused" in sys.argv: focused()
    elif "--verify" in sys.argv: verify()
    elif "--differential" in sys.argv: differential()
    else: write_files()
