export function run_ir(line) {
    const output = [];
    if (typeof line !== "string") return "IR_ERROR TOKEN";
    if (Buffer.byteLength(line, "utf8") > 16384) return "IR_ERROR SIZE";
    if (/[^0-9\- \t\r\n]/.test(line)) return "IR_ERROR TOKEN";
    const parts = line.trim() === "" ? [] : line.trim().split(/[ \t\r\n]+/);
    if (parts.length > 8192) return "IR_ERROR SIZE";
    const tokens = [];
    for (const part of parts) {
        if (!/^-?[0-9]{1,10}$/.test(part)) return "IR_ERROR TOKEN";
        const number = Number(part);
        if (number < -1000000000 || number > 1000000000) return "IR_ERROR TOKEN";
        tokens.push(number);
    }
    let a = 0;
    let b = 0;
    let binder_count = 0;
    let binder_id = 0;
    let binder_index = 0;
    let box_value = 0;
    let boxed = 0;
    let callee_function = 0;
    let callee_locals = 0;
    let capture_count = 0;
    let capture_total = 0;
    let capture_value = 0;
    let closure_capture_count = 0;
    let code_count = 0;
    let code_total = 0;
    let cursor = 0;
    let dispatches = 0;
    let expected_locals = 0;
    let finished = 0;
    let frame_count = 0;
    let frame_index = 0;
    let fuel = 0;
    let function_count = 0;
    let function_index = 0;
    let heap_count = 0;
    let heap_index = 0;
    let input_count = 0;
    let instruction = 0;
    let ir_error = 0;
    let language_error = 0;
    let left_value = 0;
    let local_count = 0;
    let local_total = 0;
    let local_value_count = 0;
    let needed = 0;
    let new_environment = 0;
    let new_first = 0;
    let new_kind = 0;
    let new_second = 0;
    let new_size = 0;
    let node_count = 0;
    let opcode = 0;
    let operand = 0;
    let owner = 0;
    let parameter = 0;
    let parameter_binder = 0;
    let parameter_slot = 0;
    let pc = 0;
    let previous_binder = 0;
    let previous_source = 0;
    let print_count = 0;
    let print_kind = 0;
    let print_value = 0;
    let push_result = 0;
    let result = 0;
    let right_value = 0;
    let section = 0;
    let slot = 0;
    let source = 0;
    let stack_count = 0;
    let token_index = 0;
    let trace_count = 0;
    let trace_index = 0;
    let value_count = 0;
    const binder_ids = Array(144).fill(0);
    const binder_owners = Array(144).fill(0);
    const binder_boxed = Array(144).fill(0);
    const binder_lookup = Array(144).fill(0);
    const function_sources = Array(49).fill(0);
    const function_parameters = Array(49).fill(0);
    const function_local_starts = Array(49).fill(0);
    const function_local_counts = Array(49).fill(0);
    const function_capture_starts = Array(49).fill(0);
    const function_capture_counts = Array(49).fill(0);
    const function_code_starts = Array(49).fill(0);
    const function_code_counts = Array(49).fill(0);
    const local_binders = Array(8192).fill(0);
    const capture_binders = Array(8192).fill(0);
    const code_opcodes = Array(4096).fill(0);
    const code_operands = Array(4096).fill(0);
    const value_kinds = Array(4096).fill(0);
    const value_first = Array(4096).fill(0);
    const value_second = Array(4096).fill(0);
    const value_sizes = Array(4096).fill(0);
    const value_environments = Array(4096).fill(0);
    const closure_captures = Array(8192).fill(0);
    const local_values = Array(16384).fill(0);
    const stack_values = Array(4096).fill(0);
    const frame_functions = Array(512).fill(0);
    const frame_pcs = Array(512).fill(0);
    const frame_bases = Array(512).fill(0);
    const frame_locals = Array(512).fill(0);
    const frame_captures = Array(512).fill(0);
    const heap_values = Array(32).fill(0);
    const trace_values = Array(300).fill(0);
    const print_stack = Array(64).fill(0);
    input_count = tokens.length;
    ir_error = 0;
    node_count = 0;
    fuel = 0;
    binder_count = 0;
    function_count = 0;
    if (input_count < 5) {
        ir_error = 4;
    }
    else {
        node_count = tokens[1];
        fuel = tokens[2];
        binder_count = tokens[3];
        function_count = tokens[4];
        if ((tokens[0] != 1) || (node_count < 1) || (node_count > 48) || (fuel < 0) || (fuel > 300) || (binder_count < 0) || (binder_count > (3 * node_count)) || (function_count < 1) || (function_count > (node_count + 1))) {
            ir_error = 3;
        }
    }
    if (ir_error != 0) {
        binder_count = 0;
        function_count = 0;
    }
    for (binder_index = 0; binder_index < 144; binder_index++) {
        binder_lookup[binder_index] = (-1);
    }
    cursor = 5;
    previous_binder = (-1);
    for (binder_index = 0; binder_index < binder_count; binder_index++) {
        if (ir_error == 0) {
            if ((cursor + 3) > input_count) {
                ir_error = 4;
            }
            else {
                binder_id = tokens[cursor];
                owner = tokens[(cursor + 1)];
                boxed = tokens[(cursor + 2)];
                cursor += 3;
                if ((binder_id <= previous_binder) || (binder_id >= (3 * node_count)) || (owner < 0) || (owner >= function_count) || (boxed < 0) || (boxed > 1)) {
                    ir_error = 5;
                }
                else {
                    binder_ids[binder_index] = binder_id;
                    binder_owners[binder_index] = owner;
                    binder_boxed[binder_index] = boxed;
                    binder_lookup[binder_id] = binder_index;
                    previous_binder = binder_id;
                }
            }
        }
    }
    local_total = 0;
    capture_total = 0;
    code_total = 0;
    previous_source = (-1);
    for (function_index = 0; function_index < function_count; function_index++) {
        if (ir_error == 0) {
            if ((cursor + 3) > input_count) {
                ir_error = 4;
            }
            else {
                source = tokens[cursor];
                parameter = tokens[(cursor + 1)];
                local_count = tokens[(cursor + 2)];
                cursor += 3;
                if (function_index == 0) {
                    if ((source != (-1)) || (parameter != (-1))) {
                        ir_error = 6;
                    }
                }
                else {
                    if ((source < 0) || (source >= node_count) || (source <= previous_source) || (parameter != (3 * source))) {
                        ir_error = 6;
                    }
                    previous_source = source;
                }
                if ((local_count < 0) || (local_count > binder_count) || ((local_total + local_count) > 8192)) {
                    ir_error = 6;
                }
                if ((ir_error == 0) && (((cursor + local_count) + 1) > input_count)) {
                    ir_error = 4;
                }
                if (ir_error == 0) {
                    function_sources[function_index] = source;
                    function_parameters[function_index] = (-1);
                    function_local_starts[function_index] = local_total;
                    function_local_counts[function_index] = local_count;
                    expected_locals = 0;
                    for (binder_index = 0; binder_index < binder_count; binder_index++) {
                        if (binder_owners[binder_index] == function_index) {
                            expected_locals += 1;
                        }
                    }
                    if (expected_locals != local_count) {
                        ir_error = 6;
                    }
                    previous_binder = (-1);
                    for (slot = 0; slot < local_count; slot++) {
                        binder_id = tokens[cursor];
                        cursor += 1;
                        if ((binder_id < 0) || (binder_id <= previous_binder) || (binder_id >= (3 * node_count))) {
                            ir_error = 5;
                        }
                        else {
                            if (binder_lookup[binder_id] < 0) {
                                ir_error = 5;
                            }
                            else {
                                binder_index = binder_lookup[binder_id];
                                if (binder_owners[binder_index] != function_index) {
                                    ir_error = 6;
                                }
                                local_binders[(local_total + slot)] = binder_index;
                                if (binder_id == parameter) {
                                    function_parameters[function_index] = slot;
                                }
                            }
                        }
                        previous_binder = binder_id;
                    }
                    local_total += local_count;
                    if ((function_index > 0) && (function_parameters[function_index] < 0)) {
                        ir_error = 6;
                    }
                    capture_count = tokens[cursor];
                    cursor += 1;
                    if ((capture_count < 0) || (capture_count > binder_count) || ((capture_total + capture_count) > 8192) || ((function_index == 0) && (capture_count != 0))) {
                        ir_error = 6;
                    }
                    if ((ir_error == 0) && (((cursor + capture_count) + 1) > input_count)) {
                        ir_error = 4;
                    }
                    if (ir_error == 0) {
                        function_capture_starts[function_index] = capture_total;
                        function_capture_counts[function_index] = capture_count;
                        previous_binder = (-1);
                        for (slot = 0; slot < capture_count; slot++) {
                            binder_id = tokens[cursor];
                            cursor += 1;
                            if ((binder_id < 0) || (binder_id <= previous_binder) || (binder_id >= (3 * node_count))) {
                                ir_error = 5;
                            }
                            else {
                                if (binder_lookup[binder_id] < 0) {
                                    ir_error = 5;
                                }
                                else {
                                    binder_index = binder_lookup[binder_id];
                                    if (binder_owners[binder_index] == function_index) {
                                        ir_error = 6;
                                    }
                                    capture_binders[(capture_total + slot)] = binder_index;
                                }
                            }
                            previous_binder = binder_id;
                        }
                        capture_total += capture_count;
                        code_count = tokens[cursor];
                        cursor += 1;
                        if ((code_count < 1) || (code_count > 4096) || ((code_total + code_count) > 4096)) {
                            ir_error = 6;
                        }
                        if ((ir_error == 0) && ((cursor + (2 * code_count)) > input_count)) {
                            ir_error = 4;
                        }
                        if (ir_error == 0) {
                            function_code_starts[function_index] = code_total;
                            function_code_counts[function_index] = code_count;
                            for (instruction = 0; instruction < code_count; instruction++) {
                                code_opcodes[(code_total + instruction)] = tokens[cursor];
                                code_operands[(code_total + instruction)] = tokens[(cursor + 1)];
                                cursor += 2;
                            }
                            code_total += code_count;
                            if ((code_opcodes[(code_total - 1)] != 30) || (code_operands[(code_total - 1)] != 0)) {
                                ir_error = 6;
                            }
                        }
                    }
                }
            }
        }
    }
    if ((ir_error == 0) && (cursor != input_count)) {
        ir_error = 4;
    }
    for (function_index = 0; function_index < function_count; function_index++) {
        if (ir_error == 0) {
            for (instruction = 0; instruction < function_code_counts[function_index]; instruction++) {
                opcode = code_opcodes[(function_code_starts[function_index] + instruction)];
                operand = code_operands[(function_code_starts[function_index] + instruction)];
                if ((opcode < 0) || (opcode > 31)) {
                    ir_error = 7;
                }
                else {
                    if (opcode == 0) {
                        if ((operand < 0) || (operand >= node_count)) {
                            ir_error = 8;
                        }
                    }
                    else {
                        if (opcode == 1) {
                            if ((operand < (-1000)) || (operand > 1000)) {
                                ir_error = 8;
                            }
                        }
                        else {
                            if (opcode == 2) {
                                if ((operand < 0) || (operand > 1)) {
                                    ir_error = 8;
                                }
                            }
                            else {
                                if ((opcode == 4) || (opcode == 8) || (opcode == 9) || (opcode == 31)) {
                                    if ((operand < 0) || (operand >= function_local_counts[function_index])) {
                                        ir_error = 8;
                                    }
                                    else {
                                        if ((opcode == 9) || (opcode == 31)) {
                                            if (binder_boxed[local_binders[(function_local_starts[function_index] + operand)]] != 1) {
                                                ir_error = 8;
                                            }
                                        }
                                    }
                                }
                                else {
                                    if ((opcode == 5) || (opcode == 10)) {
                                        if ((operand < 0) || (operand >= function_capture_counts[function_index])) {
                                            ir_error = 8;
                                        }
                                        else {
                                            if (opcode == 10) {
                                                if (binder_boxed[capture_binders[(function_capture_starts[function_index] + operand)]] != 1) {
                                                    ir_error = 8;
                                                }
                                            }
                                        }
                                    }
                                    else {
                                        if (opcode == 12) {
                                            if ((operand < 1) || (operand >= function_count)) {
                                                ir_error = 8;
                                            }
                                        }
                                        else {
                                            if ((opcode == 20) || (opcode == 21)) {
                                                if ((operand < 0) || (operand >= function_code_counts[function_index])) {
                                                    ir_error = 8;
                                                }
                                            }
                                            else {
                                                if (operand != 0) {
                                                    ir_error = 8;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    value_kinds[0] = 2;
    value_sizes[0] = 1;
    value_count = 1;
    closure_capture_count = 0;
    local_value_count = 0;
    stack_count = 0;
    frame_count = 1;
    if (ir_error == 0) {
        local_value_count = function_local_counts[0];
        for (slot = 0; slot < local_value_count; slot++) {
            local_values[slot] = (-1);
        }
    }
    heap_count = 0;
    trace_count = 0;
    language_error = 0;
    dispatches = 0;
    finished = 0;
    result = 0;
    while ((ir_error == 0) && (language_error == 0) && (finished == 0)) {
        if (dispatches >= 100000) {
            ir_error = 12;
        }
        else {
            dispatches += 1;
            frame_index = (frame_count - 1);
            function_index = frame_functions[frame_index];
            pc = frame_pcs[frame_index];
            if ((pc < 0) || (pc >= function_code_counts[function_index])) {
                ir_error = 6;
            }
            else {
                opcode = code_opcodes[(function_code_starts[function_index] + pc)];
                operand = code_operands[(function_code_starts[function_index] + pc)];
                frame_pcs[frame_index] = (pc + 1);
                needed = 0;
                if ((opcode == 6) || (opcode == 7) || (opcode == 8) || (opcode == 9) || (opcode == 10) || (opcode == 15) || (opcode == 16) || (opcode == 17) || (opcode == 18) || (opcode == 20) || (opcode == 22) || (opcode == 23) || (opcode == 29) || (opcode == 30)) {
                    needed = 1;
                }
                else {
                    if ((opcode == 13) || (opcode == 14) || (opcode == 19) || ((opcode >= 24) && (opcode <= 28))) {
                        needed = 2;
                    }
                    else {
                        if (opcode == 12) {
                            needed = function_capture_counts[operand];
                        }
                    }
                }
                if ((stack_count - frame_bases[frame_index]) < needed) {
                    ir_error = 9;
                }
                new_kind = (-1);
                new_first = 0;
                new_second = 0;
                new_size = 1;
                new_environment = 0;
                push_result = 0;
                if (ir_error == 0) {
                    if (needed == 1) {
                        left_value = stack_values[(stack_count - 1)];
                    }
                    else {
                        if (needed == 2) {
                            left_value = stack_values[(stack_count - 2)];
                            right_value = stack_values[(stack_count - 1)];
                        }
                    }
                    if (opcode == 0) {
                        if (fuel == 0) {
                            language_error = 1;
                        }
                        else {
                            fuel -= 1;
                        }
                    }
                    else {
                        if ((opcode == 1) || (opcode == 2)) {
                            new_kind = (opcode - 1);
                            new_first = operand;
                            push_result = 1;
                        }
                        else {
                            if (opcode == 3) {
                                result = 0;
                                push_result = 1;
                            }
                            else {
                                if ((opcode == 4) || (opcode == 5)) {
                                    if (opcode == 4) {
                                        result = local_values[(frame_locals[frame_index] + operand)];
                                    }
                                    else {
                                        result = closure_captures[(frame_captures[frame_index] + operand)];
                                    }
                                    if (result < 0) {
                                        ir_error = 10;
                                    }
                                    else {
                                        push_result = 1;
                                    }
                                }
                                else {
                                    if (opcode == 6) {
                                        stack_count -= 1;
                                        if ((value_kinds[left_value] != 6) || (value_first[left_value] < 0)) {
                                            ir_error = 10;
                                        }
                                        else {
                                            result = value_first[left_value];
                                            push_result = 1;
                                        }
                                    }
                                    else {
                                        if (opcode == 7) {
                                            stack_count -= 1;
                                            if (value_kinds[left_value] == 6) {
                                                ir_error = 10;
                                            }
                                            else {
                                                new_kind = 6;
                                                new_first = left_value;
                                                push_result = 1;
                                            }
                                        }
                                        else {
                                            if (opcode == 8) {
                                                stack_count -= 1;
                                                binder_index = local_binders[(function_local_starts[function_index] + operand)];
                                                if (((binder_boxed[binder_index] == 1) && (value_kinds[left_value] != 6)) || ((binder_boxed[binder_index] == 0) && (value_kinds[left_value] == 6))) {
                                                    ir_error = 10;
                                                }
                                                else {
                                                    local_values[(frame_locals[frame_index] + operand)] = left_value;
                                                }
                                            }
                                            else {
                                                if ((opcode == 9) || (opcode == 10)) {
                                                    stack_count -= 1;
                                                    if (opcode == 9) {
                                                        box_value = local_values[(frame_locals[frame_index] + operand)];
                                                    }
                                                    else {
                                                        box_value = closure_captures[(frame_captures[frame_index] + operand)];
                                                    }
                                                    if (box_value < 0) {
                                                        ir_error = 10;
                                                    }
                                                    else {
                                                        if ((value_kinds[box_value] != 6) || (value_kinds[left_value] == 6)) {
                                                            ir_error = 10;
                                                        }
                                                        else {
                                                            value_first[box_value] = left_value;
                                                        }
                                                    }
                                                }
                                                else {
                                                    if (opcode == 11) {
                                                        language_error = 2;
                                                    }
                                                    else {
                                                        if (opcode == 12) {
                                                            capture_count = function_capture_counts[operand];
                                                            if ((closure_capture_count + capture_count) > 8192) {
                                                                ir_error = 11;
                                                            }
                                                            else {
                                                                for (slot = 0; slot < capture_count; slot++) {
                                                                    capture_value = stack_values[((stack_count - capture_count) + slot)];
                                                                    binder_index = capture_binders[(function_capture_starts[operand] + slot)];
                                                                    if (((binder_boxed[binder_index] == 1) && (value_kinds[capture_value] != 6)) || ((binder_boxed[binder_index] == 0) && (value_kinds[capture_value] == 6))) {
                                                                        ir_error = 10;
                                                                    }
                                                                    closure_captures[(closure_capture_count + slot)] = capture_value;
                                                                }
                                                                stack_count -= capture_count;
                                                                new_kind = 3;
                                                                new_first = operand;
                                                                new_environment = closure_capture_count;
                                                                closure_capture_count += capture_count;
                                                                push_result = 1;
                                                            }
                                                        }
                                                        else {
                                                            if (opcode == 13) {
                                                                stack_count -= 2;
                                                                if ((value_kinds[left_value] == 6) || (value_kinds[right_value] == 6)) {
                                                                    ir_error = 10;
                                                                }
                                                                else {
                                                                    if (value_kinds[left_value] != 3) {
                                                                        language_error = 3;
                                                                    }
                                                                    else {
                                                                        callee_function = value_first[left_value];
                                                                        callee_locals = function_local_counts[callee_function];
                                                                        if ((frame_count >= 512) || ((local_value_count + callee_locals) > 16384)) {
                                                                            ir_error = 11;
                                                                        }
                                                                        else {
                                                                            frame_functions[frame_count] = callee_function;
                                                                            frame_pcs[frame_count] = 0;
                                                                            frame_bases[frame_count] = stack_count;
                                                                            frame_locals[frame_count] = local_value_count;
                                                                            frame_captures[frame_count] = value_environments[left_value];
                                                                            for (slot = 0; slot < callee_locals; slot++) {
                                                                                local_values[(local_value_count + slot)] = (-1);
                                                                            }
                                                                            parameter_slot = function_parameters[callee_function];
                                                                            parameter_binder = local_binders[(function_local_starts[callee_function] + parameter_slot)];
                                                                            if (binder_boxed[parameter_binder] == 1) {
                                                                                if (value_count >= 4096) {
                                                                                    ir_error = 11;
                                                                                }
                                                                                else {
                                                                                    value_kinds[value_count] = 6;
                                                                                    value_first[value_count] = right_value;
                                                                                    value_sizes[value_count] = 1;
                                                                                    local_values[(local_value_count + parameter_slot)] = value_count;
                                                                                    value_count += 1;
                                                                                }
                                                                            }
                                                                            else {
                                                                                local_values[(local_value_count + parameter_slot)] = right_value;
                                                                            }
                                                                            local_value_count += callee_locals;
                                                                            frame_count += 1;
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                            else {
                                                                if (opcode == 14) {
                                                                    stack_count -= 2;
                                                                    if ((value_kinds[left_value] == 6) || (value_kinds[right_value] == 6)) {
                                                                        ir_error = 10;
                                                                    }
                                                                    else {
                                                                        new_size = ((1 + value_sizes[left_value]) + value_sizes[right_value]);
                                                                        if (new_size > 63) {
                                                                            language_error = 5;
                                                                        }
                                                                        else {
                                                                            new_kind = 5;
                                                                            new_first = left_value;
                                                                            new_second = right_value;
                                                                            push_result = 1;
                                                                        }
                                                                    }
                                                                }
                                                                else {
                                                                    if ((opcode == 15) || (opcode == 16)) {
                                                                        stack_count -= 1;
                                                                        if (value_kinds[left_value] == 6) {
                                                                            ir_error = 10;
                                                                        }
                                                                        else {
                                                                            if (value_kinds[left_value] != 5) {
                                                                                language_error = 3;
                                                                            }
                                                                            else {
                                                                                result = value_first[left_value];
                                                                                if (opcode == 16) {
                                                                                    result = value_second[left_value];
                                                                                }
                                                                                push_result = 1;
                                                                            }
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (opcode == 17) {
                                                                            stack_count -= 1;
                                                                            if (value_kinds[left_value] == 6) {
                                                                                ir_error = 10;
                                                                            }
                                                                            else {
                                                                                if (heap_count == 32) {
                                                                                    language_error = 4;
                                                                                }
                                                                                else {
                                                                                    heap_values[heap_count] = left_value;
                                                                                    new_kind = 4;
                                                                                    new_first = heap_count;
                                                                                    heap_count += 1;
                                                                                    push_result = 1;
                                                                                }
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (opcode == 18) {
                                                                                stack_count -= 1;
                                                                                if (value_kinds[left_value] == 6) {
                                                                                    ir_error = 10;
                                                                                }
                                                                                else {
                                                                                    if (value_kinds[left_value] != 4) {
                                                                                        language_error = 3;
                                                                                    }
                                                                                    else {
                                                                                        result = heap_values[value_first[left_value]];
                                                                                        push_result = 1;
                                                                                    }
                                                                                }
                                                                            }
                                                                            else {
                                                                                if (opcode == 19) {
                                                                                    stack_count -= 2;
                                                                                    if ((value_kinds[left_value] == 6) || (value_kinds[right_value] == 6)) {
                                                                                        ir_error = 10;
                                                                                    }
                                                                                    else {
                                                                                        if (value_kinds[left_value] != 4) {
                                                                                            language_error = 3;
                                                                                        }
                                                                                        else {
                                                                                            heap_values[value_first[left_value]] = right_value;
                                                                                            result = 0;
                                                                                            push_result = 1;
                                                                                        }
                                                                                    }
                                                                                }
                                                                                else {
                                                                                    if (opcode == 20) {
                                                                                        stack_count -= 1;
                                                                                        if (value_kinds[left_value] == 6) {
                                                                                            ir_error = 10;
                                                                                        }
                                                                                        else {
                                                                                            if (value_kinds[left_value] != 1) {
                                                                                                language_error = 3;
                                                                                            }
                                                                                            else {
                                                                                                if (value_first[left_value] == 0) {
                                                                                                    frame_pcs[frame_index] = operand;
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                    else {
                                                                                        if (opcode == 21) {
                                                                                            frame_pcs[frame_index] = operand;
                                                                                        }
                                                                                        else {
                                                                                            if (opcode == 22) {
                                                                                                stack_count -= 1;
                                                                                            }
                                                                                            else {
                                                                                                if (opcode == 23) {
                                                                                                    if (value_kinds[left_value] == 6) {
                                                                                                        ir_error = 10;
                                                                                                    }
                                                                                                    else {
                                                                                                        if (trace_count >= 300) {
                                                                                                            ir_error = 11;
                                                                                                        }
                                                                                                        else {
                                                                                                            trace_values[trace_count] = left_value;
                                                                                                            trace_count += 1;
                                                                                                        }
                                                                                                    }
                                                                                                }
                                                                                                else {
                                                                                                    if ((opcode >= 24) && (opcode <= 28)) {
                                                                                                        stack_count -= 2;
                                                                                                        if ((value_kinds[left_value] == 6) || (value_kinds[right_value] == 6)) {
                                                                                                            ir_error = 10;
                                                                                                        }
                                                                                                        else {
                                                                                                            if ((value_kinds[left_value] != 0) || (value_kinds[right_value] != 0)) {
                                                                                                                language_error = 3;
                                                                                                            }
                                                                                                            else {
                                                                                                                a = value_first[left_value];
                                                                                                                b = value_first[right_value];
                                                                                                                new_kind = 0;
                                                                                                                if (opcode == 24) {
                                                                                                                    new_first = Math.max((-1000), Math.min(1000, (a + b)));
                                                                                                                }
                                                                                                                else {
                                                                                                                    if (opcode == 25) {
                                                                                                                        new_first = Math.max((-1000), Math.min(1000, (a - b)));
                                                                                                                    }
                                                                                                                    else {
                                                                                                                        if (opcode == 26) {
                                                                                                                            new_first = Math.max((-1000), Math.min(1000, (a * b)));
                                                                                                                        }
                                                                                                                        else {
                                                                                                                            if (opcode == 27) {
                                                                                                                                new_kind = 1;
                                                                                                                                if (a < b) {
                                                                                                                                    new_first = 1;
                                                                                                                                }
                                                                                                                            }
                                                                                                                            else {
                                                                                                                                new_kind = 1;
                                                                                                                                if (a == b) {
                                                                                                                                    new_first = 1;
                                                                                                                                }
                                                                                                                            }
                                                                                                                        }
                                                                                                                    }
                                                                                                                }
                                                                                                                push_result = 1;
                                                                                                            }
                                                                                                        }
                                                                                                    }
                                                                                                    else {
                                                                                                        if (opcode == 29) {
                                                                                                            stack_count -= 1;
                                                                                                            if (value_kinds[left_value] == 6) {
                                                                                                                ir_error = 10;
                                                                                                            }
                                                                                                            else {
                                                                                                                if (value_kinds[left_value] != 1) {
                                                                                                                    language_error = 3;
                                                                                                                }
                                                                                                                else {
                                                                                                                    new_kind = 1;
                                                                                                                    new_first = (1 - value_first[left_value]);
                                                                                                                    push_result = 1;
                                                                                                                }
                                                                                                            }
                                                                                                        }
                                                                                                        else {
                                                                                                            if (opcode == 30) {
                                                                                                                if (stack_count != (frame_bases[frame_index] + 1)) {
                                                                                                                    ir_error = 9;
                                                                                                                }
                                                                                                                else {
                                                                                                                    if (value_kinds[left_value] == 6) {
                                                                                                                        ir_error = 10;
                                                                                                                    }
                                                                                                                    else {
                                                                                                                        result = left_value;
                                                                                                                        stack_count -= 1;
                                                                                                                        local_value_count = frame_locals[frame_index];
                                                                                                                        frame_count -= 1;
                                                                                                                        if (frame_count == 0) {
                                                                                                                            finished = 1;
                                                                                                                        }
                                                                                                                        else {
                                                                                                                            push_result = 1;
                                                                                                                        }
                                                                                                                    }
                                                                                                                }
                                                                                                            }
                                                                                                            else {
                                                                                                                if (opcode == 31) {
                                                                                                                    if (value_count >= 4096) {
                                                                                                                        ir_error = 11;
                                                                                                                    }
                                                                                                                    else {
                                                                                                                        value_kinds[value_count] = 6;
                                                                                                                        value_first[value_count] = (-1);
                                                                                                                        value_sizes[value_count] = 1;
                                                                                                                        local_values[(frame_locals[frame_index] + operand)] = value_count;
                                                                                                                        value_count += 1;
                                                                                                                    }
                                                                                                                }
                                                                                                            }
                                                                                                        }
                                                                                                    }
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((ir_error == 0) && (language_error == 0)) {
                        if (new_kind >= 0) {
                            if (value_count >= 4096) {
                                ir_error = 11;
                            }
                            else {
                                value_kinds[value_count] = new_kind;
                                value_first[value_count] = new_first;
                                value_second[value_count] = new_second;
                                value_sizes[value_count] = new_size;
                                value_environments[value_count] = new_environment;
                                result = value_count;
                                value_count += 1;
                            }
                        }
                        if ((push_result == 1) && (ir_error == 0)) {
                            if (stack_count >= 4096) {
                                ir_error = 11;
                            }
                            else {
                                stack_values[stack_count] = result;
                                stack_count += 1;
                            }
                        }
                    }
                }
            }
        }
    }
    if (ir_error != 0) {
        output.push(String("IR_ERROR"));
        if (ir_error == 3) {
            output.push(String("HEADER"));
        }
        else {
            if (ir_error == 4) {
                output.push(String("LENGTH"));
            }
            else {
                if (ir_error == 5) {
                    output.push(String("BINDER"));
                }
                else {
                    if (ir_error == 6) {
                        output.push(String("FUNCTION"));
                    }
                    else {
                        if (ir_error == 7) {
                            output.push(String("OPCODE"));
                        }
                        else {
                            if (ir_error == 8) {
                                output.push(String("OPERAND"));
                            }
                            else {
                                if (ir_error == 9) {
                                    output.push(String("STACK"));
                                }
                                else {
                                    if (ir_error == 10) {
                                        output.push(String("STORAGE"));
                                    }
                                    else {
                                        if (ir_error == 11) {
                                            output.push(String("RESOURCE"));
                                        }
                                        else {
                                            output.push(String("GUARD"));
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        return output.join(" ");
    }
    output.push(String("IR"));
    for (token_index = 0; token_index < input_count; token_index++) {
        output.push(String(tokens[token_index]));
    }
    output.push(String("RUN"));
    if (language_error == 0) {
        output.push(String("OK"));
    }
    else {
        output.push(String("ERROR"));
        if (language_error == 1) {
            output.push(String("FUEL"));
        }
        else {
            if (language_error == 2) {
                output.push(String("UNBOUND"));
            }
            else {
                if (language_error == 3) {
                    output.push(String("TYPE"));
                }
                else {
                    if (language_error == 4) {
                        output.push(String("HEAP"));
                    }
                    else {
                        output.push(String("VALUE"));
                    }
                }
            }
        }
    }
    print_count = 0;
    if (language_error == 0) {
        print_stack[0] = result;
        print_count = 1;
    }
    section = 0;
    trace_index = 0;
    heap_index = 0;
    while (section < 3) {
        while (print_count > 0) {
            print_count -= 1;
            print_value = print_stack[print_count];
            print_kind = value_kinds[print_value];
            if (print_kind == 0) {
                output.push(String("I"));
                output.push(String(value_first[print_value]));
            }
            else {
                if (print_kind == 1) {
                    output.push(String("B"));
                    output.push(String(value_first[print_value]));
                }
                else {
                    if (print_kind == 2) {
                        output.push(String("U"));
                    }
                    else {
                        if (print_kind == 3) {
                            output.push(String("C"));
                            output.push(String(function_sources[value_first[print_value]]));
                        }
                        else {
                            if (print_kind == 4) {
                                output.push(String("R"));
                                output.push(String(value_first[print_value]));
                            }
                            else {
                                output.push(String("P"));
                                print_stack[print_count] = value_second[print_value];
                                print_count += 1;
                                print_stack[print_count] = value_first[print_value];
                                print_count += 1;
                            }
                        }
                    }
                }
            }
        }
        if (section == 0) {
            output.push(String("F"));
            output.push(String(fuel));
            output.push(String("T"));
            output.push(String(trace_count));
            section = 1;
        }
        else {
            if (section == 1) {
                if (trace_index < trace_count) {
                    print_stack[0] = trace_values[trace_index];
                    print_count = 1;
                    trace_index += 1;
                }
                else {
                    output.push(String("H"));
                    output.push(String(heap_count));
                    section = 2;
                }
            }
            else {
                if (heap_index < heap_count) {
                    output.push(String(heap_index));
                    print_stack[0] = heap_values[heap_index];
                    print_count = 1;
                    heap_index += 1;
                }
                else {
                    section = 3;
                }
            }
        }
    }
    return output.join(" ");
}
