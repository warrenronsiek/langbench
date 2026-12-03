export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let binding = 0;
    let binding_count = 0;
    let environment = 0;
    let error = 0;
    let finished = 0;
    let frame_count = 0;
    let frame_index = 0;
    let fuel = 0;
    let heap_count = 0;
    let heap_index = 0;
    let kind = 0;
    let lambda_node = 0;
    let left_number = 0;
    let left_value = 0;
    let local_environment = 0;
    let new_environment = 0;
    let new_first = 0;
    let new_kind = 0;
    let new_second = 0;
    let new_size = 0;
    let next_environment = 0;
    let next_node = 0;
    let node_count = 0;
    let node_index = 0;
    let payload = 0;
    let pending = 0;
    let phase = 0;
    let print_count = 0;
    let print_kind = 0;
    let print_value = 0;
    let result = 0;
    let right_number = 0;
    let right_value = 0;
    let section = 0;
    let trace_count = 0;
    let trace_index = 0;
    let value_count = 0;
    const node_kinds = Array(48).fill(0);
    const node_payloads = Array(48).fill(0);
    const node_left = Array(48).fill(0);
    const node_right = Array(48).fill(0);
    const node_extra = Array(48).fill(0);
    const value_kinds = Array(1024).fill(0);
    const value_first = Array(1024).fill(0);
    const value_second = Array(1024).fill(0);
    const value_environments = Array(1024).fill(0);
    const value_sizes = Array(1024).fill(0);
    const binding_names = Array(1024).fill(0);
    const binding_values = Array(1024).fill(0);
    const binding_parents = Array(1024).fill(0);
    const heap_values = Array(32).fill(0);
    const trace_values = Array(300).fill(0);
    const frame_nodes = Array(512).fill(0);
    const frame_environments = Array(512).fill(0);
    const frame_phases = Array(512).fill(0);
    const frame_saved_values = Array(512).fill(0);
    const frame_local_environments = Array(512).fill(0);
    const print_stack = Array(64).fill(0);
    node_count = tokens[0];
    fuel = tokens[1];
    for (node_index = 0; node_index < node_count; node_index++) {
        node_kinds[node_index] = tokens[(2 + (5 * node_index))];
        node_payloads[node_index] = tokens[(3 + (5 * node_index))];
        node_left[node_index] = tokens[(4 + (5 * node_index))];
        node_right[node_index] = tokens[(5 + (5 * node_index))];
        node_extra[node_index] = tokens[(6 + (5 * node_index))];
    }
    value_kinds[0] = 2;
    value_sizes[0] = 1;
    value_count = 1;
    binding_count = 0;
    heap_count = 0;
    trace_count = 0;
    frame_nodes[0] = (node_count - 1);
    frame_environments[0] = (-1);
    frame_count = 1;
    result = 0;
    error = 0;
    while ((frame_count > 0) && (error == 0)) {
        frame_index = (frame_count - 1);
        node_index = frame_nodes[frame_index];
        kind = node_kinds[node_index];
        payload = node_payloads[node_index];
        environment = frame_environments[frame_index];
        phase = frame_phases[frame_index];
        finished = 0;
        pending = 0;
        next_node = 0;
        next_environment = environment;
        new_kind = (-1);
        new_first = 0;
        new_second = 0;
        new_environment = (-1);
        new_size = 1;
        if (phase == 0) {
            if (fuel == 0) {
                error = 1;
            }
            else {
                fuel -= 1;
                if ((kind == 0) || (kind == 1)) {
                    new_kind = kind;
                    new_first = payload;
                    finished = 1;
                }
                else {
                    if (kind == 2) {
                        result = 0;
                        finished = 1;
                    }
                    else {
                        if (kind == 3) {
                            binding = environment;
                            while ((binding >= 0) && (binding_names[binding] != payload)) {
                                binding = binding_parents[binding];
                            }
                            if (binding < 0) {
                                error = 2;
                            }
                            else {
                                result = binding_values[binding];
                            }
                            finished = 1;
                        }
                        else {
                            if (kind == 4) {
                                new_kind = 3;
                                new_first = node_index;
                                new_environment = environment;
                                finished = 1;
                            }
                            else {
                                frame_phases[frame_index] = 1;
                                next_node = node_left[node_index];
                                pending = 1;
                                if (kind == 8) {
                                    binding_names[binding_count] = (payload % 8);
                                    binding_values[binding_count] = 0;
                                    binding_parents[binding_count] = environment;
                                    binding_count += 1;
                                    binding_names[binding_count] = Math.trunc(payload / 8);
                                    binding_values[binding_count] = 0;
                                    binding_parents[binding_count] = (binding_count - 1);
                                    binding_count += 1;
                                    next_environment = (binding_count - 1);
                                    frame_local_environments[frame_index] = next_environment;
                                }
                            }
                        }
                    }
                }
            }
        }
        else {
            if (phase == 1) {
                frame_phases[frame_index] = 2;
                if (kind == 6) {
                    binding_names[binding_count] = payload;
                    binding_values[binding_count] = result;
                    binding_parents[binding_count] = environment;
                    next_environment = binding_count;
                    binding_count += 1;
                    next_node = node_right[node_index];
                    pending = 1;
                }
                else {
                    if (kind == 7) {
                        binding = environment;
                        while ((binding >= 0) && (binding_names[binding] != payload)) {
                            binding = binding_parents[binding];
                        }
                        if (binding < 0) {
                            error = 2;
                        }
                        else {
                            binding_values[binding] = result;
                            result = 0;
                        }
                        finished = 1;
                    }
                    else {
                        if (kind == 8) {
                            local_environment = frame_local_environments[frame_index];
                            binding_values[(local_environment - 1)] = result;
                            next_environment = local_environment;
                            next_node = node_right[node_index];
                            pending = 1;
                        }
                        else {
                            if ((kind == 10) || (kind == 11)) {
                                if (value_kinds[result] != 5) {
                                    error = 3;
                                }
                                else {
                                    if (kind == 10) {
                                        result = value_first[result];
                                    }
                                    else {
                                        result = value_second[result];
                                    }
                                }
                                finished = 1;
                            }
                            else {
                                if (kind == 12) {
                                    if (heap_count == 32) {
                                        error = 4;
                                    }
                                    else {
                                        heap_values[heap_count] = result;
                                        new_kind = 4;
                                        new_first = heap_count;
                                        heap_count += 1;
                                    }
                                    finished = 1;
                                }
                                else {
                                    if (kind == 13) {
                                        if (value_kinds[result] != 4) {
                                            error = 3;
                                        }
                                        else {
                                            result = heap_values[value_first[result]];
                                        }
                                        finished = 1;
                                    }
                                    else {
                                        if (kind == 15) {
                                            if (value_kinds[result] != 1) {
                                                error = 3;
                                            }
                                            else {
                                                next_node = node_extra[node_index];
                                                if (value_first[result] == 1) {
                                                    next_node = node_right[node_index];
                                                }
                                                pending = 1;
                                            }
                                        }
                                        else {
                                            if (kind == 17) {
                                                trace_values[trace_count] = result;
                                                trace_count += 1;
                                                finished = 1;
                                            }
                                            else {
                                                if (kind == 23) {
                                                    if (value_kinds[result] != 1) {
                                                        error = 3;
                                                    }
                                                    else {
                                                        new_kind = 1;
                                                        new_first = (1 - value_first[result]);
                                                    }
                                                    finished = 1;
                                                }
                                                else {
                                                    frame_saved_values[frame_index] = result;
                                                    next_node = node_right[node_index];
                                                    pending = 1;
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
            else {
                if (phase == 2) {
                    frame_phases[frame_index] = 3;
                    left_value = frame_saved_values[frame_index];
                    right_value = result;
                    if ((kind == 6) || (kind == 15) || (kind == 16)) {
                        finished = 1;
                    }
                    else {
                        if (kind == 8) {
                            local_environment = frame_local_environments[frame_index];
                            binding_values[local_environment] = result;
                            next_environment = local_environment;
                            next_node = node_extra[node_index];
                            pending = 1;
                        }
                        else {
                            if (kind == 5) {
                                if (value_kinds[left_value] != 3) {
                                    error = 3;
                                }
                                else {
                                    lambda_node = value_first[left_value];
                                    binding_names[binding_count] = node_payloads[lambda_node];
                                    binding_values[binding_count] = right_value;
                                    binding_parents[binding_count] = value_environments[left_value];
                                    next_environment = binding_count;
                                    binding_count += 1;
                                    next_node = node_left[lambda_node];
                                    pending = 1;
                                }
                            }
                            else {
                                if (kind == 9) {
                                    new_size = ((1 + value_sizes[left_value]) + value_sizes[right_value]);
                                    if (new_size > 63) {
                                        error = 5;
                                    }
                                    else {
                                        new_kind = 5;
                                        new_first = left_value;
                                        new_second = right_value;
                                    }
                                    finished = 1;
                                }
                                else {
                                    if (kind == 14) {
                                        if (value_kinds[left_value] != 4) {
                                            error = 3;
                                        }
                                        else {
                                            heap_values[value_first[left_value]] = right_value;
                                            result = 0;
                                        }
                                        finished = 1;
                                    }
                                    else {
                                        if ((value_kinds[left_value] != 0) || (value_kinds[right_value] != 0)) {
                                            error = 3;
                                        }
                                        else {
                                            left_number = value_first[left_value];
                                            right_number = value_first[right_value];
                                            new_kind = 0;
                                            if (kind == 18) {
                                                new_first = Math.max((-1000), Math.min(1000, (left_number + right_number)));
                                            }
                                            else {
                                                if (kind == 19) {
                                                    new_first = Math.max((-1000), Math.min(1000, (left_number - right_number)));
                                                }
                                                else {
                                                    if (kind == 20) {
                                                        new_first = Math.max((-1000), Math.min(1000, (left_number * right_number)));
                                                    }
                                                    else {
                                                        if (kind == 21) {
                                                            new_kind = 1;
                                                            if (left_number < right_number) {
                                                                new_first = 1;
                                                            }
                                                        }
                                                        else {
                                                            if (kind == 22) {
                                                                new_kind = 1;
                                                                if (left_number == right_number) {
                                                                    new_first = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                        finished = 1;
                                    }
                                }
                            }
                        }
                    }
                }
                else {
                    finished = 1;
                }
            }
        }
        if (new_kind >= 0) {
            value_kinds[value_count] = new_kind;
            value_first[value_count] = new_first;
            value_second[value_count] = new_second;
            value_environments[value_count] = new_environment;
            value_sizes[value_count] = new_size;
            result = value_count;
            value_count += 1;
        }
        if (finished == 1) {
            frame_count -= 1;
        }
        if ((pending == 1) && (error == 0)) {
            frame_nodes[frame_count] = next_node;
            frame_environments[frame_count] = next_environment;
            frame_phases[frame_count] = 0;
            frame_saved_values[frame_count] = 0;
            frame_local_environments[frame_count] = 0;
            frame_count += 1;
        }
    }
    if (error == 0) {
        output.push(String("OK"));
    }
    else {
        output.push(String("ERROR"));
        if (error == 1) {
            output.push(String("FUEL"));
        }
        else {
            if (error == 2) {
                output.push(String("UNBOUND"));
            }
            else {
                if (error == 3) {
                    output.push(String("TYPE"));
                }
                else {
                    if (error == 4) {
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
    if (error == 0) {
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
                            output.push(String(value_first[print_value]));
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

export function compile_program(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let ancestor = 0;
    let binding = 0;
    let binding_count = 0;
    let child = 0;
    let code_count = 0;
    let created_function = 0;
    let descendant = 0;
    let finished = 0;
    let frame = 0;
    let frame_count = 0;
    let fuel = 0;
    let function_count = 0;
    let function_index = 0;
    let instruction = 0;
    let kind = 0;
    let node = 0;
    let node_count = 0;
    let operation = 0;
    let owner = 0;
    let phase = 0;
    let root_node = 0;
    const node_kind = Array(48).fill(0);
    const node_name = Array(48).fill(0);
    const node_left = Array(48).fill(0);
    const node_right = Array(48).fill(0);
    const node_extra = Array(48).fill(0);
    const node_parent = Array(48).fill(0);
    const node_owner = Array(48).fill(0);
    const node_function = Array(48).fill(0);
    const node_binding = Array(48).fill(0);
    const binding_exists = Array(144).fill(0);
    const binding_owner = Array(144).fill(0);
    const binding_assigned = Array(144).fill(0);
    const binding_captured = Array(144).fill(0);
    const binding_boxed = Array(144).fill(0);
    const function_source = Array(49).fill(0);
    const function_parent = Array(49).fill(0);
    const function_parameter = Array(49).fill(0);
    const function_locals = Array(49).fill(0);
    const function_captures = Array(49).fill(0);
    const function_start = Array(49).fill(0);
    const function_length = Array(49).fill(0);
    const local_slot = Array(7056).fill(0);
    const capture_slot = Array(7056).fill(0);
    const capture_flag = Array(7056).fill(0);
    const code_op = Array(1024).fill(0);
    const code_arg = Array(1024).fill(0);
    const frame_node = Array(64).fill(0);
    const frame_phase = Array(64).fill(0);
    const frame_jump = Array(64).fill(0);
    const frame_end_jump = Array(64).fill(0);
    node_count = tokens[0];
    fuel = tokens[1];
    for (node = 0; node < node_count; node++) {
        node_kind[node] = tokens[(2 + (5 * node))];
        node_name[node] = tokens[(3 + (5 * node))];
        node_left[node] = tokens[(4 + (5 * node))];
        node_right[node] = tokens[(5 + (5 * node))];
        node_extra[node] = tokens[(6 + (5 * node))];
        node_parent[node] = (-1);
        node_function[node] = (-1);
        node_binding[node] = (-1);
    }
    for (node = 0; node < node_count; node++) {
        if (node_left[node] >= 0) {
            node_parent[node_left[node]] = node;
        }
        if (node_right[node] >= 0) {
            node_parent[node_right[node]] = node;
        }
        if (node_extra[node] >= 0) {
            node_parent[node_extra[node]] = node;
        }
    }
    function_count = 1;
    function_source[0] = (-1);
    function_parameter[0] = (-1);
    function_parent[0] = (-1);
    for (node = 0; node < node_count; node++) {
        if (node_kind[node] == 4) {
            node_function[node] = function_count;
            function_source[function_count] = node;
            function_parameter[function_count] = (3 * node);
            function_count += 1;
        }
    }
    for (node = 0; node < node_count; node++) {
        ancestor = node_parent[node];
        owner = 0;
        while (ancestor >= 0) {
            if (node_kind[ancestor] == 4) {
                owner = node_function[ancestor];
                break;
            }
            ancestor = node_parent[ancestor];
        }
        node_owner[node] = owner;
        if (node_kind[node] == 4) {
            binding = (3 * node);
            binding_exists[binding] = 1;
            binding_owner[binding] = node_function[node];
            function_parent[node_function[node]] = owner;
        }
        else {
            if (node_kind[node] == 6) {
                binding = (3 * node);
                binding_exists[binding] = 1;
                binding_owner[binding] = owner;
            }
            else {
                if (node_kind[node] == 8) {
                    binding = ((3 * node) + 1);
                    binding_exists[binding] = 1;
                    binding_exists[(binding + 1)] = 1;
                    binding_owner[binding] = owner;
                    binding_owner[(binding + 1)] = owner;
                    binding_boxed[binding] = 1;
                    binding_boxed[(binding + 1)] = 1;
                }
            }
        }
    }
    for (node = 0; node < node_count; node++) {
        if ((node_kind[node] != 3) && (node_kind[node] != 7)) {
            continue;
        }
        descendant = node;
        ancestor = node_parent[node];
        binding = (-1);
        while ((ancestor >= 0) && (binding == (-1))) {
            if (node_kind[ancestor] == 4) {
                if (node_name[ancestor] == node_name[node]) {
                    binding = (3 * ancestor);
                }
            }
            else {
                if (node_kind[ancestor] == 6) {
                    if ((descendant == node_right[ancestor]) && (node_name[ancestor] == node_name[node])) {
                        binding = (3 * ancestor);
                    }
                }
                else {
                    if (node_kind[ancestor] == 8) {
                        if ((node_name[ancestor] % 8) == node_name[node]) {
                            binding = ((3 * ancestor) + 1);
                        }
                        else {
                            if (Math.trunc(node_name[ancestor] / 8) == node_name[node]) {
                                binding = ((3 * ancestor) + 2);
                            }
                        }
                    }
                }
            }
            descendant = ancestor;
            ancestor = node_parent[ancestor];
        }
        node_binding[node] = binding;
        if (binding >= 0) {
            if (node_kind[node] == 7) {
                binding_assigned[binding] = 1;
            }
            owner = node_owner[node];
            while (owner != binding_owner[binding]) {
                capture_flag[((owner * 144) + binding)] = 1;
                binding_captured[binding] = 1;
                owner = function_parent[owner];
            }
        }
    }
    binding_count = 0;
    for (binding = 0; binding < 144; binding++) {
        if (binding_exists[binding] == 1) {
            binding_count += 1;
            if ((binding_assigned[binding] == 1) && (binding_captured[binding] == 1)) {
                binding_boxed[binding] = 1;
            }
        }
    }
    for (function_index = 0; function_index < function_count; function_index++) {
        for (binding = 0; binding < 144; binding++) {
            if ((binding_exists[binding] == 1) && (binding_owner[binding] == function_index)) {
                local_slot[((function_index * 144) + binding)] = function_locals[function_index];
                function_locals[function_index] += 1;
            }
            if (capture_flag[((function_index * 144) + binding)] == 1) {
                capture_slot[((function_index * 144) + binding)] = function_captures[function_index];
                function_captures[function_index] += 1;
            }
        }
    }
    code_count = 0;
    for (function_index = 0; function_index < function_count; function_index++) {
        function_start[function_index] = code_count;
        root_node = (node_count - 1);
        if (function_index > 0) {
            root_node = node_left[function_source[function_index]];
        }
        frame_count = 1;
        frame_node[0] = root_node;
        frame_phase[0] = 0;
        while (frame_count > 0) {
            frame = (frame_count - 1);
            node = frame_node[frame];
            kind = node_kind[node];
            phase = frame_phase[frame];
            child = (-1);
            finished = 0;
            if (phase == 0) {
                code_op[code_count] = 0;
                code_arg[code_count] = node;
                code_count += 1;
                if ((kind == 0) || (kind == 1) || (kind == 2)) {
                    code_op[code_count] = (kind + 1);
                    code_arg[code_count] = node_name[node];
                    code_count += 1;
                    finished = 1;
                }
                else {
                    if (kind == 3) {
                        binding = node_binding[node];
                        if (binding == (-1)) {
                            code_op[code_count] = 11;
                            code_arg[code_count] = 0;
                            code_count += 1;
                        }
                        else {
                            code_op[code_count] = 4;
                            code_arg[code_count] = local_slot[((function_index * 144) + binding)];
                            if (binding_owner[binding] != function_index) {
                                code_op[code_count] = 5;
                                code_arg[code_count] = capture_slot[((function_index * 144) + binding)];
                            }
                            code_count += 1;
                            if (binding_boxed[binding] == 1) {
                                code_op[code_count] = 6;
                                code_arg[code_count] = 0;
                                code_count += 1;
                            }
                        }
                        finished = 1;
                    }
                    else {
                        if (kind == 4) {
                            created_function = node_function[node];
                            for (binding = 0; binding < 144; binding++) {
                                if (capture_flag[((created_function * 144) + binding)] == 1) {
                                    code_op[code_count] = 4;
                                    code_arg[code_count] = local_slot[((function_index * 144) + binding)];
                                    if (binding_owner[binding] != function_index) {
                                        code_op[code_count] = 5;
                                        code_arg[code_count] = capture_slot[((function_index * 144) + binding)];
                                    }
                                    code_count += 1;
                                }
                            }
                            code_op[code_count] = 12;
                            code_arg[code_count] = created_function;
                            code_count += 1;
                            finished = 1;
                        }
                        else {
                            frame_phase[frame] = 1;
                            child = node_left[node];
                            if (kind == 8) {
                                binding = ((3 * node) + 1);
                                code_op[code_count] = 31;
                                code_arg[code_count] = local_slot[((function_index * 144) + binding)];
                                code_count += 1;
                                code_op[code_count] = 31;
                                code_arg[code_count] = local_slot[(((function_index * 144) + binding) + 1)];
                                code_count += 1;
                            }
                        }
                    }
                }
            }
            else {
                if (phase == 1) {
                    if (kind == 6) {
                        binding = (3 * node);
                        if (binding_boxed[binding] == 1) {
                            code_op[code_count] = 7;
                            code_arg[code_count] = 0;
                            code_count += 1;
                        }
                        code_op[code_count] = 8;
                        code_arg[code_count] = local_slot[((function_index * 144) + binding)];
                        code_count += 1;
                        frame_phase[frame] = 2;
                        child = node_right[node];
                    }
                    else {
                        if (kind == 7) {
                            binding = node_binding[node];
                            if (binding == (-1)) {
                                code_op[code_count] = 11;
                                code_arg[code_count] = 0;
                                code_count += 1;
                            }
                            else {
                                code_op[code_count] = 8;
                                code_arg[code_count] = local_slot[((function_index * 144) + binding)];
                                if (binding_boxed[binding] == 1) {
                                    if (binding_owner[binding] == function_index) {
                                        code_op[code_count] = 9;
                                    }
                                    else {
                                        code_op[code_count] = 10;
                                        code_arg[code_count] = capture_slot[((function_index * 144) + binding)];
                                    }
                                }
                                code_count += 1;
                                code_op[code_count] = 3;
                                code_arg[code_count] = 0;
                                code_count += 1;
                            }
                            finished = 1;
                        }
                        else {
                            if (kind == 8) {
                                code_op[code_count] = 9;
                                code_arg[code_count] = local_slot[(((function_index * 144) + (3 * node)) + 1)];
                                code_count += 1;
                                frame_phase[frame] = 2;
                                child = node_right[node];
                            }
                            else {
                                if (kind == 15) {
                                    frame_jump[frame] = code_count;
                                    code_op[code_count] = 20;
                                    code_arg[code_count] = 0;
                                    code_count += 1;
                                    frame_phase[frame] = 2;
                                    child = node_right[node];
                                }
                                else {
                                    if (kind == 16) {
                                        code_op[code_count] = 22;
                                        code_arg[code_count] = 0;
                                        code_count += 1;
                                        frame_phase[frame] = 2;
                                        child = node_right[node];
                                    }
                                    else {
                                        if ((kind == 5) || (kind == 9) || (kind == 14) || ((kind >= 18) && (kind <= 22))) {
                                            frame_phase[frame] = 2;
                                            child = node_right[node];
                                        }
                                        else {
                                            operation = 15;
                                            if (kind == 11) {
                                                operation = 16;
                                            }
                                            else {
                                                if (kind == 12) {
                                                    operation = 17;
                                                }
                                                else {
                                                    if (kind == 13) {
                                                        operation = 18;
                                                    }
                                                    else {
                                                        if (kind == 17) {
                                                            operation = 23;
                                                        }
                                                        else {
                                                            if (kind == 23) {
                                                                operation = 29;
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            code_op[code_count] = operation;
                                            code_arg[code_count] = 0;
                                            code_count += 1;
                                            finished = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                else {
                    if (phase == 2) {
                        if ((kind == 6) || (kind == 16)) {
                            finished = 1;
                        }
                        else {
                            if (kind == 8) {
                                code_op[code_count] = 9;
                                code_arg[code_count] = local_slot[(((function_index * 144) + (3 * node)) + 2)];
                                code_count += 1;
                                frame_phase[frame] = 3;
                                child = node_extra[node];
                            }
                            else {
                                if (kind == 15) {
                                    frame_end_jump[frame] = code_count;
                                    code_op[code_count] = 21;
                                    code_arg[code_count] = 0;
                                    code_count += 1;
                                    code_arg[frame_jump[frame]] = (code_count - function_start[function_index]);
                                    frame_phase[frame] = 3;
                                    child = node_extra[node];
                                }
                                else {
                                    operation = 13;
                                    if (kind == 9) {
                                        operation = 14;
                                    }
                                    else {
                                        if (kind == 14) {
                                            operation = 19;
                                        }
                                        else {
                                            if ((kind >= 18) && (kind <= 22)) {
                                                operation = (kind + 6);
                                            }
                                        }
                                    }
                                    code_op[code_count] = operation;
                                    code_arg[code_count] = 0;
                                    code_count += 1;
                                    finished = 1;
                                }
                            }
                        }
                    }
                    else {
                        if (kind == 15) {
                            code_arg[frame_end_jump[frame]] = (code_count - function_start[function_index]);
                        }
                        finished = 1;
                    }
                }
            }
            if (finished == 1) {
                frame_count -= 1;
            }
            else {
                if (child >= 0) {
                    frame_node[frame_count] = child;
                    frame_phase[frame_count] = 0;
                    frame_count += 1;
                }
            }
        }
        code_op[code_count] = 30;
        code_arg[code_count] = 0;
        code_count += 1;
        function_length[function_index] = (code_count - function_start[function_index]);
    }
    output.push(String(1));
    output.push(String(node_count));
    output.push(String(fuel));
    output.push(String(binding_count));
    output.push(String(function_count));
    for (binding = 0; binding < 144; binding++) {
        if (binding_exists[binding] == 1) {
            output.push(String(binding));
            output.push(String(binding_owner[binding]));
            output.push(String(binding_boxed[binding]));
        }
    }
    for (function_index = 0; function_index < function_count; function_index++) {
        output.push(String(function_source[function_index]));
        output.push(String(function_parameter[function_index]));
        output.push(String(function_locals[function_index]));
        for (binding = 0; binding < 144; binding++) {
            if ((binding_exists[binding] == 1) && (binding_owner[binding] == function_index)) {
                output.push(String(binding));
            }
        }
        output.push(String(function_captures[function_index]));
        for (binding = 0; binding < 144; binding++) {
            if (capture_flag[((function_index * 144) + binding)] == 1) {
                output.push(String(binding));
            }
        }
        output.push(String(function_length[function_index]));
        for (instruction = 0; instruction < function_length[function_index]; instruction++) {
            output.push(String(code_op[(function_start[function_index] + instruction)]));
            output.push(String(code_arg[(function_start[function_index] + instruction)]));
        }
    }
    return output.join(" ");
}
