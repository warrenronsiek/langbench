#[allow(unused_parens, unused_mut, unused_assignments, unused_variables)]
pub fn run_ir(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    if line.len() > 16384 { return "IR_ERROR SIZE".to_string(); }
    if line.bytes().any(|byte| !byte.is_ascii_digit() && !b"- \t\r\n".contains(&byte)) { return "IR_ERROR TOKEN".to_string(); }
    let mut tokens: Vec<i64> = Vec::new();
    for part in line.split_ascii_whitespace() {
        if tokens.len() >= 8192 { return "IR_ERROR SIZE".to_string(); }
        let digits = part.strip_prefix('-').unwrap_or(part);
        if digits.is_empty() || digits.len() > 10 || !digits.bytes().all(|byte| byte.is_ascii_digit()) { return "IR_ERROR TOKEN".to_string(); }
        let number = match part.parse::<i64>() { Ok(value) => value, Err(_) => return "IR_ERROR TOKEN".to_string() };
        if !(-1000000000..=1000000000).contains(&number) { return "IR_ERROR TOKEN".to_string(); }
        tokens.push(number);
    }
    let mut a: i64 = 0;
    let mut b: i64 = 0;
    let mut binder_count: i64 = 0;
    let mut binder_id: i64 = 0;
    let mut binder_index: i64 = 0;
    let mut box_value: i64 = 0;
    let mut boxed: i64 = 0;
    let mut callee_function: i64 = 0;
    let mut callee_locals: i64 = 0;
    let mut capture_count: i64 = 0;
    let mut capture_total: i64 = 0;
    let mut capture_value: i64 = 0;
    let mut closure_capture_count: i64 = 0;
    let mut code_count: i64 = 0;
    let mut code_total: i64 = 0;
    let mut cursor: i64 = 0;
    let mut dispatches: i64 = 0;
    let mut expected_locals: i64 = 0;
    let mut finished: i64 = 0;
    let mut frame_count: i64 = 0;
    let mut frame_index: i64 = 0;
    let mut fuel: i64 = 0;
    let mut function_count: i64 = 0;
    let mut function_index: i64 = 0;
    let mut heap_count: i64 = 0;
    let mut heap_index: i64 = 0;
    let mut input_count: i64 = 0;
    let mut instruction: i64 = 0;
    let mut ir_error: i64 = 0;
    let mut language_error: i64 = 0;
    let mut left_value: i64 = 0;
    let mut local_count: i64 = 0;
    let mut local_total: i64 = 0;
    let mut local_value_count: i64 = 0;
    let mut needed: i64 = 0;
    let mut new_environment: i64 = 0;
    let mut new_first: i64 = 0;
    let mut new_kind: i64 = 0;
    let mut new_second: i64 = 0;
    let mut new_size: i64 = 0;
    let mut node_count: i64 = 0;
    let mut opcode: i64 = 0;
    let mut operand: i64 = 0;
    let mut owner: i64 = 0;
    let mut parameter: i64 = 0;
    let mut parameter_binder: i64 = 0;
    let mut parameter_slot: i64 = 0;
    let mut pc: i64 = 0;
    let mut previous_binder: i64 = 0;
    let mut previous_source: i64 = 0;
    let mut print_count: i64 = 0;
    let mut print_kind: i64 = 0;
    let mut print_value: i64 = 0;
    let mut push_result: i64 = 0;
    let mut result: i64 = 0;
    let mut right_value: i64 = 0;
    let mut section: i64 = 0;
    let mut slot: i64 = 0;
    let mut source: i64 = 0;
    let mut stack_count: i64 = 0;
    let mut token_index: i64 = 0;
    let mut trace_count: i64 = 0;
    let mut trace_index: i64 = 0;
    let mut value_count: i64 = 0;
    let mut binder_ids: Vec<i64> = vec![0; 144];
    let mut binder_owners: Vec<i64> = vec![0; 144];
    let mut binder_boxed: Vec<i64> = vec![0; 144];
    let mut binder_lookup: Vec<i64> = vec![0; 144];
    let mut function_sources: Vec<i64> = vec![0; 49];
    let mut function_parameters: Vec<i64> = vec![0; 49];
    let mut function_local_starts: Vec<i64> = vec![0; 49];
    let mut function_local_counts: Vec<i64> = vec![0; 49];
    let mut function_capture_starts: Vec<i64> = vec![0; 49];
    let mut function_capture_counts: Vec<i64> = vec![0; 49];
    let mut function_code_starts: Vec<i64> = vec![0; 49];
    let mut function_code_counts: Vec<i64> = vec![0; 49];
    let mut local_binders: Vec<i64> = vec![0; 8192];
    let mut capture_binders: Vec<i64> = vec![0; 8192];
    let mut code_opcodes: Vec<i64> = vec![0; 4096];
    let mut code_operands: Vec<i64> = vec![0; 4096];
    let mut value_kinds: Vec<i64> = vec![0; 4096];
    let mut value_first: Vec<i64> = vec![0; 4096];
    let mut value_second: Vec<i64> = vec![0; 4096];
    let mut value_sizes: Vec<i64> = vec![0; 4096];
    let mut value_environments: Vec<i64> = vec![0; 4096];
    let mut closure_captures: Vec<i64> = vec![0; 8192];
    let mut local_values: Vec<i64> = vec![0; 16384];
    let mut stack_values: Vec<i64> = vec![0; 4096];
    let mut frame_functions: Vec<i64> = vec![0; 512];
    let mut frame_pcs: Vec<i64> = vec![0; 512];
    let mut frame_bases: Vec<i64> = vec![0; 512];
    let mut frame_locals: Vec<i64> = vec![0; 512];
    let mut frame_captures: Vec<i64> = vec![0; 512];
    let mut heap_values: Vec<i64> = vec![0; 32];
    let mut trace_values: Vec<i64> = vec![0; 300];
    let mut print_stack: Vec<i64> = vec![0; 64];
    input_count = tokens.len() as i64;
    ir_error = 0;
    node_count = 0;
    fuel = 0;
    binder_count = 0;
    function_count = 0;
    if (input_count < 5) {
        ir_error = 4;
    }
    else {
        node_count = tokens[(1) as usize];
        fuel = tokens[(2) as usize];
        binder_count = tokens[(3) as usize];
        function_count = tokens[(4) as usize];
        if ((tokens[(0) as usize] != 1) || (node_count < 1) || (node_count > 48) || (fuel < 0) || (fuel > 300) || (binder_count < 0) || (binder_count > (3 * node_count)) || (function_count < 1) || (function_count > (node_count + 1))) {
            ir_error = 3;
        }
    }
    if (ir_error != 0) {
        binder_count = 0;
        function_count = 0;
    }
    for binder_index in 0..144 {
        binder_lookup[(binder_index) as usize] = (-1);
    }
    cursor = 5;
    previous_binder = (-1);
    for binder_index in 0..binder_count {
        if (ir_error == 0) {
            if ((cursor + 3) > input_count) {
                ir_error = 4;
            }
            else {
                binder_id = tokens[(cursor) as usize];
                owner = tokens[((cursor + 1)) as usize];
                boxed = tokens[((cursor + 2)) as usize];
                cursor += 3;
                if ((binder_id <= previous_binder) || (binder_id >= (3 * node_count)) || (owner < 0) || (owner >= function_count) || (boxed < 0) || (boxed > 1)) {
                    ir_error = 5;
                }
                else {
                    binder_ids[(binder_index) as usize] = binder_id;
                    binder_owners[(binder_index) as usize] = owner;
                    binder_boxed[(binder_index) as usize] = boxed;
                    binder_lookup[(binder_id) as usize] = binder_index;
                    previous_binder = binder_id;
                }
            }
        }
    }
    local_total = 0;
    capture_total = 0;
    code_total = 0;
    previous_source = (-1);
    for function_index in 0..function_count {
        if (ir_error == 0) {
            if ((cursor + 3) > input_count) {
                ir_error = 4;
            }
            else {
                source = tokens[(cursor) as usize];
                parameter = tokens[((cursor + 1)) as usize];
                local_count = tokens[((cursor + 2)) as usize];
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
                    function_sources[(function_index) as usize] = source;
                    function_parameters[(function_index) as usize] = (-1);
                    function_local_starts[(function_index) as usize] = local_total;
                    function_local_counts[(function_index) as usize] = local_count;
                    expected_locals = 0;
                    for binder_index in 0..binder_count {
                        if (binder_owners[(binder_index) as usize] == function_index) {
                            expected_locals += 1;
                        }
                    }
                    if (expected_locals != local_count) {
                        ir_error = 6;
                    }
                    previous_binder = (-1);
                    for slot in 0..local_count {
                        binder_id = tokens[(cursor) as usize];
                        cursor += 1;
                        if ((binder_id < 0) || (binder_id <= previous_binder) || (binder_id >= (3 * node_count))) {
                            ir_error = 5;
                        }
                        else {
                            if (binder_lookup[(binder_id) as usize] < 0) {
                                ir_error = 5;
                            }
                            else {
                                binder_index = binder_lookup[(binder_id) as usize];
                                if (binder_owners[(binder_index) as usize] != function_index) {
                                    ir_error = 6;
                                }
                                local_binders[((local_total + slot)) as usize] = binder_index;
                                if (binder_id == parameter) {
                                    function_parameters[(function_index) as usize] = slot;
                                }
                            }
                        }
                        previous_binder = binder_id;
                    }
                    local_total += local_count;
                    if ((function_index > 0) && (function_parameters[(function_index) as usize] < 0)) {
                        ir_error = 6;
                    }
                    capture_count = tokens[(cursor) as usize];
                    cursor += 1;
                    if ((capture_count < 0) || (capture_count > binder_count) || ((capture_total + capture_count) > 8192) || ((function_index == 0) && (capture_count != 0))) {
                        ir_error = 6;
                    }
                    if ((ir_error == 0) && (((cursor + capture_count) + 1) > input_count)) {
                        ir_error = 4;
                    }
                    if (ir_error == 0) {
                        function_capture_starts[(function_index) as usize] = capture_total;
                        function_capture_counts[(function_index) as usize] = capture_count;
                        previous_binder = (-1);
                        for slot in 0..capture_count {
                            binder_id = tokens[(cursor) as usize];
                            cursor += 1;
                            if ((binder_id < 0) || (binder_id <= previous_binder) || (binder_id >= (3 * node_count))) {
                                ir_error = 5;
                            }
                            else {
                                if (binder_lookup[(binder_id) as usize] < 0) {
                                    ir_error = 5;
                                }
                                else {
                                    binder_index = binder_lookup[(binder_id) as usize];
                                    if (binder_owners[(binder_index) as usize] == function_index) {
                                        ir_error = 6;
                                    }
                                    capture_binders[((capture_total + slot)) as usize] = binder_index;
                                }
                            }
                            previous_binder = binder_id;
                        }
                        capture_total += capture_count;
                        code_count = tokens[(cursor) as usize];
                        cursor += 1;
                        if ((code_count < 1) || (code_count > 4096) || ((code_total + code_count) > 4096)) {
                            ir_error = 6;
                        }
                        if ((ir_error == 0) && ((cursor + (2 * code_count)) > input_count)) {
                            ir_error = 4;
                        }
                        if (ir_error == 0) {
                            function_code_starts[(function_index) as usize] = code_total;
                            function_code_counts[(function_index) as usize] = code_count;
                            for instruction in 0..code_count {
                                code_opcodes[((code_total + instruction)) as usize] = tokens[(cursor) as usize];
                                code_operands[((code_total + instruction)) as usize] = tokens[((cursor + 1)) as usize];
                                cursor += 2;
                            }
                            code_total += code_count;
                            if ((code_opcodes[((code_total - 1)) as usize] != 30) || (code_operands[((code_total - 1)) as usize] != 0)) {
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
    for function_index in 0..function_count {
        if (ir_error == 0) {
            for instruction in 0..function_code_counts[(function_index) as usize] {
                opcode = code_opcodes[((function_code_starts[(function_index) as usize] + instruction)) as usize];
                operand = code_operands[((function_code_starts[(function_index) as usize] + instruction)) as usize];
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
                                    if ((operand < 0) || (operand >= function_local_counts[(function_index) as usize])) {
                                        ir_error = 8;
                                    }
                                    else {
                                        if ((opcode == 9) || (opcode == 31)) {
                                            if (binder_boxed[(local_binders[((function_local_starts[(function_index) as usize] + operand)) as usize]) as usize] != 1) {
                                                ir_error = 8;
                                            }
                                        }
                                    }
                                }
                                else {
                                    if ((opcode == 5) || (opcode == 10)) {
                                        if ((operand < 0) || (operand >= function_capture_counts[(function_index) as usize])) {
                                            ir_error = 8;
                                        }
                                        else {
                                            if (opcode == 10) {
                                                if (binder_boxed[(capture_binders[((function_capture_starts[(function_index) as usize] + operand)) as usize]) as usize] != 1) {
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
                                                if ((operand < 0) || (operand >= function_code_counts[(function_index) as usize])) {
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
    value_kinds[(0) as usize] = 2;
    value_sizes[(0) as usize] = 1;
    value_count = 1;
    closure_capture_count = 0;
    local_value_count = 0;
    stack_count = 0;
    frame_count = 1;
    if (ir_error == 0) {
        local_value_count = function_local_counts[(0) as usize];
        for slot in 0..local_value_count {
            local_values[(slot) as usize] = (-1);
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
            function_index = frame_functions[(frame_index) as usize];
            pc = frame_pcs[(frame_index) as usize];
            if ((pc < 0) || (pc >= function_code_counts[(function_index) as usize])) {
                ir_error = 6;
            }
            else {
                opcode = code_opcodes[((function_code_starts[(function_index) as usize] + pc)) as usize];
                operand = code_operands[((function_code_starts[(function_index) as usize] + pc)) as usize];
                frame_pcs[(frame_index) as usize] = (pc + 1);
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
                            needed = function_capture_counts[(operand) as usize];
                        }
                    }
                }
                if ((stack_count - frame_bases[(frame_index) as usize]) < needed) {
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
                        left_value = stack_values[((stack_count - 1)) as usize];
                    }
                    else {
                        if (needed == 2) {
                            left_value = stack_values[((stack_count - 2)) as usize];
                            right_value = stack_values[((stack_count - 1)) as usize];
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
                                        result = local_values[((frame_locals[(frame_index) as usize] + operand)) as usize];
                                    }
                                    else {
                                        result = closure_captures[((frame_captures[(frame_index) as usize] + operand)) as usize];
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
                                        if ((value_kinds[(left_value) as usize] != 6) || (value_first[(left_value) as usize] < 0)) {
                                            ir_error = 10;
                                        }
                                        else {
                                            result = value_first[(left_value) as usize];
                                            push_result = 1;
                                        }
                                    }
                                    else {
                                        if (opcode == 7) {
                                            stack_count -= 1;
                                            if (value_kinds[(left_value) as usize] == 6) {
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
                                                binder_index = local_binders[((function_local_starts[(function_index) as usize] + operand)) as usize];
                                                if (((binder_boxed[(binder_index) as usize] == 1) && (value_kinds[(left_value) as usize] != 6)) || ((binder_boxed[(binder_index) as usize] == 0) && (value_kinds[(left_value) as usize] == 6))) {
                                                    ir_error = 10;
                                                }
                                                else {
                                                    local_values[((frame_locals[(frame_index) as usize] + operand)) as usize] = left_value;
                                                }
                                            }
                                            else {
                                                if ((opcode == 9) || (opcode == 10)) {
                                                    stack_count -= 1;
                                                    if (opcode == 9) {
                                                        box_value = local_values[((frame_locals[(frame_index) as usize] + operand)) as usize];
                                                    }
                                                    else {
                                                        box_value = closure_captures[((frame_captures[(frame_index) as usize] + operand)) as usize];
                                                    }
                                                    if (box_value < 0) {
                                                        ir_error = 10;
                                                    }
                                                    else {
                                                        if ((value_kinds[(box_value) as usize] != 6) || (value_kinds[(left_value) as usize] == 6)) {
                                                            ir_error = 10;
                                                        }
                                                        else {
                                                            value_first[(box_value) as usize] = left_value;
                                                        }
                                                    }
                                                }
                                                else {
                                                    if (opcode == 11) {
                                                        language_error = 2;
                                                    }
                                                    else {
                                                        if (opcode == 12) {
                                                            capture_count = function_capture_counts[(operand) as usize];
                                                            if ((closure_capture_count + capture_count) > 8192) {
                                                                ir_error = 11;
                                                            }
                                                            else {
                                                                for slot in 0..capture_count {
                                                                    capture_value = stack_values[(((stack_count - capture_count) + slot)) as usize];
                                                                    binder_index = capture_binders[((function_capture_starts[(operand) as usize] + slot)) as usize];
                                                                    if (((binder_boxed[(binder_index) as usize] == 1) && (value_kinds[(capture_value) as usize] != 6)) || ((binder_boxed[(binder_index) as usize] == 0) && (value_kinds[(capture_value) as usize] == 6))) {
                                                                        ir_error = 10;
                                                                    }
                                                                    closure_captures[((closure_capture_count + slot)) as usize] = capture_value;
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
                                                                if ((value_kinds[(left_value) as usize] == 6) || (value_kinds[(right_value) as usize] == 6)) {
                                                                    ir_error = 10;
                                                                }
                                                                else {
                                                                    if (value_kinds[(left_value) as usize] != 3) {
                                                                        language_error = 3;
                                                                    }
                                                                    else {
                                                                        callee_function = value_first[(left_value) as usize];
                                                                        callee_locals = function_local_counts[(callee_function) as usize];
                                                                        if ((frame_count >= 512) || ((local_value_count + callee_locals) > 16384)) {
                                                                            ir_error = 11;
                                                                        }
                                                                        else {
                                                                            frame_functions[(frame_count) as usize] = callee_function;
                                                                            frame_pcs[(frame_count) as usize] = 0;
                                                                            frame_bases[(frame_count) as usize] = stack_count;
                                                                            frame_locals[(frame_count) as usize] = local_value_count;
                                                                            frame_captures[(frame_count) as usize] = value_environments[(left_value) as usize];
                                                                            for slot in 0..callee_locals {
                                                                                local_values[((local_value_count + slot)) as usize] = (-1);
                                                                            }
                                                                            parameter_slot = function_parameters[(callee_function) as usize];
                                                                            parameter_binder = local_binders[((function_local_starts[(callee_function) as usize] + parameter_slot)) as usize];
                                                                            if (binder_boxed[(parameter_binder) as usize] == 1) {
                                                                                if (value_count >= 4096) {
                                                                                    ir_error = 11;
                                                                                }
                                                                                else {
                                                                                    value_kinds[(value_count) as usize] = 6;
                                                                                    value_first[(value_count) as usize] = right_value;
                                                                                    value_sizes[(value_count) as usize] = 1;
                                                                                    local_values[((local_value_count + parameter_slot)) as usize] = value_count;
                                                                                    value_count += 1;
                                                                                }
                                                                            }
                                                                            else {
                                                                                local_values[((local_value_count + parameter_slot)) as usize] = right_value;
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
                                                                    if ((value_kinds[(left_value) as usize] == 6) || (value_kinds[(right_value) as usize] == 6)) {
                                                                        ir_error = 10;
                                                                    }
                                                                    else {
                                                                        new_size = ((1 + value_sizes[(left_value) as usize]) + value_sizes[(right_value) as usize]);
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
                                                                        if (value_kinds[(left_value) as usize] == 6) {
                                                                            ir_error = 10;
                                                                        }
                                                                        else {
                                                                            if (value_kinds[(left_value) as usize] != 5) {
                                                                                language_error = 3;
                                                                            }
                                                                            else {
                                                                                result = value_first[(left_value) as usize];
                                                                                if (opcode == 16) {
                                                                                    result = value_second[(left_value) as usize];
                                                                                }
                                                                                push_result = 1;
                                                                            }
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (opcode == 17) {
                                                                            stack_count -= 1;
                                                                            if (value_kinds[(left_value) as usize] == 6) {
                                                                                ir_error = 10;
                                                                            }
                                                                            else {
                                                                                if (heap_count == 32) {
                                                                                    language_error = 4;
                                                                                }
                                                                                else {
                                                                                    heap_values[(heap_count) as usize] = left_value;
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
                                                                                if (value_kinds[(left_value) as usize] == 6) {
                                                                                    ir_error = 10;
                                                                                }
                                                                                else {
                                                                                    if (value_kinds[(left_value) as usize] != 4) {
                                                                                        language_error = 3;
                                                                                    }
                                                                                    else {
                                                                                        result = heap_values[(value_first[(left_value) as usize]) as usize];
                                                                                        push_result = 1;
                                                                                    }
                                                                                }
                                                                            }
                                                                            else {
                                                                                if (opcode == 19) {
                                                                                    stack_count -= 2;
                                                                                    if ((value_kinds[(left_value) as usize] == 6) || (value_kinds[(right_value) as usize] == 6)) {
                                                                                        ir_error = 10;
                                                                                    }
                                                                                    else {
                                                                                        if (value_kinds[(left_value) as usize] != 4) {
                                                                                            language_error = 3;
                                                                                        }
                                                                                        else {
                                                                                            heap_values[(value_first[(left_value) as usize]) as usize] = right_value;
                                                                                            result = 0;
                                                                                            push_result = 1;
                                                                                        }
                                                                                    }
                                                                                }
                                                                                else {
                                                                                    if (opcode == 20) {
                                                                                        stack_count -= 1;
                                                                                        if (value_kinds[(left_value) as usize] == 6) {
                                                                                            ir_error = 10;
                                                                                        }
                                                                                        else {
                                                                                            if (value_kinds[(left_value) as usize] != 1) {
                                                                                                language_error = 3;
                                                                                            }
                                                                                            else {
                                                                                                if (value_first[(left_value) as usize] == 0) {
                                                                                                    frame_pcs[(frame_index) as usize] = operand;
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                    else {
                                                                                        if (opcode == 21) {
                                                                                            frame_pcs[(frame_index) as usize] = operand;
                                                                                        }
                                                                                        else {
                                                                                            if (opcode == 22) {
                                                                                                stack_count -= 1;
                                                                                            }
                                                                                            else {
                                                                                                if (opcode == 23) {
                                                                                                    if (value_kinds[(left_value) as usize] == 6) {
                                                                                                        ir_error = 10;
                                                                                                    }
                                                                                                    else {
                                                                                                        if (trace_count >= 300) {
                                                                                                            ir_error = 11;
                                                                                                        }
                                                                                                        else {
                                                                                                            trace_values[(trace_count) as usize] = left_value;
                                                                                                            trace_count += 1;
                                                                                                        }
                                                                                                    }
                                                                                                }
                                                                                                else {
                                                                                                    if ((opcode >= 24) && (opcode <= 28)) {
                                                                                                        stack_count -= 2;
                                                                                                        if ((value_kinds[(left_value) as usize] == 6) || (value_kinds[(right_value) as usize] == 6)) {
                                                                                                            ir_error = 10;
                                                                                                        }
                                                                                                        else {
                                                                                                            if ((value_kinds[(left_value) as usize] != 0) || (value_kinds[(right_value) as usize] != 0)) {
                                                                                                                language_error = 3;
                                                                                                            }
                                                                                                            else {
                                                                                                                a = value_first[(left_value) as usize];
                                                                                                                b = value_first[(right_value) as usize];
                                                                                                                new_kind = 0;
                                                                                                                if (opcode == 24) {
                                                                                                                    new_first = ((-1000)).max((1000).min((a + b)));
                                                                                                                }
                                                                                                                else {
                                                                                                                    if (opcode == 25) {
                                                                                                                        new_first = ((-1000)).max((1000).min((a - b)));
                                                                                                                    }
                                                                                                                    else {
                                                                                                                        if (opcode == 26) {
                                                                                                                            new_first = ((-1000)).max((1000).min((a * b)));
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
                                                                                                            if (value_kinds[(left_value) as usize] == 6) {
                                                                                                                ir_error = 10;
                                                                                                            }
                                                                                                            else {
                                                                                                                if (value_kinds[(left_value) as usize] != 1) {
                                                                                                                    language_error = 3;
                                                                                                                }
                                                                                                                else {
                                                                                                                    new_kind = 1;
                                                                                                                    new_first = (1 - value_first[(left_value) as usize]);
                                                                                                                    push_result = 1;
                                                                                                                }
                                                                                                            }
                                                                                                        }
                                                                                                        else {
                                                                                                            if (opcode == 30) {
                                                                                                                if (stack_count != (frame_bases[(frame_index) as usize] + 1)) {
                                                                                                                    ir_error = 9;
                                                                                                                }
                                                                                                                else {
                                                                                                                    if (value_kinds[(left_value) as usize] == 6) {
                                                                                                                        ir_error = 10;
                                                                                                                    }
                                                                                                                    else {
                                                                                                                        result = left_value;
                                                                                                                        stack_count -= 1;
                                                                                                                        local_value_count = frame_locals[(frame_index) as usize];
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
                                                                                                                        value_kinds[(value_count) as usize] = 6;
                                                                                                                        value_first[(value_count) as usize] = (-1);
                                                                                                                        value_sizes[(value_count) as usize] = 1;
                                                                                                                        local_values[((frame_locals[(frame_index) as usize] + operand)) as usize] = value_count;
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
                                value_kinds[(value_count) as usize] = new_kind;
                                value_first[(value_count) as usize] = new_first;
                                value_second[(value_count) as usize] = new_second;
                                value_sizes[(value_count) as usize] = new_size;
                                value_environments[(value_count) as usize] = new_environment;
                                result = value_count;
                                value_count += 1;
                            }
                        }
                        if ((push_result == 1) && (ir_error == 0)) {
                            if (stack_count >= 4096) {
                                ir_error = 11;
                            }
                            else {
                                stack_values[(stack_count) as usize] = result;
                                stack_count += 1;
                            }
                        }
                    }
                }
            }
        }
    }
    if (ir_error != 0) {
        output.push(("IR_ERROR").to_string());
        if (ir_error == 3) {
            output.push(("HEADER").to_string());
        }
        else {
            if (ir_error == 4) {
                output.push(("LENGTH").to_string());
            }
            else {
                if (ir_error == 5) {
                    output.push(("BINDER").to_string());
                }
                else {
                    if (ir_error == 6) {
                        output.push(("FUNCTION").to_string());
                    }
                    else {
                        if (ir_error == 7) {
                            output.push(("OPCODE").to_string());
                        }
                        else {
                            if (ir_error == 8) {
                                output.push(("OPERAND").to_string());
                            }
                            else {
                                if (ir_error == 9) {
                                    output.push(("STACK").to_string());
                                }
                                else {
                                    if (ir_error == 10) {
                                        output.push(("STORAGE").to_string());
                                    }
                                    else {
                                        if (ir_error == 11) {
                                            output.push(("RESOURCE").to_string());
                                        }
                                        else {
                                            output.push(("GUARD").to_string());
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
    output.push(("IR").to_string());
    for token_index in 0..input_count {
        output.push((tokens[(token_index) as usize]).to_string());
    }
    output.push(("RUN").to_string());
    if (language_error == 0) {
        output.push(("OK").to_string());
    }
    else {
        output.push(("ERROR").to_string());
        if (language_error == 1) {
            output.push(("FUEL").to_string());
        }
        else {
            if (language_error == 2) {
                output.push(("UNBOUND").to_string());
            }
            else {
                if (language_error == 3) {
                    output.push(("TYPE").to_string());
                }
                else {
                    if (language_error == 4) {
                        output.push(("HEAP").to_string());
                    }
                    else {
                        output.push(("VALUE").to_string());
                    }
                }
            }
        }
    }
    print_count = 0;
    if (language_error == 0) {
        print_stack[(0) as usize] = result;
        print_count = 1;
    }
    section = 0;
    trace_index = 0;
    heap_index = 0;
    while (section < 3) {
        while (print_count > 0) {
            print_count -= 1;
            print_value = print_stack[(print_count) as usize];
            print_kind = value_kinds[(print_value) as usize];
            if (print_kind == 0) {
                output.push(("I").to_string());
                output.push((value_first[(print_value) as usize]).to_string());
            }
            else {
                if (print_kind == 1) {
                    output.push(("B").to_string());
                    output.push((value_first[(print_value) as usize]).to_string());
                }
                else {
                    if (print_kind == 2) {
                        output.push(("U").to_string());
                    }
                    else {
                        if (print_kind == 3) {
                            output.push(("C").to_string());
                            output.push((function_sources[(value_first[(print_value) as usize]) as usize]).to_string());
                        }
                        else {
                            if (print_kind == 4) {
                                output.push(("R").to_string());
                                output.push((value_first[(print_value) as usize]).to_string());
                            }
                            else {
                                output.push(("P").to_string());
                                print_stack[(print_count) as usize] = value_second[(print_value) as usize];
                                print_count += 1;
                                print_stack[(print_count) as usize] = value_first[(print_value) as usize];
                                print_count += 1;
                            }
                        }
                    }
                }
            }
        }
        if (section == 0) {
            output.push(("F").to_string());
            output.push((fuel).to_string());
            output.push(("T").to_string());
            output.push((trace_count).to_string());
            section = 1;
        }
        else {
            if (section == 1) {
                if (trace_index < trace_count) {
                    print_stack[(0) as usize] = trace_values[(trace_index) as usize];
                    print_count = 1;
                    trace_index += 1;
                }
                else {
                    output.push(("H").to_string());
                    output.push((heap_count).to_string());
                    section = 2;
                }
            }
            else {
                if (heap_index < heap_count) {
                    output.push((heap_index).to_string());
                    print_stack[(0) as usize] = heap_values[(heap_index) as usize];
                    print_count = 1;
                    heap_index += 1;
                }
                else {
                    section = 3;
                }
            }
        }
    }
    output.join(" ")
}
