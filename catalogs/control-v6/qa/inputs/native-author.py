"""Evaluator-only native control runtime author; all specimen execution is Docker-only.

V5 canonical compiler analysis/templates and static VM validation are reused and
explicitly extended. The new runtime is an imperative flat task machine with copied
continuation snapshots, independent of the separate high-level control oracle.
"""

import argparse
import ast
import hashlib
import json
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASELINE = ROOT / "baseline"
CONTROL = ROOT / "control"
V5 = ROOT.parent / "compiler-v5"
V5_PINS = {
    "native.py": "811bc76a1c77cebaf0ce91a65b0330bea06348f99397dc8af1e4d9640f3ab5ee",
    "compiler_author.py": "b7a7ac7fcb51d147b65c6cc518d9942a449f1ae0b6ec7e77ed5e1d388cd1e912",
    "vm_author.py": "716fe85e0a961649c326b0ba86a65542c4af4ef5e3881308616123c594a988a6",
}
BASELINE_PINS = {
    "python": "4f7638f4b763aecbb6190ad4d4e10e5e5c1fead69790e36288e1d6117597edfe",
    "javascript": "1517ed06530d293246ac5357d9de7c9dfee4d87c05fb9d9f5212f26e017e1e71",
    "rust": "1daa4c76000d0d7dffcc8a1f469d8e442ae1fd078adcb778fc8cf768c7cde63c",
    "c": "4557aad06a03290644f95e0ec494b38c73d64c0adee11913e9eaed195e11fd8f",
}
NATIVE_REVISION = {
    "id": "r2-internal-cr",
    "recorded_at_utc": "2026-11-01T01:42:37Z",
    "reason": "Independent post-HOLD audit reproduced native C mode4 truncating legal internal ASCII CR and exiting139; preserve raw new-mode input and strip terminal line endings only.",
    "authorization": "Explicit root request after independent red evidence and before implementing-model calls",
    "prior_author_sha256": "9ba4c36a2c05980db307f91ea42e5c6e0217b01a2aa58a039de0075453f2be3b",
    "prior_output_manifest_sha256": "7f62f8f669839f8b2d9f69aa50fbc9f4d9721ee5d95591c74a7777e9962488e1",
    "prior_c_runner_sha256": "afbb0cc08c16214820bd4013b56625aac9d45bbb8238ca38e98cbe0decc91c9d",
    "gold_and_starter_source_modules_changed": False,
    "old_modes_0_and_1_preprocessing_preserved": True,
    "semantic_contract_changed": False,
    "retained_prior_hold": "qa/revisions/r2-internal-cr/held-r1/",
}
for name, expected in V5_PINS.items():
    assert hashlib.sha256((V5 / name).read_bytes()).hexdigest() == expected, name
SUPPORT = runpy.run_path(str(V5 / "native.py"))
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}


def constant(path, name):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(name)


class ReadableEmitter(SUPPORT["NativeEmitter"]):
    """Retain ordinary else-if formatting rather than recursively indenting chains."""

    def block(self, statements, indent=1):
        output = []
        prefix = "    " * indent
        for node in statements:
            if not isinstance(node, ast.If):
                output.extend(super().block([node], indent))
                continue
            current = node
            output.append(prefix + "if " + self.value(current.test) + " {")
            output.extend(self.block(current.body, indent + 1))
            output.append(prefix + "}")
            while len(current.orelse) == 1 and isinstance(current.orelse[0], ast.If):
                current = current.orelse[0]
                output.append(prefix + "else if " + self.value(current.test) + " {")
                output.extend(self.block(current.body, indent + 1))
                output.append(prefix + "}")
            if current.orelse:
                output.append(prefix + "else {")
                output.extend(self.block(current.orelse, indent + 1))
                output.append(prefix + "}")
        return output


def compiler_program():
    body = constant(V5 / "compiler_author.py", "PROGRAM")
    raw = constant(V5 / "compiler_author.py", "RAW_BINDING")
    body = "\n".join(
        ("\n".join(" " * (len(line) - len(line.lstrip())) + part for part in raw.strip().splitlines())
         if line.strip() == "__RAW_BINDING__" else line)
        for line in body.splitlines()
    )
    body = re.sub(r"\bfunction\b", "function_index", body)
    body = body.replace("binding_assigned[binding] == 1 and binding_captured[binding] == 1", "binding_assigned[binding] == 1")
    body = body.replace("emit_number(1)\nemit_number(node_count)", "emit_number(2)\nemit_number(node_count)")
    body = body.replace("if kind == 0 or kind == 1 or kind == 2:", "if kind == 26:\n                code_op[code_count] = 34\n                code_arg[code_count] = node_name[node]\n                code_count += 1\n                finished = 1\n            elif kind == 0 or kind == 1 or kind == 2:")
    body = body.replace("if kind == 6:\n                binding = 3 * node", "if kind == 6:\n                code_op[code_count] = 35\n                code_arg[code_count] = 0\n                code_count += 1\n                binding = 3 * node")
    body = body.replace("elif kind == 5 or kind == 9", "elif kind == 25:\n                frame_phase[frame] = 2\n                child = node_right[node]\n            elif kind == 5 or kind == 9")
    body = body.replace("elif kind == 23:\n                    operation = 29", "elif kind == 23:\n                    operation = 29\n                elif kind == 24:\n                    operation = 32")
    body = body.replace("if kind == 6 or kind == 16:\n                finished = 1\n            elif kind == 8:", "if kind == 6 or kind == 16:\n                finished = 1\n            elif kind == 25:\n                frame_phase[frame] = 3\n                child = node_extra[node]\n            elif kind == 8:")
    body = body.replace("else:\n            if kind == 15:\n", "else:\n            if kind == 25:\n                code_op[code_count] = 33\n                code_arg[code_count] = 0\n                code_count += 1\n            if kind == 15:\n")
    return body


def validation_program():
    body = constant(V5 / "vm_author.py", "PROGRAM").split("value_kinds = [0] * 4096", 1)[0]
    body = body.replace("input_count = len(tokens)\n", "")
    body = body.replace("tokens[0] != 1", "tokens[0] != 2")
    body = body.replace("opcode > 31", "opcode > 35")
    body = body.replace("elif operand != 0:", "elif opcode == 34:\n                if operand < 0 or operand > 7:\n                    ir_error = 8\n            elif operand != 0:")
    return body


def expand_tasks(source):
    result = []
    names = ("task_kind", "task_a", "task_b", "task_c", "task_d", "task_e", "task_f", "task_g")
    for line in source.splitlines():
        stripped = line.strip()
        if not stripped.startswith("push_task("):
            result.append(line)
            continue
        arguments = stripped.removeprefix("push_task(").removesuffix(")").split(",")
        arguments = [argument.strip() for argument in arguments]
        arguments += ["0"] * (8 - len(arguments))
        prefix = line[:len(line) - len(line.lstrip())]
        result.extend([prefix + "if task_count >= 1024:", prefix + "    ir_error = 11", prefix + "else:"])
        result.extend(prefix + "    " + name + "[task_count] = " + argument for name, argument in zip(names, arguments))
        result.append(prefix + "    task_count += 1")
    return "\n".join(result) + "\n"


RUNTIME_PREFIX = '''
execution_mode = tokens[0]
input_count = tokens[1]
total_input_count = len(tokens) - 2
for index in range(total_input_count):
    tokens[index] = tokens[index + 2]
input_values = [0] * 8
input_value_count = tokens[input_count]
for index in range(input_value_count):
    input_values[index] = tokens[input_count + 1 + index]
node_kind = [0] * 48
node_name = [0] * 48
node_left = [0] * 48
node_right = [0] * 48
node_extra = [0] * 48
'''

RUNTIME = '''
value_kinds = [0] * 131072
value_first = [0] * 131072
value_second = [0] * 131072
value_env = [0] * 131072
value_sizes = [0] * 131072
value_kinds[0] = 2
value_sizes[0] = 1
value_count = 1
bindings_name = [0] * 131072
bindings_value = [0] * 131072
bindings_parent = [0] * 131072
bindings_count = 0
closure_captures = [0] * 8192
closure_capture_count = 0
local_values = [0] * 65536
local_count = 0
operand_values = [0] * 8192
operand_count = 0
task_kind = [0] * 1024
task_a = [0] * 1024
task_b = [0] * 1024
task_c = [0] * 1024
task_d = [0] * 1024
task_e = [0] * 1024
task_f = [0] * 1024
task_g = [0] * 1024
task_count = 0
snapshot_kind = [0] * 131072
snapshot_a = [0] * 131072
snapshot_b = [0] * 131072
snapshot_c = [0] * 131072
snapshot_d = [0] * 131072
snapshot_e = [0] * 131072
snapshot_f = [0] * 131072
snapshot_g = [0] * 131072
snapshot_task_count = 0
snapshot_operands = [0] * 2097152
snapshot_operand_count = 0
snapshot_locals = [0] * 8388608
snapshot_local_count = 0
snapshot_winds = [0] * 131072
snapshot_wind_count = 0
k_task_start = [0] * 1024
k_task_count = [0] * 1024
k_operand_start = [0] * 1024
k_operand_count = [0] * 1024
k_local_start = [0] * 1024
k_local_count = [0] * 1024
k_wind_start = [0] * 1024
k_wind_count = [0] * 1024
k_count = 0
wind_before = [0] * 1024
wind_body = [0] * 1024
wind_after = [0] * 1024
wind_count = 0
active_winds = [0] * 1024
active_count = 0
heap_values = [0] * 32
heap_count = 0
trace_values = [0] * 300
trace_count = 0
language_error = 0
dispatches = 0
if ir_error == 0:
    if execution_mode == 0:
        push_task(0, node_count - 1, -1)
    else:
        local_count = function_local_counts[0]
        for index in range(local_count):
            local_values[index] = -1
        push_task(1, 0, 0, 0, 0, 0)
while task_count > 0 and ir_error == 0 and language_error == 0:
    task_count -= 1
    task = task_kind[task_count]
    a = task_a[task_count]
    b = task_b[task_count]
    c = task_c[task_count]
    d = task_d[task_count]
    e = task_e[task_count]
    f = task_f[task_count]
    g = task_g[task_count]
    new_kind = -1
    new_first = 0
    new_second = 0
    new_environment = 0
    new_size = 1
    push_result = 0
    result = 0
    primitive = -1
    left_value = 0
    right_value = 0
    capture_procedure = -1
    make_wind = 0
    before_value = 0
    body_value = 0
    after_value = 0
    if task == 0:
        node = a
        environment = b
        kind = node_kind[node]
        name = node_name[node]
        if fuel == 0:
            language_error = 1
        else:
            fuel -= 1
            if kind == 0 or kind == 1:
                new_kind = kind
                new_first = name
                push_result = 1
            elif kind == 2:
                push_result = 1
            elif kind == 3:
                binding = environment
                while binding >= 0 and bindings_name[binding] != name:
                    binding = bindings_parent[binding]
                if binding < 0:
                    language_error = 2
                else:
                    result = bindings_value[binding]
                    push_result = 1
            elif kind == 4:
                new_kind = 3
                new_first = node
                new_environment = environment
                push_result = 1
            elif kind == 26:
                if name >= input_value_count:
                    language_error = 6
                else:
                    new_kind = 0
                    new_first = input_values[name]
                    push_result = 1
            elif kind == 8:
                local_environment = environment
                for index in range(2):
                    if language_error == 0:
                        if fuel == 0:
                            language_error = 1
                        elif bindings_count >= 131072:
                            ir_error = 11
                        else:
                            fuel -= 1
                            bindings_name[bindings_count] = name % 8
                            if index == 1:
                                bindings_name[bindings_count] = quotient(name, 8)
                            bindings_value[bindings_count] = 0
                            bindings_parent[bindings_count] = local_environment
                            local_environment = bindings_count
                            bindings_count += 1
                if language_error == 0 and ir_error == 0:
                    push_task(2, node, environment, 0, 0, 0, local_environment)
                    push_task(0, node_left[node], local_environment)
            else:
                push_task(2, node, environment)
                push_task(0, node_left[node], environment)
    elif task == 2:
        node = a
        environment = b
        phase = c
        kind = node_kind[node]
        name = node_name[node]
        if operand_count < 1:
            ir_error = 9
        else:
            operand_count -= 1
            result = operand_values[operand_count]
            if kind == 6:
                if fuel == 0:
                    language_error = 1
                elif bindings_count >= 131072:
                    ir_error = 11
                else:
                    fuel -= 1
                    bindings_name[bindings_count] = name
                    bindings_value[bindings_count] = result
                    bindings_parent[bindings_count] = environment
                    binding = bindings_count
                    bindings_count += 1
                    push_task(0, node_right[node], binding)
            elif kind == 7:
                binding = environment
                while binding >= 0 and bindings_name[binding] != name:
                    binding = bindings_parent[binding]
                if binding < 0:
                    language_error = 2
                else:
                    bindings_value[binding] = result
                    result = 0
                    push_result = 1
            elif kind == 8:
                if phase == 0:
                    bindings_value[f - 1] = result
                    push_task(2, node, environment, 1, 0, 0, f)
                    push_task(0, node_right[node], f)
                else:
                    bindings_value[f] = result
                    push_task(0, node_extra[node], f)
            elif kind == 15:
                if value_kinds[result] != 1:
                    language_error = 3
                elif value_first[result] == 1:
                    push_task(0, node_right[node], environment)
                else:
                    push_task(0, node_extra[node], environment)
            elif kind == 16:
                push_task(0, node_right[node], environment)
            elif kind == 24:
                capture_procedure = result
            elif kind == 25:
                if phase == 0:
                    push_task(2, node, environment, 1, result)
                    push_task(0, node_right[node], environment)
                elif phase == 1:
                    push_task(2, node, environment, 2, d, result)
                    push_task(0, node_extra[node], environment)
                else:
                    make_wind = 1
                    before_value = d
                    body_value = e
                    after_value = result
            elif kind == 5 or kind == 9 or kind == 14 or kind >= 18 and kind <= 22:
                if phase == 0:
                    push_task(2, node, environment, 1, result)
                    push_task(0, node_right[node], environment)
                else:
                    left_value = d
                    right_value = result
                    if kind == 5:
                        push_task(3, left_value, right_value)
                    else:
                        primitive = kind
            else:
                primitive = kind
                left_value = result
    elif task == 1:
        dispatches += 1
        if dispatches > 4000000:
            ir_error = 12
        elif b < 0 or b >= function_code_counts[a]:
            ir_error = 6
        else:
            opcode = code_opcodes[function_code_starts[a] + b]
            operand = code_operands[function_code_starts[a] + b]
            needed = 0
            if opcode == 6 or opcode == 7 or opcode == 8 or opcode == 9 or opcode == 10 or opcode == 15 or opcode == 16 or opcode == 17 or opcode == 18 or opcode == 20 or opcode == 22 or opcode == 23 or opcode == 29 or opcode == 30 or opcode == 32:
                needed = 1
            elif opcode == 13 or opcode == 14 or opcode == 19 or opcode >= 24 and opcode <= 28:
                needed = 2
            elif opcode == 33:
                needed = 3
            elif opcode == 12:
                needed = function_capture_counts[operand]
            if operand_count - e < needed:
                ir_error = 9
            else:
                if opcode != 30:
                    next_pc = b + 1
                    if opcode == 21:
                        next_pc = operand
                    if opcode == 20:
                        result = operand_values[operand_count - 1]
                        if value_kinds[result] == 1 and value_first[result] == 0:
                            next_pc = operand
                    push_task(1, a, next_pc, c, d, e)
                if needed >= 1:
                    left_value = operand_values[operand_count - needed]
                if needed == 2:
                    right_value = operand_values[operand_count - 1]
                if opcode == 0 or opcode == 35:
                    if fuel == 0:
                        language_error = 1
                    else:
                        fuel -= 1
                elif opcode == 1 or opcode == 2:
                    new_kind = opcode - 1
                    new_first = operand
                    push_result = 1
                elif opcode == 3:
                    push_result = 1
                elif opcode == 4:
                    result = local_values[d + operand]
                    if result < 0:
                        ir_error = 10
                    else:
                        push_result = 1
                elif opcode == 5:
                    result = closure_captures[c + operand]
                    push_result = 1
                elif opcode == 6:
                    operand_count -= 1
                    if value_kinds[left_value] != 6 or value_first[left_value] < 0:
                        ir_error = 10
                    else:
                        result = value_first[left_value]
                        push_result = 1
                elif opcode == 7:
                    operand_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        new_kind = 6
                        new_first = left_value
                        push_result = 1
                elif opcode == 8:
                    operand_count -= 1
                    binder = local_binders[function_local_starts[a] + operand]
                    if binder_boxed[binder] == 1 and value_kinds[left_value] != 6 or binder_boxed[binder] == 0 and value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        local_values[d + operand] = left_value
                elif opcode == 9 or opcode == 10:
                    operand_count -= 1
                    if opcode == 9:
                        cell = local_values[d + operand]
                    else:
                        cell = closure_captures[c + operand]
                    if cell < 0 or value_kinds[cell] != 6 or value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        value_first[cell] = left_value
                elif opcode == 11:
                    language_error = 2
                elif opcode == 12:
                    if closure_capture_count + needed > 8192:
                        ir_error = 11
                    else:
                        new_kind = 3
                        new_first = operand
                        new_environment = closure_capture_count
                        operand_count -= needed
                        for index in range(needed):
                            capture = operand_values[operand_count + index]
                            binder = capture_binders[function_capture_starts[operand] + index]
                            if binder_boxed[binder] == 1 and value_kinds[capture] != 6 or binder_boxed[binder] == 0 and value_kinds[capture] == 6:
                                ir_error = 10
                            closure_captures[closure_capture_count + index] = capture
                        closure_capture_count += needed
                        push_result = 1
                elif opcode == 13:
                    operand_count -= 2
                    if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                        ir_error = 10
                    else:
                        push_task(3, left_value, right_value)
                elif opcode == 20:
                    operand_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 1:
                        language_error = 3
                elif opcode == 21:
                    result = 0
                elif opcode == 22:
                    operand_count -= 1
                elif opcode == 30:
                    if operand_count != e + 1:
                        ir_error = 9
                    elif value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        local_count = d
                elif opcode == 31:
                    if fuel == 0:
                        language_error = 1
                    elif value_count >= 131072:
                        ir_error = 11
                    else:
                        fuel -= 1
                        value_kinds[value_count] = 6
                        value_first[value_count] = -1
                        value_second[value_count] = 0
                        value_env[value_count] = 0
                        value_sizes[value_count] = 1
                        local_values[d + operand] = value_count
                        value_count += 1
                elif opcode == 32:
                    operand_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        capture_procedure = left_value
                elif opcode == 33:
                    operand_count -= 3
                    before_value = operand_values[operand_count]
                    body_value = operand_values[operand_count + 1]
                    after_value = operand_values[operand_count + 2]
                    if value_kinds[before_value] == 6 or value_kinds[body_value] == 6 or value_kinds[after_value] == 6:
                        ir_error = 10
                    else:
                        make_wind = 1
                elif opcode == 34:
                    if operand >= input_value_count:
                        language_error = 6
                    else:
                        new_kind = 0
                        new_first = input_values[operand]
                        push_result = 1
                else:
                    operand_count -= needed
                    if value_kinds[left_value] == 6 or needed == 2 and value_kinds[right_value] == 6:
                        ir_error = 10
                    else:
                        primitive = 10
                        if opcode == 14:
                            primitive = 9
                        elif opcode == 16:
                            primitive = 11
                        elif opcode == 17:
                            primitive = 12
                        elif opcode == 18:
                            primitive = 13
                        elif opcode == 19:
                            primitive = 14
                        elif opcode == 23:
                            primitive = 17
                        elif opcode >= 24 and opcode <= 28:
                            primitive = opcode - 6
                        elif opcode == 29:
                            primitive = 23
    elif task == 3:
        if fuel == 0:
            language_error = 1
        else:
            fuel -= 1
            if value_kinds[a] == 7:
                task_count = 0
                operand_count = 0
                local_count = 0
                push_task(7, value_first[a], b)
            elif value_kinds[a] != 3:
                language_error = 3
            elif fuel == 0:
                language_error = 1
            else:
                fuel -= 1
                if execution_mode == 0:
                    node = value_first[a]
                    if bindings_count >= 131072:
                        ir_error = 11
                    else:
                        bindings_name[bindings_count] = node_name[node]
                        bindings_value[bindings_count] = b
                        bindings_parent[bindings_count] = value_env[a]
                        binding = bindings_count
                        bindings_count += 1
                        push_task(0, node_left[node], binding)
                else:
                    function = value_first[a]
                    count = function_local_counts[function]
                    if local_count + count > 65536:
                        ir_error = 11
                    else:
                        base = local_count
                        for index in range(count):
                            local_values[base + index] = -1
                        parameter_slot = function_parameters[function]
                        binder = local_binders[function_local_starts[function] + parameter_slot]
                        parameter = b
                        if binder_boxed[binder] == 1:
                            if value_count >= 131072:
                                ir_error = 11
                            else:
                                value_kinds[value_count] = 6
                                value_first[value_count] = b
                                value_second[value_count] = 0
                                value_env[value_count] = 0
                                value_sizes[value_count] = 1
                                parameter = value_count
                                value_count += 1
                        local_values[base + parameter_slot] = parameter
                        local_count += count
                        push_task(1, function, 0, value_env[a], base, operand_count)
    elif task == 4:
        if operand_count < 1:
            ir_error = 9
        elif active_count >= 1024:
            ir_error = 11
        else:
            operand_count -= 1
            active_winds[active_count] = a
            active_count += 1
            push_task(5, a)
            push_task(3, wind_body[a], 0)
    elif task == 5:
        if operand_count < 1:
            ir_error = 9
        elif active_count < 1:
            ir_error = 10
        elif active_winds[active_count - 1] != a:
            ir_error = 10
        else:
            operand_count -= 1
            result = operand_values[operand_count]
            active_count -= 1
            push_task(6, result)
            push_task(3, wind_after[a], 0)
    elif task == 6:
        if operand_count < 1:
            ir_error = 9
        else:
            operand_count -= 1
            result = a
            push_result = 1
    elif task == 7:
        common = 0
        while common < active_count and common < k_wind_count[a] and active_winds[common] == snapshot_winds[k_wind_start[a] + common]:
            common += 1
        if active_count > common:
            active_count -= 1
            wind = active_winds[active_count]
            push_task(7, a, b)
            push_task(3, wind_after[wind], 0)
        elif common < k_wind_count[a]:
            wind = snapshot_winds[k_wind_start[a] + common]
            push_task(8, wind, a, b)
            push_task(3, wind_before[wind], 0)
        elif fuel == 0:
            language_error = 1
        else:
            fuel -= 1
            task_count = k_task_count[a]
            for index in range(task_count):
                source = k_task_start[a] + index
                task_kind[index] = snapshot_kind[source]
                task_a[index] = snapshot_a[source]
                task_b[index] = snapshot_b[source]
                task_c[index] = snapshot_c[source]
                task_d[index] = snapshot_d[source]
                task_e[index] = snapshot_e[source]
                task_f[index] = snapshot_f[source]
                task_g[index] = snapshot_g[source]
            operand_count = k_operand_count[a]
            for index in range(operand_count):
                operand_values[index] = snapshot_operands[k_operand_start[a] + index]
            local_count = k_local_count[a]
            for index in range(local_count):
                local_values[index] = snapshot_locals[k_local_start[a] + index]
            result = b
            push_result = 1
    elif task == 8:
        if operand_count < 1:
            ir_error = 9
        elif active_count >= 1024:
            ir_error = 11
        else:
            operand_count -= 1
            active_winds[active_count] = a
            active_count += 1
            push_task(7, b, c)
    if primitive >= 0 and ir_error == 0 and language_error == 0:
        if primitive == 9:
            new_size = 1 + value_sizes[left_value] + value_sizes[right_value]
            if new_size > 63:
                language_error = 5
            else:
                new_kind = 5
                new_first = left_value
                new_second = right_value
                push_result = 1
        elif primitive == 10 or primitive == 11:
            if value_kinds[left_value] != 5:
                language_error = 3
            else:
                result = value_first[left_value]
                if primitive == 11:
                    result = value_second[left_value]
                push_result = 1
        elif primitive == 12:
            if heap_count >= 32:
                language_error = 4
            else:
                heap_values[heap_count] = left_value
                new_kind = 4
                new_first = heap_count
                heap_count += 1
                push_result = 1
        elif primitive == 13:
            if value_kinds[left_value] != 4:
                language_error = 3
            else:
                result = heap_values[value_first[left_value]]
                push_result = 1
        elif primitive == 14:
            if value_kinds[left_value] != 4:
                language_error = 3
            else:
                heap_values[value_first[left_value]] = right_value
                result = 0
                push_result = 1
        elif primitive == 17:
            if fuel == 0:
                language_error = 1
            elif trace_count >= 300:
                ir_error = 11
            else:
                fuel -= 1
                trace_values[trace_count] = left_value
                trace_count += 1
                result = left_value
                push_result = 1
        elif primitive == 23:
            if value_kinds[left_value] != 1:
                language_error = 3
            else:
                new_kind = 1
                new_first = 1 - value_first[left_value]
                push_result = 1
        elif value_kinds[left_value] != 0 or value_kinds[right_value] != 0:
            language_error = 3
        else:
            left = value_first[left_value]
            right = value_first[right_value]
            new_kind = 0
            if primitive == 18:
                new_first = max(-1000, min(1000, left + right))
            elif primitive == 19:
                new_first = max(-1000, min(1000, left - right))
            elif primitive == 20:
                new_first = max(-1000, min(1000, left * right))
            else:
                new_kind = 1
                if primitive == 21 and left < right or primitive == 22 and left == right:
                    new_first = 1
            push_result = 1
    if capture_procedure >= 0 and ir_error == 0 and language_error == 0:
        if fuel == 0:
            language_error = 1
        elif k_count >= 1024 or snapshot_task_count + task_count > 131072 or snapshot_operand_count + operand_count > 2097152 or snapshot_local_count + local_count > 8388608 or snapshot_wind_count + active_count > 131072 or value_count >= 131072:
            ir_error = 11
        else:
            fuel -= 1
            k_task_start[k_count] = snapshot_task_count
            k_task_count[k_count] = task_count
            for index in range(task_count):
                target = snapshot_task_count + index
                snapshot_kind[target] = task_kind[index]
                snapshot_a[target] = task_a[index]
                snapshot_b[target] = task_b[index]
                snapshot_c[target] = task_c[index]
                snapshot_d[target] = task_d[index]
                snapshot_e[target] = task_e[index]
                snapshot_f[target] = task_f[index]
                snapshot_g[target] = task_g[index]
            snapshot_task_count += task_count
            k_operand_start[k_count] = snapshot_operand_count
            k_operand_count[k_count] = operand_count
            for index in range(operand_count):
                snapshot_operands[snapshot_operand_count + index] = operand_values[index]
            snapshot_operand_count += operand_count
            k_local_start[k_count] = snapshot_local_count
            k_local_count[k_count] = local_count
            for index in range(local_count):
                snapshot_locals[snapshot_local_count + index] = local_values[index]
            snapshot_local_count += local_count
            k_wind_start[k_count] = snapshot_wind_count
            k_wind_count[k_count] = active_count
            for index in range(active_count):
                snapshot_winds[snapshot_wind_count + index] = active_winds[index]
            snapshot_wind_count += active_count
            new_kind = 7
            new_first = k_count
            k_count += 1
            push_task(3, capture_procedure, value_count)
    if make_wind == 1 and ir_error == 0 and language_error == 0:
        if fuel == 0:
            language_error = 1
        elif wind_count >= 1024:
            ir_error = 11
        else:
            fuel -= 1
            wind_before[wind_count] = before_value
            wind_body[wind_count] = body_value
            wind_after[wind_count] = after_value
            wind = wind_count
            wind_count += 1
            push_task(4, wind)
            push_task(3, before_value, 0)
    if new_kind >= 0 and ir_error == 0 and language_error == 0:
        if value_count >= 131072:
            ir_error = 11
        else:
            value_kinds[value_count] = new_kind
            value_first[value_count] = new_first
            value_second[value_count] = new_second
            value_env[value_count] = new_environment
            value_sizes[value_count] = new_size
            result = value_count
            value_count += 1
    if push_result == 1 and ir_error == 0 and language_error == 0:
        if operand_count >= 8192:
            ir_error = 11
        else:
            operand_values[operand_count] = result
            operand_count += 1
'''


def runtime_program():
    validation = validation_program()
    ast_init = '''
node_count = tokens[0]
fuel = tokens[1]
ir_error = 0
for index in range(node_count):
    node_kind[index] = tokens[2 + 5 * index]
    node_name[index] = tokens[3 + 5 * index]
    node_left[index] = tokens[4 + 5 * index]
    node_right[index] = tokens[5 + 5 * index]
    node_extra[index] = tokens[6 + 5 * index]
'''
    program = RUNTIME_PREFIX + "\nif execution_mode == 1:\n" + "\n".join("    " + line for line in validation.splitlines())
    program += "\nelse:\n" + "\n".join("    " + line for line in ast_init.splitlines()) + "\n"
    return re.sub(r"\bfunction\b", "function_index", expand_tasks(program + RUNTIME + RENDER))


RENDER = '''
if ir_error == 0 and language_error == 0 and operand_count != 1:
    ir_error = 9
if ir_error != 0:
    emit("IR_ERROR")
    if ir_error == 3:
        emit("HEADER")
    elif ir_error == 4:
        emit("LENGTH")
    elif ir_error == 5:
        emit("BINDER")
    elif ir_error == 6:
        emit("FUNCTION")
    elif ir_error == 7:
        emit("OPCODE")
    elif ir_error == 8:
        emit("OPERAND")
    elif ir_error == 9:
        emit("STACK")
    elif ir_error == 10:
        emit("STORAGE")
    elif ir_error == 11:
        emit("RESOURCE")
    else:
        emit("GUARD")
    return
if language_error == 0:
    emit("OK")
else:
    emit("ERROR")
    if language_error == 1:
        emit("FUEL")
    elif language_error == 2:
        emit("UNBOUND")
    elif language_error == 3:
        emit("TYPE")
    elif language_error == 4:
        emit("HEAP")
    elif language_error == 5:
        emit("VALUE")
    else:
        emit("INPUT")
print_stack = [0] * 64
print_count = 0
if language_error == 0:
    print_stack[0] = operand_values[0]
    print_count = 1
section = 0
trace_index = 0
heap_index = 0
while section < 3:
    while print_count > 0:
        print_count -= 1
        value = print_stack[print_count]
        kind = value_kinds[value]
        if kind == 0:
            emit("I")
            emit_number(value_first[value])
        elif kind == 1:
            emit("B")
            emit_number(value_first[value])
        elif kind == 2:
            emit("U")
        elif kind == 3:
            emit("C")
            source = value_first[value]
            if execution_mode == 1:
                source = function_sources[source]
            emit_number(source)
        elif kind == 4:
            emit("R")
            emit_number(value_first[value])
        elif kind == 7:
            emit("K")
            emit_number(value_first[value])
        else:
            emit("P")
            print_stack[print_count] = value_second[value]
            print_count += 1
            print_stack[print_count] = value_first[value]
            print_count += 1
    if section == 0:
        emit("F")
        emit_number(fuel)
        emit("T")
        emit_number(trace_count)
        section = 1
    elif section == 1:
        if trace_index < trace_count:
            print_stack[0] = trace_values[trace_index]
            print_count = 1
            trace_index += 1
        else:
            emit("H")
            emit_number(heap_count)
            section = 2
    elif heap_index < heap_count:
        emit_number(heap_index)
        print_stack[0] = heap_values[heap_index]
        print_count = 1
        heap_index += 1
    else:
        section = 3
emit("K")
emit_number(k_count)
emit("W")
emit_number(wind_count)
emit("A")
emit_number(active_count)
for index in range(active_count):
    emit_number(active_winds[index])
'''


def emit_native(program, language, name, prefix):
    source = ReadableEmitter(program, language).emit()
    source = source.replace("def solve(line):", "def " + name + "(line):")
    source = source.replace("export function solve(line)", "export function " + name + "(line)")
    source = source.replace("pub fn solve(line:", "pub fn " + name + "(line:")
    source = source.replace("static char *solve(const char *line)", "static char *" + name + "(const char *line)")
    if language == "javascript":
        source = re.sub(r"Array\((\d+)\)\.fill\(0\)", r"new Float64Array(\1)", source)
    if language == "c":
        for identifier in ("output", "emit_text", "emit_number", "number_min", "number_max"):
            source = re.sub(r"\b" + identifier + r"\b", prefix + identifier, source)
        source = source.replace("[131072];\nstatic void", "[262144];\nstatic void", 1)
        source = re.sub(r"^(    )long long (\w+)\[(\d+)\] = \{0\};$", r"\1static long long \2[\3];\n\1memset(\2, 0, sizeof(\2));", source, flags=re.M)
    if language == "rust":
        source = source.replace("let tokens: Vec<i64>", "let mut tokens: Vec<i64>")
        source = "#[allow(unused_parens, unused_mut, unused_assignments, unused_variables)]\n" + source
    return source


def stubs(language):
    return {
        "python": '\ndef solve_control(line):\n    return "UNSUPPORTED"\n\ndef compile_control(line):\n    return "UNSUPPORTED"\n\ndef run_control_ir(ir, inputs):\n    return "UNSUPPORTED"\n',
        "javascript": '\nexport function solve_control(line) { return "UNSUPPORTED"; }\nexport function compile_control(line) { return "UNSUPPORTED"; }\nexport function run_control_ir(ir, inputs) { return "UNSUPPORTED"; }\n',
        "rust": '\npub fn solve_control(_line: &str) -> String { "UNSUPPORTED".to_string() }\npub fn compile_control(_line: &str) -> String { "UNSUPPORTED".to_string() }\npub fn run_control_ir(_ir: &str, _inputs: &str) -> String { "UNSUPPORTED".to_string() }\n',
        "c": '\nstatic char *solve_control(const char *line) { (void)line; return "UNSUPPORTED"; }\nstatic char *compile_control(const char *line) { (void)line; return "UNSUPPORTED"; }\nstatic char *control_run_ir(const char *ir, const char *inputs) { (void)ir; (void)inputs; return "UNSUPPORTED"; }\n',
    }[language]


def authored_files(include_gold=True):
    files = {}
    for language, extension in LANGUAGES.items():
        source_name = "solution." + extension
        frozen = (BASELINE / language / source_name).read_bytes()
        assert hashlib.sha256(frozen).hexdigest() == BASELINE_PINS[language], language
        files[CONTROL / language / "starter" / source_name] = frozen + stubs(language).encode()
        for document in ("CONTROL_API.md", "TOOLCHAIN.md"):
            files[CONTROL / language / "starter" / document] = (ROOT / document).read_bytes()
        files[CONTROL / language / ("runner." + ("c" if language == "c" else extension))] = RUNNERS[language].encode()
        files[CONTROL / language / "manifest.json"] = (BASELINE / language / "manifest.json").read_bytes()
        if include_gold:
            compiler = emit_native(compiler_program(), language, "compile_control", "control_compile_")
            engine = emit_native(runtime_program(), language, "control_engine", "control_")
            files[CONTROL / language / "reference" / source_name] = frozen + b"\n" + compiler.encode() + b"\n" + engine.encode() + WRAPPERS[language].encode()
    if include_gold:
        metadata = {
            "authored_at_utc": "2026-11-01T01:27:06Z",
            "native_feature_implementation_assigned_after_exact_baseline_freeze": True,
            "native_revision": NATIVE_REVISION,
            "baseline_prefix_sha256": BASELINE_PINS,
            "reused_v5_authoring_input_sha256": V5_PINS,
            "independence": "New native flat mutable task machine with copied snapshots; separate persistent-control oracle source was never read. All four native languages share this one explicit-flow generator and are not independent implementations.",
            "reuse_disclosure": "Canonical lexical ancestor analysis and version1 compiler templates are mechanically extended from compiler-v5/compiler_author.py. Static metadata/opcode validation is extended from compiler-v5/vm_author.py. NativeEmitter is reused, with readable else-if emission. The new control runtime is authored independently of the V6 oracle.",
            "starter": "Exact frozen full three-entry-point baseline bytes plus only three documented UNSUPPORTED new endpoint stubs; no control runtime, compiler implementation, future helpers, hidden cases, annotations or guidance added to starter source.",
            "representation": "Separate AST-entry/post tasks and decoded-IR instruction dispatch; common value/apply/wind/transfer administration. Snapshot copies task fields, operands, raw locals and W IDs. Shared value/cell/heap/binding stores, fuel, emissions, inputs and K/W counters remain live. Captured targets are immutable K handles; historical graphs are never recursively copied.",
            "native_numeric_pool_bytes": sum(ReadableEmitter(runtime_program(), "c").arrays.values()) * 8,
            "resource_caps": {"decoded_dispatches": 4000000, "values_and_private_cells": 131072,
                "active_operands": 8192, "active_tasks": 1024, "active_raw_locals": 65536,
                "cumulative_closure_captures": 8192, "snapshot_task_records": 131072,
                "snapshot_raw_locals": 8388608, "snapshot_operands": 2097152,
                "snapshot_wind_ids": 131072, "k_handles": 1024, "w_descriptors": 1024,
                "active_winds": 1024, "implementation_ast_binding_locations": 131072},
            "storage": "C numeric pools are static and cleared for every fresh run, avoiding stack allocation. Rust uses Vec<i64>; Python uses integer-handle arrays; new JavaScript numeric pools use zero-initialized Float64Array with all values exactly representable. Frozen baseline bytes retain their existing storage.",
            "c_output_buffer_bytes": 262144,
            "execution": "Generated programs and mutants execute only through DockerSandbox('langbench-runtime:control-v6'); never host execution.",
            "model_calls": 0, "nexus_writes": 0,
            "outputs": {str(path.relative_to(CONTROL)): {"sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}
                        for path, content in sorted(files.items())},
        }
        files[CONTROL / "provenance.json"] = (json.dumps(metadata, indent=2) + "\n").encode()
    return files


def owned_hashes():
    files = [path for path in CONTROL.rglob("*") if path.is_file() and path != CONTROL / "output-hashes.json" and "__pycache__" not in path.parts]
    files.append(Path(__file__).resolve())
    return {str(path.relative_to(ROOT)): {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size}
            for path in sorted(files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--starters-only", action="store_true")
    args = parser.parse_args()
    files = authored_files(not args.starters_only)
    for path, content in files.items():
        if args.check:
            assert path.read_bytes() == content, path
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    inventory = CONTROL / "output-hashes.json"
    if args.check and not args.starters_only:
        assert json.loads(inventory.read_text()) == owned_hashes(), "Owned native/evidence hashes drifted"
    elif not args.check:
        inventory.write_text(json.dumps(owned_hashes(), indent=2) + "\n")
    print("PASS exact regeneration" if args.check else "WROTE", len(files), "native artifacts")


WRAPPERS = {
    "python": r'''
def solve_control(line):
    node_count = int(line.split()[0])
    return control_engine("0 " + str(2 + 5 * node_count) + " " + line)

def run_control_ir(ir, inputs):
    if len(ir.encode("utf-8")) > 16384:
        return "IR_ERROR SIZE"
    if any(character not in "0123456789- \t\r\n" for character in ir):
        return "IR_ERROR TOKEN"
    parts = ir.split()
    if len(parts) > 8192:
        return "IR_ERROR SIZE"
    for part in parts:
        digits = part[1:] if part.startswith("-") else part
        if not 1 <= len(digits) <= 10 or any(character not in "0123456789" for character in digits):
            return "IR_ERROR TOKEN"
        if abs(int(part)) > 1000000000:
            return "IR_ERROR TOKEN"
    return control_engine("1 " + str(len(parts)) + " " + ir + " " + inputs)
''',
    "javascript": r'''
export function solve_control(line) {
    const node_count = Number(line.trim().split(/\s+/, 1)[0]);
    return control_engine("0 " + (2 + 5 * node_count) + " " + line);
}
export function run_control_ir(ir, inputs) {
    if (Buffer.byteLength(ir, "utf8") > 16384) return "IR_ERROR SIZE";
    if (/[^0-9\- \t\r\n]/.test(ir)) return "IR_ERROR TOKEN";
    const parts = ir.trim() === "" ? [] : ir.trim().split(/[ \t\r\n]+/);
    if (parts.length > 8192) return "IR_ERROR SIZE";
    for (const part of parts) {
        if (!/^-?[0-9]{1,10}$/.test(part) || Math.abs(Number(part)) > 1000000000) return "IR_ERROR TOKEN";
    }
    return control_engine("1 " + parts.length + " " + ir + " " + inputs);
}
''',
    "rust": r'''
pub fn solve_control(line: &str) -> String {
    let node_count = line.split_whitespace().next().unwrap().parse::<usize>().unwrap();
    control_engine(&format!("0 {} {}", 2 + 5 * node_count, line))
}
pub fn run_control_ir(ir: &str, inputs: &str) -> String {
    if ir.len() > 16384 { return "IR_ERROR SIZE".to_string(); }
    if ir.bytes().any(|byte| !byte.is_ascii_digit() && !b"- \t\r\n".contains(&byte)) { return "IR_ERROR TOKEN".to_string(); }
    let parts: Vec<&str> = ir.split_ascii_whitespace().collect();
    if parts.len() > 8192 { return "IR_ERROR SIZE".to_string(); }
    for part in &parts {
        let digits = part.strip_prefix('-').unwrap_or(part);
        if digits.is_empty() || digits.len() > 10 || !digits.bytes().all(|byte| byte.is_ascii_digit()) { return "IR_ERROR TOKEN".to_string(); }
        match part.parse::<i64>() {
            Ok(number) if (-1000000000..=1000000000).contains(&number) => {},
            _ => return "IR_ERROR TOKEN".to_string(),
        }
    }
    control_engine(&format!("1 {} {} {}", parts.len(), ir, inputs))
}
''',
    "c": r'''
static char *solve_control(const char *line) {
    static char control_input[32768];
    long long node_count = strtoll(line, NULL, 10);
    snprintf(control_input, sizeof(control_input), "0 %lld %s", 2 + 5 * node_count, line);
    return control_engine(control_input);
}
static char *control_run_ir(const char *ir, const char *inputs) {
    static char control_input[32768];
    if (ir == NULL) return "IR_ERROR TOKEN";
    size_t length = 0;
    while (length <= 16384 && ir[length] != 0) length++;
    if (length > 16384) return "IR_ERROR SIZE";
    const unsigned char *scan = (const unsigned char *)ir;
    long long count = 0;
    while (*scan != 0) {
        if (*scan == ' ' || *scan == '\t' || *scan == '\r' || *scan == '\n') { scan++; continue; }
        if (count >= 8192) return "IR_ERROR SIZE";
        if (*scan == '-') scan++;
        long long number = 0;
        long long digits = 0;
        while (*scan >= '0' && *scan <= '9') {
            digits++;
            if (digits > 10) return "IR_ERROR TOKEN";
            number = number * 10 + (*scan - '0');
            scan++;
        }
        if (digits == 0 || number > 1000000000) return "IR_ERROR TOKEN";
        if (*scan != 0 && *scan != ' ' && *scan != '\t' && *scan != '\r' && *scan != '\n') return "IR_ERROR TOKEN";
        count++;
    }
    snprintf(control_input, sizeof(control_input), "1 %lld %s %s", count, ir, inputs);
    return control_engine(control_input);
}
''',
}

RUNNERS = {
    "python": r'''import re
import sys
from solution import solve, compile_program, run_ir, solve_control, compile_control, run_control_ir

def present(ir, packets):
    if ir == "UNSUPPORTED":
        return ir
    outputs = [run_control_ir(ir, packet) for packet in packets]
    for output in outputs:
        if output == "UNSUPPORTED" or output.startswith("IR_ERROR "):
            return output
    normalized = " ".join(str(int(part)) for part in ir.split())
    if len(outputs) == 1:
        return "IR " + normalized + " RUN " + outputs[0]
    return "IR " + normalized + " RUN1 " + outputs[0] + " RUN2 " + outputs[1]

for line in sys.stdin:
    mode, rest = line.strip().split(" ", 1)
    if mode == "0":
        print(solve(rest))
    elif mode == "1":
        compiled = compile_program(rest)
        print(compiled if compiled == "UNSUPPORTED" else run_ir(compiled))
    elif mode == "2":
        print(solve_control(rest))
    else:
        spans = list(re.finditer(r"[^ \t\r\n]+", rest))
        parts = [span.group(0) for span in spans]
        if mode == "4":
            count = int(parts[0])
            ir = "" if count == 0 else rest[spans[1].start():spans[count].end()]
            packets = [" ".join(parts[1 + count:])]
        else:
            end = 2 + 5 * int(parts[0])
            program = " ".join(parts[:end])
            ir = compile_control(program)
            count = int(parts[end])
            packets = [" ".join(parts[end:end + 1 + count])]
            if mode == "5":
                packets.append(" ".join(parts[end + 1 + count:]))
        print(present(ir, packets))
''',
    "javascript": r'''import {readFileSync} from "node:fs";
import {solve, compile_program, run_ir, solve_control, compile_control, run_control_ir} from "./solution.mjs";

function present(ir, packets) {
    if (ir === "UNSUPPORTED") return ir;
    const outputs = packets.map(packet => run_control_ir(ir, packet));
    for (const output of outputs) {
        if (output === "UNSUPPORTED" || output.startsWith("IR_ERROR ")) return output;
    }
    const normalized = ir.trim().split(/\s+/).map(Number).join(" ");
    if (outputs.length === 1) return "IR " + normalized + " RUN " + outputs[0];
    return "IR " + normalized + " RUN1 " + outputs[0] + " RUN2 " + outputs[1];
}
for (const line of readFileSync(0,"utf8").trim().split("\n")) {
    const split=line.indexOf(" "), mode=line.slice(0,split), rest=line.slice(split+1);
    if(mode==="0") console.log(solve(rest));
    else if(mode==="1") { const ir=compile_program(rest); console.log(ir==="UNSUPPORTED"?ir:run_ir(ir)); }
    else if(mode==="2") console.log(solve_control(rest));
    else {
        const spans = [...rest.matchAll(/[^ \t\r\n]+/g)];
        const parts = spans.map(span => span[0]);
        let ir, packets;
        if (mode === "4") {
            const count = Number(parts[0]);
            ir = count === 0 ? "" : rest.slice(spans[1].index, spans[count].index + spans[count][0].length);
            packets = [parts.slice(1 + count).join(" ")];
        } else {
            const end = 2 + 5 * Number(parts[0]);
            ir = compile_control(parts.slice(0, end).join(" "));
            const count = Number(parts[end]);
            packets = [parts.slice(end, end + 1 + count).join(" ")];
            if (mode === "5") packets.push(parts.slice(end + 1 + count).join(" "));
        }
        console.log(present(ir, packets));
    }
}
''',
    "rust": r'''mod solution;
use std::io::{self, BufRead};

fn present(ir: String, packets: Vec<String>) -> String {
    if ir == "UNSUPPORTED" { return ir; }
    let outputs: Vec<String> = packets.iter().map(|packet| solution::run_control_ir(&ir, packet)).collect();
    for output in &outputs {
        if output == "UNSUPPORTED" || output.starts_with("IR_ERROR ") { return output.clone(); }
    }
    let normalized = ir.split_whitespace().map(|part| part.parse::<i64>().unwrap().to_string()).collect::<Vec<_>>().join(" ");
    if outputs.len() == 1 { return format!("IR {} RUN {}", normalized, outputs[0]); }
    format!("IR {} RUN1 {} RUN2 {}", normalized, outputs[0], outputs[1])
}
fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let (mode, rest) = line.trim().split_once(' ').unwrap();
        if mode == "0" { println!("{}", solution::solve(rest)); }
        else if mode == "1" {
            let ir = solution::compile_program(rest);
            println!("{}", if ir == "UNSUPPORTED" { ir } else { solution::run_ir(&ir) });
        } else if mode == "2" { println!("{}", solution::solve_control(rest)); }
        else {
            let bytes = rest.as_bytes();
            let mut spans: Vec<(usize, usize)> = Vec::new();
            let mut position = 0;
            while position < bytes.len() {
                if b" \t\r\n".contains(&bytes[position]) { position += 1; continue; }
                let start = position;
                while position < bytes.len() && !b" \t\r\n".contains(&bytes[position]) { position += 1; }
                spans.push((start, position));
            }
            let parts: Vec<&str> = spans.iter().map(|(start, end)| &rest[*start..*end]).collect();
            let ir;
            let mut packets;
            if mode == "4" {
                let count = parts[0].parse::<usize>().unwrap();
                ir = if count == 0 { String::new() } else { rest[spans[1].0..spans[count].1].to_string() };
                packets = vec![parts[1 + count..].join(" ")];
            } else {
                let end = 2 + 5 * parts[0].parse::<usize>().unwrap();
                ir = solution::compile_control(&parts[..end].join(" "));
                let count = parts[end].parse::<usize>().unwrap();
                packets = vec![parts[end..end + 1 + count].join(" ")];
                if mode == "5" { packets.push(parts[end + 1 + count..].join(" ")); }
            }
            println!("{}", present(ir, packets));
        }
    }
}
''',
    "c": r'''#define _POSIX_C_SOURCE 200809L
#include "solution.h"

static char *join_parts(char **parts, size_t start, size_t end, char *buffer, size_t size) {
    size_t used = 0;
    buffer[0] = 0;
    for (size_t index = start; index < end; index++) {
        used += (size_t)snprintf(buffer + used, size - used, "%s%s", index == start ? "" : " ", parts[index]);
    }
    return buffer;
}
int main(void) {
    char *line = NULL;
    size_t capacity = 0;
    while (getline(&line, &capacity, stdin) >= 0) {
        char *rest = strchr(line, ' ') + 1;
        if (line[0] == '0' || line[0] == '1') rest[strcspn(rest, "\r\n")] = 0;
        else {
            size_t rest_length = strlen(rest);
            if (rest_length > 0 && rest[rest_length - 1] == '\n') rest[--rest_length] = 0;
            if (rest_length > 0 && rest[rest_length - 1] == '\r') rest[--rest_length] = 0;
        }
        if (line[0] == '0') puts(solve(rest));
        else if (line[0] == '1') {
            char *ir = compile_program(rest);
            puts(strcmp(ir, "UNSUPPORTED") == 0 ? ir : vm_run_ir(ir));
        } else if (line[0] == '2') puts(solve_control(rest));
        else {
            if (line[0] == '4' && strtoull(rest, NULL, 10) > 8192) { puts("IR_ERROR SIZE"); continue; }
            static char raw_rest[131072];
            if (strlen(rest) >= sizeof(raw_rest)) { puts("IR_ERROR SIZE"); continue; }
            strcpy(raw_rest, rest);
            char *parts[16384];
            size_t count = 0;
            char *save = NULL;
            for (char *part = strtok_r(rest, " \t\r\n", &save); part != NULL; part = strtok_r(NULL, " \t\r\n", &save)) parts[count++] = part;
            static char ir_buffer[32768], packet1[1024], packet2[1024], output1[262144], output2[262144];
            char *ir;
            if (line[0] == '4') {
                size_t ir_count = (size_t)strtoull(parts[0], NULL, 10);
                size_t ir_start = ir_count == 0 ? 0 : (size_t)(parts[1] - rest);
                size_t ir_end = ir_count == 0 ? 0 : (size_t)(parts[ir_count] - rest) + strlen(parts[ir_count]);
                if (ir_count > 8192 || ir_end - ir_start > 16384) { puts("IR_ERROR SIZE"); continue; }
                memcpy(ir_buffer, raw_rest + ir_start, ir_end - ir_start);
                ir_buffer[ir_end - ir_start] = 0;
                ir = ir_buffer;
                join_parts(parts, 1 + ir_count, count, packet1, sizeof(packet1));
            } else {
                size_t end = 2 + 5 * (size_t)strtoull(parts[0], NULL, 10);
                join_parts(parts, 0, end, ir_buffer, sizeof(ir_buffer));
                ir = compile_control(ir_buffer);
                if (strcmp(ir, "UNSUPPORTED") != 0) { strcpy(ir_buffer, ir); ir = ir_buffer; }
                size_t input_count = (size_t)strtoull(parts[end], NULL, 10);
                join_parts(parts, end, end + 1 + input_count, packet1, sizeof(packet1));
                if (line[0] == '5') join_parts(parts, end + 1 + input_count, count, packet2, sizeof(packet2));
            }
            if (strcmp(ir, "UNSUPPORTED") == 0) { puts(ir); continue; }
            strcpy(output1, control_run_ir(ir, packet1));
            if (strncmp(output1, "IR_ERROR ", 9) == 0 || strcmp(output1, "UNSUPPORTED") == 0) { puts(output1); continue; }
            if (line[0] == '5') {
                strcpy(output2, control_run_ir(ir, packet2));
                if (strncmp(output2, "IR_ERROR ", 9) == 0 || strcmp(output2, "UNSUPPORTED") == 0) { puts(output2); continue; }
            }
            char *ir_parts[8192];
            size_t ir_count = 0;
            for (char *part = strtok_r(ir, " \t\r\n", &save); part != NULL; part = strtok_r(NULL, " \t\r\n", &save)) ir_parts[ir_count++] = part;
            printf("IR");
            for (size_t index = 0; index < ir_count; index++) printf(" %lld", strtoll(ir_parts[index], NULL, 10));
            if (line[0] == '5') printf(" RUN1 %s RUN2 %s\n", output1, output2);
            else printf(" RUN %s\n", output1);
        }
    }
    free(line);
    return 0;
}
''',
}


if __name__ == "__main__":
    main()
