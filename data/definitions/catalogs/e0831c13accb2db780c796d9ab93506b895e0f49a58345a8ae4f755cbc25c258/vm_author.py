"""Author the fixed public IR-only VM. All generated execution uses DockerSandbox."""
import argparse
import json
import re
import runpy
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public-vm"
SUPPORT = runpy.run_path(str(ROOT / "native.py"))

PROGRAM = '''
input_count = len(tokens)
ir_error = 0
node_count = 0
fuel = 0
binder_count = 0
function_count = 0
if input_count < 5:
    ir_error = 4
else:
    node_count = tokens[1]
    fuel = tokens[2]
    binder_count = tokens[3]
    function_count = tokens[4]
    if tokens[0] != 1 or node_count < 1 or node_count > 48 or fuel < 0 or fuel > 300 or binder_count < 0 or binder_count > 3 * node_count or function_count < 1 or function_count > node_count + 1:
        ir_error = 3
if ir_error != 0:
    binder_count = 0
    function_count = 0
binder_ids = [0] * 144
binder_owners = [0] * 144
binder_boxed = [0] * 144
binder_lookup = [0] * 144
for binder_index in range(144):
    binder_lookup[binder_index] = -1
cursor = 5
previous_binder = -1
for binder_index in range(binder_count):
    if ir_error == 0:
        if cursor + 3 > input_count:
            ir_error = 4
        else:
            binder_id = tokens[cursor]
            owner = tokens[cursor + 1]
            boxed = tokens[cursor + 2]
            cursor += 3
            if binder_id <= previous_binder or binder_id >= 3 * node_count or owner < 0 or owner >= function_count or boxed < 0 or boxed > 1:
                ir_error = 5
            else:
                binder_ids[binder_index] = binder_id
                binder_owners[binder_index] = owner
                binder_boxed[binder_index] = boxed
                binder_lookup[binder_id] = binder_index
                previous_binder = binder_id
function_sources = [0] * 49
function_parameters = [0] * 49
function_local_starts = [0] * 49
function_local_counts = [0] * 49
function_capture_starts = [0] * 49
function_capture_counts = [0] * 49
function_code_starts = [0] * 49
function_code_counts = [0] * 49
local_binders = [0] * 8192
capture_binders = [0] * 8192
code_opcodes = [0] * 4096
code_operands = [0] * 4096
local_total = 0
capture_total = 0
code_total = 0
previous_source = -1
for function_index in range(function_count):
    if ir_error == 0:
        if cursor + 3 > input_count:
            ir_error = 4
        else:
            source = tokens[cursor]
            parameter = tokens[cursor + 1]
            local_count = tokens[cursor + 2]
            cursor += 3
            if function_index == 0:
                if source != -1 or parameter != -1:
                    ir_error = 6
            else:
                if source < 0 or source >= node_count or source <= previous_source or parameter != 3 * source:
                    ir_error = 6
                previous_source = source
            if local_count < 0 or local_count > binder_count or local_total + local_count > 8192:
                ir_error = 6
            if ir_error == 0 and cursor + local_count + 1 > input_count:
                ir_error = 4
            if ir_error == 0:
                function_sources[function_index] = source
                function_parameters[function_index] = -1
                function_local_starts[function_index] = local_total
                function_local_counts[function_index] = local_count
                expected_locals = 0
                for binder_index in range(binder_count):
                    if binder_owners[binder_index] == function_index:
                        expected_locals += 1
                if expected_locals != local_count:
                    ir_error = 6
                previous_binder = -1
                for slot in range(local_count):
                    binder_id = tokens[cursor]
                    cursor += 1
                    if binder_id < 0 or binder_id <= previous_binder or binder_id >= 3 * node_count:
                        ir_error = 5
                    elif binder_lookup[binder_id] < 0:
                        ir_error = 5
                    else:
                        binder_index = binder_lookup[binder_id]
                        if binder_owners[binder_index] != function_index:
                            ir_error = 6
                        local_binders[local_total + slot] = binder_index
                        if binder_id == parameter:
                            function_parameters[function_index] = slot
                    previous_binder = binder_id
                local_total += local_count
                if function_index > 0 and function_parameters[function_index] < 0:
                    ir_error = 6
                capture_count = tokens[cursor]
                cursor += 1
                if capture_count < 0 or capture_count > binder_count or capture_total + capture_count > 8192 or function_index == 0 and capture_count != 0:
                    ir_error = 6
                if ir_error == 0 and cursor + capture_count + 1 > input_count:
                    ir_error = 4
                if ir_error == 0:
                    function_capture_starts[function_index] = capture_total
                    function_capture_counts[function_index] = capture_count
                    previous_binder = -1
                    for slot in range(capture_count):
                        binder_id = tokens[cursor]
                        cursor += 1
                        if binder_id < 0 or binder_id <= previous_binder or binder_id >= 3 * node_count:
                            ir_error = 5
                        elif binder_lookup[binder_id] < 0:
                            ir_error = 5
                        else:
                            binder_index = binder_lookup[binder_id]
                            if binder_owners[binder_index] == function_index:
                                ir_error = 6
                            capture_binders[capture_total + slot] = binder_index
                        previous_binder = binder_id
                    capture_total += capture_count
                    code_count = tokens[cursor]
                    cursor += 1
                    if code_count < 1 or code_count > 4096 or code_total + code_count > 4096:
                        ir_error = 6
                    if ir_error == 0 and cursor + 2 * code_count > input_count:
                        ir_error = 4
                    if ir_error == 0:
                        function_code_starts[function_index] = code_total
                        function_code_counts[function_index] = code_count
                        for instruction in range(code_count):
                            code_opcodes[code_total + instruction] = tokens[cursor]
                            code_operands[code_total + instruction] = tokens[cursor + 1]
                            cursor += 2
                        code_total += code_count
                        if code_opcodes[code_total - 1] != 30 or code_operands[code_total - 1] != 0:
                            ir_error = 6
if ir_error == 0 and cursor != input_count:
    ir_error = 4
for function_index in range(function_count):
    if ir_error == 0:
        for instruction in range(function_code_counts[function_index]):
            opcode = code_opcodes[function_code_starts[function_index] + instruction]
            operand = code_operands[function_code_starts[function_index] + instruction]
            if opcode < 0 or opcode > 31:
                ir_error = 7
            elif opcode == 0:
                if operand < 0 or operand >= node_count:
                    ir_error = 8
            elif opcode == 1:
                if operand < -1000 or operand > 1000:
                    ir_error = 8
            elif opcode == 2:
                if operand < 0 or operand > 1:
                    ir_error = 8
            elif opcode == 4 or opcode == 8 or opcode == 9 or opcode == 31:
                if operand < 0 or operand >= function_local_counts[function_index]:
                    ir_error = 8
                elif opcode == 9 or opcode == 31:
                    if binder_boxed[local_binders[function_local_starts[function_index] + operand]] != 1:
                        ir_error = 8
            elif opcode == 5 or opcode == 10:
                if operand < 0 or operand >= function_capture_counts[function_index]:
                    ir_error = 8
                elif opcode == 10:
                    if binder_boxed[capture_binders[function_capture_starts[function_index] + operand]] != 1:
                        ir_error = 8
            elif opcode == 12:
                if operand < 1 or operand >= function_count:
                    ir_error = 8
            elif opcode == 20 or opcode == 21:
                if operand < 0 or operand >= function_code_counts[function_index]:
                    ir_error = 8
            elif operand != 0:
                ir_error = 8
value_kinds = [0] * 4096
value_first = [0] * 4096
value_second = [0] * 4096
value_sizes = [0] * 4096
value_environments = [0] * 4096
value_kinds[0] = 2
value_sizes[0] = 1
value_count = 1
closure_captures = [0] * 8192
closure_capture_count = 0
local_values = [0] * 16384
local_value_count = 0
stack_values = [0] * 4096
stack_count = 0
frame_functions = [0] * 512
frame_pcs = [0] * 512
frame_bases = [0] * 512
frame_locals = [0] * 512
frame_captures = [0] * 512
frame_count = 1
if ir_error == 0:
    local_value_count = function_local_counts[0]
    for slot in range(local_value_count):
        local_values[slot] = -1
heap_values = [0] * 32
heap_count = 0
trace_values = [0] * 300
trace_count = 0
language_error = 0
dispatches = 0
finished = 0
result = 0
while ir_error == 0 and language_error == 0 and finished == 0:
    if dispatches >= 100000:
        ir_error = 12
    else:
        dispatches += 1
        frame_index = frame_count - 1
        function_index = frame_functions[frame_index]
        pc = frame_pcs[frame_index]
        if pc < 0 or pc >= function_code_counts[function_index]:
            ir_error = 6
        else:
            opcode = code_opcodes[function_code_starts[function_index] + pc]
            operand = code_operands[function_code_starts[function_index] + pc]
            frame_pcs[frame_index] = pc + 1
            needed = 0
            if opcode == 6 or opcode == 7 or opcode == 8 or opcode == 9 or opcode == 10 or opcode == 15 or opcode == 16 or opcode == 17 or opcode == 18 or opcode == 20 or opcode == 22 or opcode == 23 or opcode == 29 or opcode == 30:
                needed = 1
            elif opcode == 13 or opcode == 14 or opcode == 19 or opcode >= 24 and opcode <= 28:
                needed = 2
            elif opcode == 12:
                needed = function_capture_counts[operand]
            if stack_count - frame_bases[frame_index] < needed:
                ir_error = 9
            new_kind = -1
            new_first = 0
            new_second = 0
            new_size = 1
            new_environment = 0
            push_result = 0
            if ir_error == 0:
                if needed == 1:
                    left_value = stack_values[stack_count - 1]
                elif needed == 2:
                    left_value = stack_values[stack_count - 2]
                    right_value = stack_values[stack_count - 1]
                if opcode == 0:
                    if fuel == 0:
                        language_error = 1
                    else:
                        fuel -= 1
                elif opcode == 1 or opcode == 2:
                    new_kind = opcode - 1
                    new_first = operand
                    push_result = 1
                elif opcode == 3:
                    result = 0
                    push_result = 1
                elif opcode == 4 or opcode == 5:
                    if opcode == 4:
                        result = local_values[frame_locals[frame_index] + operand]
                    else:
                        result = closure_captures[frame_captures[frame_index] + operand]
                    if result < 0:
                        ir_error = 10
                    else:
                        push_result = 1
                elif opcode == 6:
                    stack_count -= 1
                    if value_kinds[left_value] != 6 or value_first[left_value] < 0:
                        ir_error = 10
                    else:
                        result = value_first[left_value]
                        push_result = 1
                elif opcode == 7:
                    stack_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        new_kind = 6
                        new_first = left_value
                        push_result = 1
                elif opcode == 8:
                    stack_count -= 1
                    binder_index = local_binders[function_local_starts[function_index] + operand]
                    if binder_boxed[binder_index] == 1 and value_kinds[left_value] != 6 or binder_boxed[binder_index] == 0 and value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        local_values[frame_locals[frame_index] + operand] = left_value
                elif opcode == 9 or opcode == 10:
                    stack_count -= 1
                    if opcode == 9:
                        box_value = local_values[frame_locals[frame_index] + operand]
                    else:
                        box_value = closure_captures[frame_captures[frame_index] + operand]
                    if box_value < 0:
                        ir_error = 10
                    elif value_kinds[box_value] != 6 or value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        value_first[box_value] = left_value
                elif opcode == 11:
                    language_error = 2
                elif opcode == 12:
                    capture_count = function_capture_counts[operand]
                    if closure_capture_count + capture_count > 8192:
                        ir_error = 11
                    else:
                        for slot in range(capture_count):
                            capture_value = stack_values[stack_count - capture_count + slot]
                            binder_index = capture_binders[function_capture_starts[operand] + slot]
                            if binder_boxed[binder_index] == 1 and value_kinds[capture_value] != 6 or binder_boxed[binder_index] == 0 and value_kinds[capture_value] == 6:
                                ir_error = 10
                            closure_captures[closure_capture_count + slot] = capture_value
                        stack_count -= capture_count
                        new_kind = 3
                        new_first = operand
                        new_environment = closure_capture_count
                        closure_capture_count += capture_count
                        push_result = 1
                elif opcode == 13:
                    stack_count -= 2
                    if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 3:
                        language_error = 3
                    else:
                        callee_function = value_first[left_value]
                        callee_locals = function_local_counts[callee_function]
                        if frame_count >= 512 or local_value_count + callee_locals > 16384:
                            ir_error = 11
                        else:
                            frame_functions[frame_count] = callee_function
                            frame_pcs[frame_count] = 0
                            frame_bases[frame_count] = stack_count
                            frame_locals[frame_count] = local_value_count
                            frame_captures[frame_count] = value_environments[left_value]
                            for slot in range(callee_locals):
                                local_values[local_value_count + slot] = -1
                            parameter_slot = function_parameters[callee_function]
                            parameter_binder = local_binders[function_local_starts[callee_function] + parameter_slot]
                            if binder_boxed[parameter_binder] == 1:
                                if value_count >= 4096:
                                    ir_error = 11
                                else:
                                    value_kinds[value_count] = 6
                                    value_first[value_count] = right_value
                                    value_sizes[value_count] = 1
                                    local_values[local_value_count + parameter_slot] = value_count
                                    value_count += 1
                            else:
                                local_values[local_value_count + parameter_slot] = right_value
                            local_value_count += callee_locals
                            frame_count += 1
                elif opcode == 14:
                    stack_count -= 2
                    if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                        ir_error = 10
                    else:
                        new_size = 1 + value_sizes[left_value] + value_sizes[right_value]
                        if new_size > 63:
                            language_error = 5
                        else:
                            new_kind = 5
                            new_first = left_value
                            new_second = right_value
                            push_result = 1
                elif opcode == 15 or opcode == 16:
                    stack_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 5:
                        language_error = 3
                    else:
                        result = value_first[left_value]
                        if opcode == 16:
                            result = value_second[left_value]
                        push_result = 1
                elif opcode == 17:
                    stack_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    elif heap_count == 32:
                        language_error = 4
                    else:
                        heap_values[heap_count] = left_value
                        new_kind = 4
                        new_first = heap_count
                        heap_count += 1
                        push_result = 1
                elif opcode == 18:
                    stack_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 4:
                        language_error = 3
                    else:
                        result = heap_values[value_first[left_value]]
                        push_result = 1
                elif opcode == 19:
                    stack_count -= 2
                    if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 4:
                        language_error = 3
                    else:
                        heap_values[value_first[left_value]] = right_value
                        result = 0
                        push_result = 1
                elif opcode == 20:
                    stack_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 1:
                        language_error = 3
                    elif value_first[left_value] == 0:
                        frame_pcs[frame_index] = operand
                elif opcode == 21:
                    frame_pcs[frame_index] = operand
                elif opcode == 22:
                    stack_count -= 1
                elif opcode == 23:
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    elif trace_count >= 300:
                        ir_error = 11
                    else:
                        trace_values[trace_count] = left_value
                        trace_count += 1
                elif opcode >= 24 and opcode <= 28:
                    stack_count -= 2
                    if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 0 or value_kinds[right_value] != 0:
                        language_error = 3
                    else:
                        a = value_first[left_value]
                        b = value_first[right_value]
                        new_kind = 0
                        if opcode == 24:
                            new_first = max(-1000,min(1000,a+b))
                        elif opcode == 25:
                            new_first = max(-1000,min(1000,a-b))
                        elif opcode == 26:
                            new_first = max(-1000,min(1000,a*b))
                        elif opcode == 27:
                            new_kind = 1
                            if a < b:
                                new_first = 1
                        else:
                            new_kind = 1
                            if a == b:
                                new_first = 1
                        push_result = 1
                elif opcode == 29:
                    stack_count -= 1
                    if value_kinds[left_value] == 6:
                        ir_error = 10
                    elif value_kinds[left_value] != 1:
                        language_error = 3
                    else:
                        new_kind = 1
                        new_first = 1-value_first[left_value]
                        push_result = 1
                elif opcode == 30:
                    if stack_count != frame_bases[frame_index] + 1:
                        ir_error = 9
                    elif value_kinds[left_value] == 6:
                        ir_error = 10
                    else:
                        result = left_value
                        stack_count -= 1
                        local_value_count = frame_locals[frame_index]
                        frame_count -= 1
                        if frame_count == 0:
                            finished = 1
                        else:
                            push_result = 1
                elif opcode == 31:
                    if value_count >= 4096:
                        ir_error = 11
                    else:
                        value_kinds[value_count] = 6
                        value_first[value_count] = -1
                        value_sizes[value_count] = 1
                        local_values[frame_locals[frame_index] + operand] = value_count
                        value_count += 1
                if ir_error == 0 and language_error == 0:
                    if new_kind >= 0:
                        if value_count >= 4096:
                            ir_error = 11
                        else:
                            value_kinds[value_count] = new_kind
                            value_first[value_count] = new_first
                            value_second[value_count] = new_second
                            value_sizes[value_count] = new_size
                            value_environments[value_count] = new_environment
                            result = value_count
                            value_count += 1
                    if push_result == 1 and ir_error == 0:
                        if stack_count >= 4096:
                            ir_error = 11
                        else:
                            stack_values[stack_count] = result
                            stack_count += 1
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
emit("IR")
for token_index in range(input_count):
    emit_number(tokens[token_index])
emit("RUN")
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
    else:
        emit("VALUE")
print_stack = [0] * 64
print_count = 0
if language_error == 0:
    print_stack[0] = result
    print_count = 1
section = 0
trace_index = 0
heap_index = 0
while section < 3:
    while print_count > 0:
        print_count -= 1
        print_value = print_stack[print_count]
        print_kind = value_kinds[print_value]
        if print_kind == 0:
            emit("I")
            emit_number(value_first[print_value])
        elif print_kind == 1:
            emit("B")
            emit_number(value_first[print_value])
        elif print_kind == 2:
            emit("U")
        elif print_kind == 3:
            emit("C")
            emit_number(function_sources[value_first[print_value]])
        elif print_kind == 4:
            emit("R")
            emit_number(value_first[print_value])
        else:
            emit("P")
            print_stack[print_count] = value_second[print_value]
            print_count += 1
            print_stack[print_count] = value_first[print_value]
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
    else:
        if heap_index < heap_count:
            emit_number(heap_index)
            print_stack[0] = heap_values[heap_index]
            print_count = 1
            heap_index += 1
        else:
            section = 3
'''

PYTHON_PARSE = '''    if not isinstance(line,str):
        return "IR_ERROR TOKEN"
    try:
        encoded_length = len(line.encode("utf-8"))
    except UnicodeEncodeError:
        return "IR_ERROR TOKEN"
    if encoded_length > 16384:
        return "IR_ERROR SIZE"
    if any(character not in "0123456789- \\t\\r\\n" for character in line):
        return "IR_ERROR TOKEN"
    parts = line.split()
    if len(parts) > 8192:
        return "IR_ERROR SIZE"
    tokens = []
    for part in parts:
        digits = part[1:] if part.startswith("-") else part
        if not digits or len(digits) > 10 or not digits.isdecimal():
            return "IR_ERROR TOKEN"
        number = int(part)
        if number < -1000000000 or number > 1000000000:
            return "IR_ERROR TOKEN"
        tokens.append(number)
'''
JAVASCRIPT_PARSE = '''    if (typeof line !== "string") return "IR_ERROR TOKEN";
    if (Buffer.byteLength(line, "utf8") > 16384) return "IR_ERROR SIZE";
    if (/[^0-9\\- \\t\\r\\n]/.test(line)) return "IR_ERROR TOKEN";
    const parts = line.trim() === "" ? [] : line.trim().split(/[ \\t\\r\\n]+/);
    if (parts.length > 8192) return "IR_ERROR SIZE";
    const tokens = [];
    for (const part of parts) {
        if (!/^-?[0-9]{1,10}$/.test(part)) return "IR_ERROR TOKEN";
        const number = Number(part);
        if (number < -1000000000 || number > 1000000000) return "IR_ERROR TOKEN";
        tokens.push(number);
    }
'''
RUST_PARSE = '''    if line.len() > 16384 { return "IR_ERROR SIZE".to_string(); }
    if line.bytes().any(|byte| !byte.is_ascii_digit() && !b"- \\t\\r\\n".contains(&byte)) { return "IR_ERROR TOKEN".to_string(); }
    let mut tokens: Vec<i64> = Vec::new();
    for part in line.split_ascii_whitespace() {
        if tokens.len() >= 8192 { return "IR_ERROR SIZE".to_string(); }
        let digits = part.strip_prefix('-').unwrap_or(part);
        if digits.is_empty() || digits.len() > 10 || !digits.bytes().all(|byte| byte.is_ascii_digit()) { return "IR_ERROR TOKEN".to_string(); }
        let number = match part.parse::<i64>() { Ok(value) => value, Err(_) => return "IR_ERROR TOKEN".to_string() };
        if !(-1000000000..=1000000000).contains(&number) { return "IR_ERROR TOKEN".to_string(); }
        tokens.push(number);
    }
'''
C_PARSE = '''    long long tokens[8192] = {0};
    long long token_count = 0;
    if (line == NULL) return "IR_ERROR TOKEN";
    size_t vm_length = 0;
    while (vm_length <= 16384 && line[vm_length] != 0) vm_length++;
    if (vm_length > 16384) return "IR_ERROR SIZE";
    const unsigned char *vm_scan = (const unsigned char *)line;
    while (*vm_scan != 0) {
        if (*vm_scan == ' ' || *vm_scan == '\\t' || *vm_scan == '\\r' || *vm_scan == '\\n') { vm_scan++; continue; }
        if (token_count >= 8192) return "IR_ERROR SIZE";
        long long vm_sign = 1;
        if (*vm_scan == '-') { vm_sign = -1; vm_scan++; }
        long long vm_number = 0;
        long long vm_digits = 0;
        while (*vm_scan >= '0' && *vm_scan <= '9') {
            vm_digits++;
            if (vm_digits > 10) return "IR_ERROR TOKEN";
            vm_number = vm_number * 10 + (*vm_scan - '0');
            if (vm_number > 1000000000) return "IR_ERROR TOKEN";
            vm_scan++;
        }
        if (vm_digits == 0 || (*vm_scan != 0 && *vm_scan != ' ' && *vm_scan != '\\t' && *vm_scan != '\\r' && *vm_scan != '\\n')) return "IR_ERROR TOKEN";
        tokens[token_count++] = vm_sign * vm_number;
    }
'''


def native_source(language):
    source = SUPPORT["NativeEmitter"](PROGRAM,language).emit()
    if language == "python":
        source = source.replace("def solve(line):","def run_ir(line):",1)
        source = source.replace(SUPPORT["python_tokens"](False),PYTHON_PARSE,1)
        source = source.replace("    def quotient(left, right):\n        return int(left / right)\n", "", 1)
    elif language == "javascript":
        source = source.replace("export function solve(line)","export function run_ir(line)",1)
        source = source.replace("\n".join(SUPPORT["javascript_tokens"](False)),JAVASCRIPT_PARSE.rstrip(),1)
    elif language == "rust":
        source = source.replace("pub fn solve(line:","#[allow(unused_parens, unused_mut, unused_assignments, unused_variables)]\npub fn run_ir(line:",1)
        source = source.replace("\n".join(SUPPORT["rust_tokens"](False)),RUST_PARSE.rstrip(),1)
    else:
        source = source.replace("\n".join(SUPPORT["c_tokens"](False)),C_PARSE.rstrip(),1)
        source = re.sub(r"\b(?:solve|output|emit_text|emit_number|number_min|number_max)\b",lambda match:"vm_" + ("run_ir" if match.group() == "solve" else match.group()),source)
    return source


NAMES = {"python":"vm.py","javascript":"vm.mjs","rust":"vm.rs","c":"vm.h"}
RUNNERS = {
    "python":("runner.py",'import sys\nfrom vm import run_ir\nfor line in sys.stdin:\n    print(run_ir(line.rstrip("\\n")))\n'),
    "javascript":("runner.mjs",'import {readFileSync} from "node:fs";\nimport {run_ir} from "./vm.mjs";\nconst lines=readFileSync(0,"utf8").split("\\n");\nlines.pop();\nfor(const line of lines)console.log(run_ir(line));\n'),
    "rust":("runner.rs",'mod vm;\nuse std::io::{self,BufRead};\nfn main(){for line in io::stdin().lock().lines(){println!("{}",vm::run_ir(&line.unwrap()));}}\n'),
    "c":("runner.c",'#define _POSIX_C_SOURCE 200809L\n#include "vm.h"\nint main(void){char *line=NULL;size_t capacity=0;while(getline(&line,&capacity,stdin)>=0){line[strcspn(line,"\\n")]=0;printf("%s\\n",vm_run_ir(line));}free(line);return 0;}\n'),
}


def write_artifacts():
    (PUBLIC / "API.md").write_text(API)
    (PUBLIC / "handwritten.json").write_text(json.dumps(handwritten_cases(),indent=2)+"\n")
    for language,filename in NAMES.items():
        directory = PUBLIC / language
        directory.mkdir(parents=True,exist_ok=True)
        (directory / filename).write_text(native_source(language))
        runner_name,runner_source = RUNNERS[language]
        (directory / runner_name).write_text(runner_source)
        manifest = dict(SUPPORT["MANIFESTS"][language])
        manifest.update(task="fixed-compiler-vm",source=filename)
        (directory / "manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")


def verify_cases(cases, languages=("python","javascript","rust","c"), build_overrides=None):
    from langbench.execution.sandbox import DockerSandbox
    sandbox = DockerSandbox("langbench-runtime:pilot")
    result = {"image":sandbox.image,"cases":len(cases),"languages":{}}
    for language in languages:
        manifest = json.loads((PUBLIC / language / "manifest.json").read_text())
        with tempfile.TemporaryDirectory(prefix="langbench-vm-") as temporary:
            workspace = Path(temporary)
            for filename in (NAMES[language],RUNNERS[language][0]):
                (workspace / filename).write_bytes((PUBLIC / language / filename).read_bytes())
            build_command = (build_overrides or {}).get(language,manifest["build"])
            if build_command:
                built = sandbox.run(workspace,build_command,timeout=40)
                if built.status != "exited" or built.exit_code != 0:
                    raise AssertionError((language,"build",built))
            checks = 0
            maximum_seconds = 0
            batch = []
            batch_bytes = 0
            batches = []
            for case in cases:
                case_bytes = len(case["expected"].encode()) + 1
                if batch and (len(batch) == 40 or batch_bytes + case_bytes > 100000):
                    batches.append(batch)
                    batch = []
                    batch_bytes = 0
                batch.append(case)
                batch_bytes += case_bytes
            if batch: batches.append(batch)
            for batch in batches:
                observed = sandbox.run(workspace,manifest["run"],"\n".join(case["input"] for case in batch)+"\n",timeout=10)
                if observed.status != "exited" or observed.exit_code != 0:
                    raise AssertionError((language,"process",observed))
                outputs = observed.stdout.splitlines()
                if len(outputs) != len(batch):
                    raise AssertionError((language,"line-count",len(outputs),len(batch),observed))
                for case,actual in zip(batch,outputs):
                    if actual != case["expected"]:
                        raise AssertionError((language,case["id"],case["expected"],actual))
                    checks += 1
                maximum_seconds = max(maximum_seconds,observed.seconds)
            result["languages"][language] = {"checks":checks,"maximum_batch_seconds":maximum_seconds,"status":"passed"}
    return result



def manual_ir(node_count, fuel, binders, functions):
    """Handwritten ABI fixtures, not a source compiler or semantic oracle."""
    numbers = [1,node_count,fuel,len(binders),len(functions)]
    for record in binders: numbers.extend(record)
    for source,parameter,locals_,captures,code in functions:
        numbers.extend([source,parameter,len(locals_),*locals_,len(captures),*captures,len(code)])
        for opcode,operand in code: numbers.extend([opcode,operand])
    return " ".join(map(str,numbers))


def handwritten_cases():
    cases = []
    def retain(name,line,expected):
        cases.append({"id":name,"input":line,"expected":expected})
    def valid(name,code,observable,node_count=1,fuel=10,binders=(),other_functions=(),locals_=()):
        line = manual_ir(node_count,fuel,binders,[(-1,-1,locals_,(),code),*other_functions])
        retain(name,line,"IR " + line + " RUN " + observable)
    def invalid(name,code,reason,node_count=1,binders=(),other_functions=(),locals_=()):
        retain(name,manual_ir(node_count,10,binders,[(-1,-1,locals_,(),code),*other_functions]),"IR_ERROR " + reason)
    valid("integer-original-fuel",[(0,0),(1,7),(30,0)],"OK I 7 F 9 T 0 H 0")
    valid("tick-zero-fuel",[(0,0),(1,7),(30,0)],"ERROR FUEL F 0 T 0 H 0",fuel=0)
    valid("private-box-roundtrip",[(1,17),(7,0),(6,0),(30,0)],"OK I 17 F 10 T 0 H 0")
    valid("pair-order-and-emission",[(1,1),(23,0),(1,2),(23,0),(14,0),(30,0)],"OK P I 1 I 2 F 10 T 2 I 1 I 2 H 0")
    valid("reference-mutation-and-identity",[(1,5),(17,0),(8,0),(4,0),(1,8),(19,0),(22,0),(4,0),(18,0),(30,0)],"OK I 8 F 10 T 0 H 1 0 I 8",binders=[(0,0,0)],locals_=[0])
    valid("false-branch",[(2,0),(20,4),(1,1),(21,5),(1,2),(30,0)],"OK I 2 F 10 T 0 H 0")
    valid("true-branch",[(2,1),(20,4),(1,1),(21,5),(1,2),(30,0)],"OK I 1 F 10 T 0 H 0")
    valid("call-fresh-boxed-parameter",[(12,1),(1,7),(13,0),(30,0)],"OK I 8 F 10 T 1 I 7 H 0",binders=[(0,1,1)],other_functions=[(0,0,[0],[],[(4,0),(6,0),(23,0),(22,0),(1,8),(9,0),(4,0),(6,0),(30,0)])])
    valid("immutable-capture-copy",[(1,7),(8,0),(4,0),(12,1),(1,99),(8,0),(3,0),(13,0),(30,0)],"OK I 7 F 10 T 0 H 0",node_count=3,binders=[(0,0,0),(6,1,0)],locals_=[0],other_functions=[(2,6,[6],[0],[(5,0),(30,0)])])
    valid("shared-captured-private-box",[(31,0),(1,7),(9,0),(4,0),(12,1),(1,9),(9,0),(3,0),(13,0),(30,0)],"OK I 9 F 10 T 0 H 0",node_count=3,binders=[(0,0,1),(6,1,0)],locals_=[0],other_functions=[(2,6,[6],[0],[(5,0),(6,0),(30,0)])])
    valid("reciprocal-uninitialized-box-captures",[(0,8),(31,0),(31,1),(0,1),(4,1),(12,1),(9,0),(0,3),(4,0),(12,2),(9,1),(4,1),(6,0),(3,0),(13,0),(30,0)],"OK U F 5 T 0 H 0",node_count=9,binders=[(3,1,0),(9,2,0),(25,0,1),(26,0,1)],locals_=[25,26],other_functions=[(1,3,[3],[26],[(0,0),(3,0),(30,0)]),(3,9,[9],[25],[(0,2),(5,0),(6,0),(3,0),(13,0),(30,0)])])
    valid("ordinary-type-error",[(1,0),(29,0),(30,0)],"ERROR TYPE F 10 T 0 H 0")
    valid("unbound-language-error",[(0,0),(11,0),(30,0)],"ERROR UNBOUND F 9 T 0 H 0")
    invalid("unknown-opcode",[(99,0),(30,0)],"OPCODE")
    invalid("nonzero-unused-operand",[(3,1),(30,0)],"OPERAND")
    invalid("negative-local-slot",[(4,-1),(30,0)],"OPERAND")
    invalid("missing-capture-slot",[(5,0),(30,0)],"OPERAND")
    invalid("jump-after-function",[(21,2),(30,0)],"OPERAND")
    invalid("negative-jump",[(21,-1),(30,0)],"OPERAND")
    invalid("invalid-source-id",[(0,1),(3,0),(30,0)],"OPERAND")
    invalid("integer-outside-source-bound",[(1,1001),(30,0)],"OPERAND")
    invalid("invalid-boolean",[(2,2),(30,0)],"OPERAND")
    invalid("root-cannot-be-closure-target",[(12,0),(30,0)],"OPERAND")
    invalid("missing-function-target",[(12,1),(30,0)],"OPERAND")
    invalid("empty-stack-return",[(30,0)],"STACK")
    invalid("empty-stack-pair",[(3,0),(14,0),(30,0)],"STACK")
    invalid("multiple-result-return",[(3,0),(3,0),(30,0)],"STACK")
    invalid("private-box-cannot-escape",[(3,0),(7,0),(30,0)],"STORAGE")
    invalid("private-box-cannot-be-emitted",[(3,0),(7,0),(23,0),(30,0)],"STORAGE")
    invalid("private-box-cannot-be-visible-reference-content",[(3,0),(7,0),(17,0),(30,0)],"STORAGE")
    invalid("unbox-normal-value",[(3,0),(6,0),(30,0)],"STORAGE")
    invalid("uninitialized-local",[(4,0),(30,0)],"STORAGE",binders=[(0,0,0)],locals_=[0])
    invalid("uninitialized-private-cell",[(31,0),(4,0),(6,0),(30,0)],"STORAGE",binders=[(0,0,1)],locals_=[0])
    invalid("boxed-slot-rejects-value",[(3,0),(8,0),(30,0)],"STORAGE",binders=[(0,0,1)],locals_=[0])
    invalid("direct-slot-rejects-private-cell",[(3,0),(7,0),(8,0),(30,0)],"STORAGE",binders=[(0,0,0)],locals_=[0])
    invalid("box-store-requires-boxed-descriptor",[(3,0),(9,0),(30,0)],"OPERAND",binders=[(0,0,0)],locals_=[0])
    invalid("jump-loop-dispatch-guard",[(21,0),(30,0)],"GUARD")
    invalid("operand-stack-storage-bound",[(3,0),(21,0),(30,0)],"RESOURCE")
    invalid("value-storage-bound",[(3,0),(7,0),(22,0),(21,0),(30,0)],"RESOURCE")
    invalid("activation-storage-bound",[(12,1),(3,0),(13,0),(30,0)],"RESOURCE",binders=[(0,1,0)],other_functions=[(0,0,[0],[],[(12,1),(3,0),(13,0),(30,0)])])
    retain("noninteger-token","not-an-integer","IR_ERROR TOKEN")
    retain("overflow-token","100000000000000000000000000","IR_ERROR TOKEN")
    retain("bare-minus","-","IR_ERROR TOKEN")
    retain("embedded-token-sign","1-2","IR_ERROR TOKEN")
    retain("invalid-whitespace","1\v1","IR_ERROR TOKEN")
    retain("oversized-string","1"*16385,"IR_ERROR SIZE")
    retain("empty-string","","IR_ERROR LENGTH")
    retain("header-truncation","1 1 10","IR_ERROR LENGTH")
    retain("wrong-version","2 1 10 0 1","IR_ERROR HEADER")
    retain("huge-binder-count-bounded-before-loop","1 1 10 1000000000 1","IR_ERROR HEADER")
    retain("huge-function-count-bounded-before-loop","1 1 10 0 1000000000","IR_ERROR HEADER")
    retain("truncated-binder-record","1 1 10 1 1 0","IR_ERROR LENGTH")
    retain("negative-binder-id","1 1 10 1 1 -1 0 0","IR_ERROR BINDER")
    retain("binder-owner-outside-functions","1 1 10 1 1 0 1 0","IR_ERROR BINDER")
    retain("invalid-boxed-flag","1 1 10 1 1 0 0 2","IR_ERROR BINDER")
    retain("duplicate-binder-id",manual_ir(1,10,[(0,0,0),(0,0,0)],[(-1,-1,[0],[],[(3,0),(30,0)])]),"IR_ERROR BINDER")
    retain("missing-owned-local",manual_ir(1,10,[(0,0,0)],[(-1,-1,[],[],[(3,0),(30,0)])]),"IR_ERROR FUNCTION")
    retain("negative-local-id",manual_ir(1,10,[(0,0,0)],[(-1,-1,[-2],[],[(3,0),(30,0)])]),"IR_ERROR BINDER")
    retain("root-captures-forbidden",manual_ir(1,10,[],[(-1,-1,[],[0],[(3,0),(30,0)])]),"IR_ERROR FUNCTION")
    retain("root-source-must-minus-one",manual_ir(1,10,[],[(0,-1,[],[],[(3,0),(30,0)])]),"IR_ERROR FUNCTION")
    retain("missing-final-return",manual_ir(1,10,[],[(-1,-1,[],[],[(3,0)])]),"IR_ERROR FUNCTION")
    line = manual_ir(1,10,[],[(-1,-1,[],[],[(3,0),(30,0)])])
    retain("trailing-integer",line+" 0","IR_ERROR LENGTH")
    retain("truncated-instruction",line.rsplit(" ",1)[0],"IR_ERROR LENGTH")
    retain("leading-zero-normalization",line.replace("1 1 10","01 01 010",1),"IR "+line+" RUN OK U F 10 T 0 H 0")
    expanded = "I -1000"
    widest_code = [(1,-1000),(8,0)]
    for _ in range(5):
        expanded = "P " + expanded + " " + expanded
        widest_code += [(4,0),(4,0),(14,0),(8,0)]
    for _ in range(300): widest_code += [(4,0),(23,0),(22,0)]
    for _ in range(32): widest_code += [(4,0),(17,0),(22,0)]
    widest_code += [(4,0),(30,0)]
    widest_result = "OK " + expanded + " F 300 T 300 " + " ".join([expanded]*300)
    widest_result += " H 32 " + " ".join(str(identity)+" "+expanded for identity in range(32))
    valid("maximum-retained-full-output",widest_code,widest_result,fuel=300,binders=[(0,0,0)],locals_=[0])
    invalid("emission-storage-bound",[(3,0),(23,0),(22,0)]*301+[(3,0),(30,0)],"RESOURCE")
    capture_binders_ = [(0,1,0)] + [(3*index,0,0) for index in range(1,9)]
    root_locals = [3*index for index in range(1,9)]
    capture_code = []
    for slot in range(8): capture_code += [(3,0),(8,slot)]
    loop_start = len(capture_code)
    capture_code += [(4,slot) for slot in range(8)] + [(12,1),(22,0),(21,loop_start),(30,0)]
    invalid("closure-capture-storage-bound",capture_code,"RESOURCE",node_count=9,binders=capture_binders_,locals_=root_locals,other_functions=[(0,0,[0],root_locals,[(3,0),(30,0)])])
    invalid("activation-local-storage-bound",[(12,1),(3,0),(13,0),(30,0)],"RESOURCE",node_count=48,binders=[(identity,1,0) for identity in range(144)],other_functions=[(0,0,list(range(144)),[],[(12,1),(3,0),(13,0),(30,0)])])
    return cases


API = """# Fixed public bytecode VM

`run_ir(ir)` accepts the integer IR specified in `COMPILER_ABI.md` and returns one
line. C names the entry point `vm_run_ir`; Python/JavaScript/Rust use `run_ir`.
The VM executes only IR: it never receives or evaluates the source AST. Success,
including a source-language error, returns `IR <entire normalized integer IR> RUN
<entire legacy observable>`. Malformed IR returns only `IR_ERROR <reason>` and
normal process exit zero. No partial IR, trace or heap accompanies an IR error.
The fixed outer runner handles the exact starter sentinel `UNSUPPORTED` before
calling this VM. Existing mode0 execution stays in the original interpreter.

Integers use optional minus followed by 1..10 ASCII decimal digits; their numeric
magnitude is at most 1,000,000,000. Leading zeroes are accepted and normalized;
plus signs, Unicode digits and non-ASCII whitespace are rejected. Only ASCII
space, tab, CR and LF separate integers. Input is at most 16,384 UTF-8 bytes and
8,192 integer tokens. The whole input is parsed and all metadata/code validated
before execution. C checks null and bounded string length before numeric parsing;
its helpers and output buffer have a separate `vm_` prefix.

Header bounds are version1, source N=1..48, fuel0..300, binder count0..3*N and
function count1..N+1. Binder IDs are distinct ascending integers in0..3*N-1;
owners are existing function indices, boxed flags0or1. Root source/parameter are
both-1 and root captures are empty. Lambda source IDs are distinct ascending
integers in0..N-1; parameter ID must be3*sourceID. Each parameter must occur in
that function's local list. Sorted distinct local lists contain exactly the
owned binders; sorted distinct capture lists contain existing binders owned by
other functions. This structural validation does not prove a source compiler's
lexical analysis: canonical IR equality is a separate graded obligation.

There are at most4,096 total instructions, each exactly two integers, and at
most8,192 total local-list entries and8,192 capture-list entries. Every function
has at least one instruction and ends in RETURN with operand0. Opcodes are0..31.
Integer/Boolean/TICK operands, local/environment slot positions, function targets
and absolute same-function jumps must be within their specified domains. Root
cannot be a MAKE_CLOSURE target. Unused operands must be zero. Box stores and
ALLOC_BOX_LOCAL require a descriptor marked boxed. Extra or truncated integers
are rejected. Invalid lengths/counts cannot create an unbounded parsing loop.

Runtime limits are4,096 operand entries,512 active call frames,16,384 active local
slots,4,096 allocated values/private cells,8,192 copied closure-capture slots,
300 emissions and100,000 instruction dispatches. Hitting one of the storage caps
is IR_ERROR RESOURCE; dispatch exhaustion is IR_ERROR GUARD. The source limits
keep canonical execution far below these safety caps: each source entry spends
fuel, each closure captures at most the eight names visible at its source site,
and bookkeeping is finite per expression. The compiler ABI gives a conservative
canonical dispatch bound. Private cells and capture storage do not consume the
32 source-visible reference identities. Private cell objects cannot appear in
ordinary values, parameters, pairs, heap contents, emissions or final results.
A captured private cell may be uninitialized; UNBOX of it is invalid IR. A direct
uninitialized local is also invalid IR. CALL allocates fresh local storage and a
fresh private parameter cell exactly when the parameter descriptor is boxed.
RETURN requires exactly one value above the current activation's operand base.

Source errors retain the original FUEL/UNBOUND/TYPE/HEAP/VALUE behavior, remaining
fuel, complete emissions and every source-visible heap cell. TICK is the only
operation consuming fuel. Both operand expressions precede binary type checking.
Pair expansion is bounded at63 constructors; scalar leaves include closures and
references, rendered as original lambda source IDs and visible allocation IDs.
Private environment/binding/value allocation indices never render.

Typed IR errors are SIZE (byte/token bound), TOKEN (integer lexical/range error),
HEADER (header domains), LENGTH (truncated/extra stream), BINDER (IDs/flags/owner
record), FUNCTION (function/parameter/list shape, final RETURN or fallthrough),
OPCODE (unknown instruction), OPERAND (invalid operand/slot/jump), STACK (underflow
or invalid return arity), STORAGE (uninitialized or invalid private-cell usage),
RESOURCE (runtime storage cap), and GUARD (dispatch cap). Multiple simultaneous
violations need not choose a particular reason; all are normal typed rejection.

Full-output storage proof: an expanded value of size<=63 has at most32 scalar
leaves and31 pair tags. Its longest rendering is317 ASCII bytes (integers can
render as `I -1000`); including its separator costs at most318. Even noncanonical
IR can retain at most300 emissions,32 heap cells and one result, giving at most
333*318 bytes. Heap IDs cost at most96 additional bytes; status/count/fuel labels
fit within100. Normalized IR cannot exceed its16,384-byte original input. Thus
`IR ... RUN ...` is at most16,384+8+333*318+96+100=122,482 bytes, below the unchanged
131,072-byte capture and C-output-buffer limits. IR rejection lines are shorter.
The fixed VM uses no network, filesystem access, model calls or host execution.
"""


def packet_sizes():
    """Measure exact public JSON inventory, excluding provider/host/system context."""
    import tiktoken
    from langbench.catalog.store import Catalog
    from langbench.execution.submission import source_packet
    catalog = Catalog(ROOT)
    encoding = tiktoken.get_encoding("o200k_base")
    rows = []
    for variant in catalog.variants():
        with tempfile.TemporaryDirectory(prefix="langbench-public-packet-") as temporary:
            workspace = Path(temporary) / "workspace"
            catalog.materialize(variant,workspace)
            packet = source_packet(catalog,variant,workspace)
            rows.append({"task":variant.task,"language":variant.language,"naming":variant.naming,
                         "public_json_bytes":len(packet.encode()),"o200k_base_tokens":len(encoding.encode(packet))})
    measured = {"scope":"Exact SourcePacket JSON only; excludes instruction templates, tool/system/host context, revisions and provider framing. Tokenizer proxy is not billed usage or the exact implementing-model tokenizer.",
                "tokenizer":"tiktoken o200k_base","variants":rows}
    (PUBLIC / "packet-sizes.json").write_text(json.dumps(measured,indent=2)+"\n")
    return measured

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--cases")
    parser.add_argument("--handwritten",action="store_true")
    parser.add_argument("--measure-packets",action="store_true")
    parser.add_argument("--verify",action="store_true")
    parser.add_argument("--sanitized-c",action="store_true")
    args = parser.parse_args()
    if args.write: write_artifacts()
    if args.check:
        for language,filename in NAMES.items():
            if (PUBLIC / language / filename).read_text() != native_source(language):
                raise AssertionError((language,"VM source drift"))
        print("Fixed VM byte regeneration: PASS")
    if args.handwritten: print(json.dumps(verify_cases(handwritten_cases()),indent=2))
    if args.verify:
        validation = {"handwritten":verify_cases(handwritten_cases()),
                      "differential":verify_cases(json.loads((PUBLIC / "differential.json").read_text()))}
        (PUBLIC / "validation.json").write_text(json.dumps(validation,indent=2)+"\n")
        print(json.dumps(validation,indent=2))
    if args.sanitized_c:
        cases = handwritten_cases() + json.loads((PUBLIC / "differential.json").read_text())
        validation = verify_cases(cases,("c",),{"c":"gcc -std=c11 -O1 -fsanitize=address,undefined -fno-omit-frame-pointer runner.c -o program"})
        (PUBLIC / "sanitized-c.json").write_text(json.dumps(validation,indent=2)+"\n")
        print(json.dumps(validation,indent=2))
    if args.measure_packets: print(json.dumps(packet_sizes(),indent=2))
    if args.cases: print(json.dumps(verify_cases(json.loads(Path(args.cases).read_text())),indent=2))


if __name__ == "__main__": main()
