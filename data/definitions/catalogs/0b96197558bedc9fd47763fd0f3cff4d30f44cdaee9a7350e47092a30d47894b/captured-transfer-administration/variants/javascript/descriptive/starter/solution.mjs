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

export function compile_control(line) {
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
    const node_kind = new Float64Array(48);
    const node_name = new Float64Array(48);
    const node_left = new Float64Array(48);
    const node_right = new Float64Array(48);
    const node_extra = new Float64Array(48);
    const node_parent = new Float64Array(48);
    const node_owner = new Float64Array(48);
    const node_function = new Float64Array(48);
    const node_binding = new Float64Array(48);
    const binding_exists = new Float64Array(144);
    const binding_owner = new Float64Array(144);
    const binding_assigned = new Float64Array(144);
    const binding_captured = new Float64Array(144);
    const binding_boxed = new Float64Array(144);
    const function_source = new Float64Array(49);
    const function_parent = new Float64Array(49);
    const function_parameter = new Float64Array(49);
    const function_locals = new Float64Array(49);
    const function_captures = new Float64Array(49);
    const function_start = new Float64Array(49);
    const function_length = new Float64Array(49);
    const local_slot = new Float64Array(7056);
    const capture_slot = new Float64Array(7056);
    const capture_flag = new Float64Array(7056);
    const code_op = new Float64Array(1024);
    const code_arg = new Float64Array(1024);
    const frame_node = new Float64Array(64);
    const frame_phase = new Float64Array(64);
    const frame_jump = new Float64Array(64);
    const frame_end_jump = new Float64Array(64);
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
        else if (node_kind[node] == 6) {
            binding = (3 * node);
            binding_exists[binding] = 1;
            binding_owner[binding] = owner;
        }
        else if (node_kind[node] == 8) {
            binding = ((3 * node) + 1);
            binding_exists[binding] = 1;
            binding_exists[(binding + 1)] = 1;
            binding_owner[binding] = owner;
            binding_owner[(binding + 1)] = owner;
            binding_boxed[binding] = 1;
            binding_boxed[(binding + 1)] = 1;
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
            else if (node_kind[ancestor] == 6) {
                if ((descendant == node_right[ancestor]) && (node_name[ancestor] == node_name[node])) {
                    binding = (3 * ancestor);
                }
            }
            else if (node_kind[ancestor] == 8) {
                if ((node_name[ancestor] % 8) == node_name[node]) {
                    binding = ((3 * ancestor) + 1);
                }
                else if (Math.trunc(node_name[ancestor] / 8) == node_name[node]) {
                    binding = ((3 * ancestor) + 2);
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
            if (binding_assigned[binding] == 1) {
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
                if (kind == 26) {
                    code_op[code_count] = 34;
                    code_arg[code_count] = node_name[node];
                    code_count += 1;
                    finished = 1;
                }
                else if ((kind == 0) || (kind == 1) || (kind == 2)) {
                    code_op[code_count] = (kind + 1);
                    code_arg[code_count] = node_name[node];
                    code_count += 1;
                    finished = 1;
                }
                else if (kind == 3) {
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
                else if (kind == 4) {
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
            else if (phase == 1) {
                if (kind == 6) {
                    code_op[code_count] = 35;
                    code_arg[code_count] = 0;
                    code_count += 1;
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
                else if (kind == 7) {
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
                else if (kind == 8) {
                    code_op[code_count] = 9;
                    code_arg[code_count] = local_slot[(((function_index * 144) + (3 * node)) + 1)];
                    code_count += 1;
                    frame_phase[frame] = 2;
                    child = node_right[node];
                }
                else if (kind == 15) {
                    frame_jump[frame] = code_count;
                    code_op[code_count] = 20;
                    code_arg[code_count] = 0;
                    code_count += 1;
                    frame_phase[frame] = 2;
                    child = node_right[node];
                }
                else if (kind == 16) {
                    code_op[code_count] = 22;
                    code_arg[code_count] = 0;
                    code_count += 1;
                    frame_phase[frame] = 2;
                    child = node_right[node];
                }
                else if (kind == 25) {
                    frame_phase[frame] = 2;
                    child = node_right[node];
                }
                else if ((kind == 5) || (kind == 9) || (kind == 14) || ((kind >= 18) && (kind <= 22))) {
                    frame_phase[frame] = 2;
                    child = node_right[node];
                }
                else {
                    operation = 15;
                    if (kind == 11) {
                        operation = 16;
                    }
                    else if (kind == 12) {
                        operation = 17;
                    }
                    else if (kind == 13) {
                        operation = 18;
                    }
                    else if (kind == 17) {
                        operation = 23;
                    }
                    else if (kind == 23) {
                        operation = 29;
                    }
                    else if (kind == 24) {
                        operation = 32;
                    }
                    code_op[code_count] = operation;
                    code_arg[code_count] = 0;
                    code_count += 1;
                    finished = 1;
                }
            }
            else if (phase == 2) {
                if ((kind == 6) || (kind == 16)) {
                    finished = 1;
                }
                else if (kind == 25) {
                    frame_phase[frame] = 3;
                    child = node_extra[node];
                }
                else if (kind == 8) {
                    code_op[code_count] = 9;
                    code_arg[code_count] = local_slot[(((function_index * 144) + (3 * node)) + 2)];
                    code_count += 1;
                    frame_phase[frame] = 3;
                    child = node_extra[node];
                }
                else if (kind == 15) {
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
                    else if (kind == 14) {
                        operation = 19;
                    }
                    else if ((kind >= 18) && (kind <= 22)) {
                        operation = (kind + 6);
                    }
                    code_op[code_count] = operation;
                    code_arg[code_count] = 0;
                    code_count += 1;
                    finished = 1;
                }
            }
            else {
                if (kind == 25) {
                    code_op[code_count] = 33;
                    code_arg[code_count] = 0;
                    code_count += 1;
                }
                if (kind == 15) {
                    code_arg[frame_end_jump[frame]] = (code_count - function_start[function_index]);
                }
                finished = 1;
            }
            if (finished == 1) {
                frame_count -= 1;
            }
            else if (child >= 0) {
                frame_node[frame_count] = child;
                frame_phase[frame_count] = 0;
                frame_count += 1;
            }
        }
        code_op[code_count] = 30;
        code_arg[code_count] = 0;
        code_count += 1;
        function_length[function_index] = (code_count - function_start[function_index]);
    }
    output.push(String(2));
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

export function control_engine(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let a = 0;
    let active_count = 0;
    let after_value = 0;
    let b = 0;
    let base = 0;
    let before_value = 0;
    let binder = 0;
    let binder_count = 0;
    let binder_id = 0;
    let binder_index = 0;
    let binding = 0;
    let bindings_count = 0;
    let body_value = 0;
    let boxed = 0;
    let c = 0;
    let capture = 0;
    let capture_count = 0;
    let capture_procedure = 0;
    let capture_total = 0;
    let cell = 0;
    let closure_capture_count = 0;
    let code_count = 0;
    let code_total = 0;
    let common = 0;
    let count = 0;
    let cursor = 0;
    let d = 0;
    let dispatches = 0;
    let e = 0;
    let environment = 0;
    let execution_mode = 0;
    let expected_locals = 0;
    let f = 0;
    let fuel = 0;
    let function_count = 0;
    let function_index = 0;
    let g = 0;
    let heap_count = 0;
    let heap_index = 0;
    let index = 0;
    let input_count = 0;
    let input_value_count = 0;
    let instruction = 0;
    let ir_error = 0;
    let k_count = 0;
    let kind = 0;
    let language_error = 0;
    let left = 0;
    let left_value = 0;
    let local_count = 0;
    let local_environment = 0;
    let local_total = 0;
    let make_wind = 0;
    let name = 0;
    let needed = 0;
    let new_environment = 0;
    let new_first = 0;
    let new_kind = 0;
    let new_second = 0;
    let new_size = 0;
    let next_pc = 0;
    let node = 0;
    let node_count = 0;
    let opcode = 0;
    let operand = 0;
    let operand_count = 0;
    let owner = 0;
    let parameter = 0;
    let parameter_slot = 0;
    let phase = 0;
    let previous_binder = 0;
    let previous_source = 0;
    let primitive = 0;
    let print_count = 0;
    let push_result = 0;
    let restored_raw = 0;
    let result = 0;
    let right = 0;
    let right_value = 0;
    let saved_task_count = 0;
    let section = 0;
    let slot = 0;
    let snapshot_local_count = 0;
    let snapshot_operand_count = 0;
    let snapshot_task_count = 0;
    let snapshot_wind_count = 0;
    let source = 0;
    let target = 0;
    let task = 0;
    let task_count = 0;
    let total_input_count = 0;
    let trace_count = 0;
    let trace_index = 0;
    let value = 0;
    let value_count = 0;
    let wind = 0;
    let wind_count = 0;
    const input_values = new Float64Array(8);
    const node_kind = new Float64Array(48);
    const node_name = new Float64Array(48);
    const node_left = new Float64Array(48);
    const node_right = new Float64Array(48);
    const node_extra = new Float64Array(48);
    const value_kinds = new Float64Array(131072);
    const value_first = new Float64Array(131072);
    const value_second = new Float64Array(131072);
    const value_env = new Float64Array(131072);
    const value_sizes = new Float64Array(131072);
    const bindings_name = new Float64Array(131072);
    const bindings_value = new Float64Array(131072);
    const bindings_parent = new Float64Array(131072);
    const closure_captures = new Float64Array(8192);
    const local_values = new Float64Array(65536);
    const operand_values = new Float64Array(8192);
    const task_kind = new Float64Array(1024);
    const task_a = new Float64Array(1024);
    const task_b = new Float64Array(1024);
    const task_c = new Float64Array(1024);
    const task_d = new Float64Array(1024);
    const task_e = new Float64Array(1024);
    const task_f = new Float64Array(1024);
    const task_g = new Float64Array(1024);
    const snapshot_kind = new Float64Array(131072);
    const snapshot_a = new Float64Array(131072);
    const snapshot_b = new Float64Array(131072);
    const snapshot_c = new Float64Array(131072);
    const snapshot_d = new Float64Array(131072);
    const snapshot_e = new Float64Array(131072);
    const snapshot_f = new Float64Array(131072);
    const snapshot_g = new Float64Array(131072);
    const snapshot_operands = new Float64Array(2097152);
    const snapshot_locals = new Float64Array(8388608);
    const snapshot_winds = new Float64Array(131072);
    const k_task_start = new Float64Array(1024);
    const k_task_count = new Float64Array(1024);
    const k_operand_start = new Float64Array(1024);
    const k_operand_count = new Float64Array(1024);
    const k_local_start = new Float64Array(1024);
    const k_local_count = new Float64Array(1024);
    const k_wind_start = new Float64Array(1024);
    const k_wind_count = new Float64Array(1024);
    const wind_before = new Float64Array(1024);
    const wind_body = new Float64Array(1024);
    const wind_after = new Float64Array(1024);
    const active_winds = new Float64Array(1024);
    const heap_values = new Float64Array(32);
    const trace_values = new Float64Array(300);
    const print_stack = new Float64Array(64);
    const binder_ids = new Float64Array(144);
    const binder_owners = new Float64Array(144);
    const binder_boxed = new Float64Array(144);
    const binder_lookup = new Float64Array(144);
    const function_sources = new Float64Array(49);
    const function_parameters = new Float64Array(49);
    const function_local_starts = new Float64Array(49);
    const function_local_counts = new Float64Array(49);
    const function_capture_starts = new Float64Array(49);
    const function_capture_counts = new Float64Array(49);
    const function_code_starts = new Float64Array(49);
    const function_code_counts = new Float64Array(49);
    const local_binders = new Float64Array(8192);
    const capture_binders = new Float64Array(8192);
    const code_opcodes = new Float64Array(4096);
    const code_operands = new Float64Array(4096);
    execution_mode = tokens[0];
    input_count = tokens[1];
    total_input_count = (tokens.length - 2);
    for (index = 0; index < total_input_count; index++) {
        tokens[index] = tokens[(index + 2)];
    }
    input_value_count = tokens[input_count];
    for (index = 0; index < input_value_count; index++) {
        input_values[index] = tokens[((input_count + 1) + index)];
    }
    if (execution_mode == 1) {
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
            if ((tokens[0] != 2) || (node_count < 1) || (node_count > 48) || (fuel < 0) || (fuel > 300) || (binder_count < 0) || (binder_count > (3 * node_count)) || (function_count < 1) || (function_count > (node_count + 1))) {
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
                            else if (binder_lookup[binder_id] < 0) {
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
                                else if (binder_lookup[binder_id] < 0) {
                                    ir_error = 5;
                                }
                                else {
                                    binder_index = binder_lookup[binder_id];
                                    if (binder_owners[binder_index] == function_index) {
                                        ir_error = 6;
                                    }
                                    capture_binders[(capture_total + slot)] = binder_index;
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
                    if ((opcode < 0) || (opcode > 35)) {
                        ir_error = 7;
                    }
                    else if (opcode == 0) {
                        if ((operand < 0) || (operand >= node_count)) {
                            ir_error = 8;
                        }
                    }
                    else if (opcode == 1) {
                        if ((operand < (-1000)) || (operand > 1000)) {
                            ir_error = 8;
                        }
                    }
                    else if (opcode == 2) {
                        if ((operand < 0) || (operand > 1)) {
                            ir_error = 8;
                        }
                    }
                    else if ((opcode == 4) || (opcode == 8) || (opcode == 9) || (opcode == 31)) {
                        if ((operand < 0) || (operand >= function_local_counts[function_index])) {
                            ir_error = 8;
                        }
                        else if ((opcode == 9) || (opcode == 31)) {
                            if (binder_boxed[local_binders[(function_local_starts[function_index] + operand)]] != 1) {
                                ir_error = 8;
                            }
                        }
                    }
                    else if ((opcode == 5) || (opcode == 10)) {
                        if ((operand < 0) || (operand >= function_capture_counts[function_index])) {
                            ir_error = 8;
                        }
                        else if (opcode == 10) {
                            if (binder_boxed[capture_binders[(function_capture_starts[function_index] + operand)]] != 1) {
                                ir_error = 8;
                            }
                        }
                    }
                    else if (opcode == 12) {
                        if ((operand < 1) || (operand >= function_count)) {
                            ir_error = 8;
                        }
                    }
                    else if ((opcode == 20) || (opcode == 21)) {
                        if ((operand < 0) || (operand >= function_code_counts[function_index])) {
                            ir_error = 8;
                        }
                    }
                    else if (opcode == 34) {
                        if ((operand < 0) || (operand > 7)) {
                            ir_error = 8;
                        }
                    }
                    else if (operand != 0) {
                        ir_error = 8;
                    }
                }
            }
        }
    }
    else {
        node_count = tokens[0];
        fuel = tokens[1];
        ir_error = 0;
        for (index = 0; index < node_count; index++) {
            node_kind[index] = tokens[(2 + (5 * index))];
            node_name[index] = tokens[(3 + (5 * index))];
            node_left[index] = tokens[(4 + (5 * index))];
            node_right[index] = tokens[(5 + (5 * index))];
            node_extra[index] = tokens[(6 + (5 * index))];
        }
    }
    value_kinds[0] = 2;
    value_sizes[0] = 1;
    value_count = 1;
    bindings_count = 0;
    closure_capture_count = 0;
    local_count = 0;
    operand_count = 0;
    task_count = 0;
    snapshot_task_count = 0;
    snapshot_operand_count = 0;
    snapshot_local_count = 0;
    snapshot_wind_count = 0;
    k_count = 0;
    wind_count = 0;
    active_count = 0;
    heap_count = 0;
    trace_count = 0;
    language_error = 0;
    dispatches = 0;
    if (ir_error == 0) {
        if (execution_mode == 0) {
            if (task_count >= 1024) {
                ir_error = 11;
            }
            else {
                task_kind[task_count] = 0;
                task_a[task_count] = (node_count - 1);
                task_b[task_count] = (-1);
                task_c[task_count] = 0;
                task_d[task_count] = 0;
                task_e[task_count] = 0;
                task_f[task_count] = 0;
                task_g[task_count] = 0;
                task_count += 1;
            }
        }
        else {
            local_count = function_local_counts[0];
            for (index = 0; index < local_count; index++) {
                local_values[index] = (-1);
            }
            if (task_count >= 1024) {
                ir_error = 11;
            }
            else {
                task_kind[task_count] = 1;
                task_a[task_count] = 0;
                task_b[task_count] = 0;
                task_c[task_count] = 0;
                task_d[task_count] = 0;
                task_e[task_count] = 0;
                task_f[task_count] = 0;
                task_g[task_count] = 0;
                task_count += 1;
            }
        }
    }
    while ((task_count > 0) && (ir_error == 0) && (language_error == 0)) {
        task_count -= 1;
        task = task_kind[task_count];
        a = task_a[task_count];
        b = task_b[task_count];
        c = task_c[task_count];
        d = task_d[task_count];
        e = task_e[task_count];
        f = task_f[task_count];
        g = task_g[task_count];
        new_kind = (-1);
        new_first = 0;
        new_second = 0;
        new_environment = 0;
        new_size = 1;
        push_result = 0;
        result = 0;
        primitive = (-1);
        left_value = 0;
        right_value = 0;
        capture_procedure = (-1);
        make_wind = 0;
        before_value = 0;
        body_value = 0;
        after_value = 0;
        if (task == 0) {
            node = a;
            environment = b;
            kind = node_kind[node];
            name = node_name[node];
            if (fuel == 0) {
                language_error = 1;
            }
            else {
                fuel -= 1;
                if ((kind == 0) || (kind == 1)) {
                    new_kind = kind;
                    new_first = name;
                    push_result = 1;
                }
                else if (kind == 2) {
                    push_result = 1;
                }
                else if (kind == 3) {
                    binding = environment;
                    while ((binding >= 0) && (bindings_name[binding] != name)) {
                        binding = bindings_parent[binding];
                    }
                    if (binding < 0) {
                        language_error = 2;
                    }
                    else {
                        result = bindings_value[binding];
                        push_result = 1;
                    }
                }
                else if (kind == 4) {
                    new_kind = 3;
                    new_first = node;
                    new_environment = environment;
                    push_result = 1;
                }
                else if (kind == 26) {
                    if (name >= input_value_count) {
                        language_error = 6;
                    }
                    else {
                        new_kind = 0;
                        new_first = input_values[name];
                        push_result = 1;
                    }
                }
                else if (kind == 8) {
                    local_environment = environment;
                    for (index = 0; index < 2; index++) {
                        if (language_error == 0) {
                            if (fuel == 0) {
                                language_error = 1;
                            }
                            else if (bindings_count >= 131072) {
                                ir_error = 11;
                            }
                            else {
                                fuel -= 1;
                                bindings_name[bindings_count] = (name % 8);
                                if (index == 1) {
                                    bindings_name[bindings_count] = Math.trunc(name / 8);
                                }
                                bindings_value[bindings_count] = 0;
                                bindings_parent[bindings_count] = local_environment;
                                local_environment = bindings_count;
                                bindings_count += 1;
                            }
                        }
                    }
                    if ((language_error == 0) && (ir_error == 0)) {
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 2;
                            task_a[task_count] = node;
                            task_b[task_count] = environment;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = local_environment;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_left[node];
                            task_b[task_count] = local_environment;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                }
                else {
                    if (task_count >= 1024) {
                        ir_error = 11;
                    }
                    else {
                        task_kind[task_count] = 2;
                        task_a[task_count] = node;
                        task_b[task_count] = environment;
                        task_c[task_count] = 0;
                        task_d[task_count] = 0;
                        task_e[task_count] = 0;
                        task_f[task_count] = 0;
                        task_g[task_count] = 0;
                        task_count += 1;
                    }
                    if (task_count >= 1024) {
                        ir_error = 11;
                    }
                    else {
                        task_kind[task_count] = 0;
                        task_a[task_count] = node_left[node];
                        task_b[task_count] = environment;
                        task_c[task_count] = 0;
                        task_d[task_count] = 0;
                        task_e[task_count] = 0;
                        task_f[task_count] = 0;
                        task_g[task_count] = 0;
                        task_count += 1;
                    }
                }
            }
        }
        else if (task == 2) {
            node = a;
            environment = b;
            phase = c;
            kind = node_kind[node];
            name = node_name[node];
            if (operand_count < 1) {
                ir_error = 9;
            }
            else {
                operand_count -= 1;
                result = operand_values[operand_count];
                if (kind == 6) {
                    if (fuel == 0) {
                        language_error = 1;
                    }
                    else if (bindings_count >= 131072) {
                        ir_error = 11;
                    }
                    else {
                        fuel -= 1;
                        bindings_name[bindings_count] = name;
                        bindings_value[bindings_count] = result;
                        bindings_parent[bindings_count] = environment;
                        binding = bindings_count;
                        bindings_count += 1;
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_right[node];
                            task_b[task_count] = binding;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                }
                else if (kind == 7) {
                    binding = environment;
                    while ((binding >= 0) && (bindings_name[binding] != name)) {
                        binding = bindings_parent[binding];
                    }
                    if (binding < 0) {
                        language_error = 2;
                    }
                    else {
                        bindings_value[binding] = result;
                        result = 0;
                        push_result = 1;
                    }
                }
                else if (kind == 8) {
                    if (phase == 0) {
                        bindings_value[(f - 1)] = result;
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 2;
                            task_a[task_count] = node;
                            task_b[task_count] = environment;
                            task_c[task_count] = 1;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = f;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_right[node];
                            task_b[task_count] = f;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                    else {
                        bindings_value[f] = result;
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_extra[node];
                            task_b[task_count] = f;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                }
                else if (kind == 15) {
                    if (value_kinds[result] != 1) {
                        language_error = 3;
                    }
                    else if (value_first[result] == 1) {
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_right[node];
                            task_b[task_count] = environment;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                    else if (task_count >= 1024) {
                        ir_error = 11;
                    }
                    else {
                        task_kind[task_count] = 0;
                        task_a[task_count] = node_extra[node];
                        task_b[task_count] = environment;
                        task_c[task_count] = 0;
                        task_d[task_count] = 0;
                        task_e[task_count] = 0;
                        task_f[task_count] = 0;
                        task_g[task_count] = 0;
                        task_count += 1;
                    }
                }
                else if (kind == 16) {
                    if (task_count >= 1024) {
                        ir_error = 11;
                    }
                    else {
                        task_kind[task_count] = 0;
                        task_a[task_count] = node_right[node];
                        task_b[task_count] = environment;
                        task_c[task_count] = 0;
                        task_d[task_count] = 0;
                        task_e[task_count] = 0;
                        task_f[task_count] = 0;
                        task_g[task_count] = 0;
                        task_count += 1;
                    }
                }
                else if (kind == 24) {
                    capture_procedure = result;
                }
                else if (kind == 25) {
                    if (phase == 0) {
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 2;
                            task_a[task_count] = node;
                            task_b[task_count] = environment;
                            task_c[task_count] = 1;
                            task_d[task_count] = result;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_right[node];
                            task_b[task_count] = environment;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                    else if (phase == 1) {
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 2;
                            task_a[task_count] = node;
                            task_b[task_count] = environment;
                            task_c[task_count] = 2;
                            task_d[task_count] = d;
                            task_e[task_count] = result;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_extra[node];
                            task_b[task_count] = environment;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                    else {
                        make_wind = 1;
                        before_value = d;
                        body_value = e;
                        after_value = result;
                    }
                }
                else if ((kind == 5) || (kind == 9) || (kind == 14) || ((kind >= 18) && (kind <= 22))) {
                    if (phase == 0) {
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 2;
                            task_a[task_count] = node;
                            task_b[task_count] = environment;
                            task_c[task_count] = 1;
                            task_d[task_count] = result;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 0;
                            task_a[task_count] = node_right[node];
                            task_b[task_count] = environment;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                    else {
                        left_value = d;
                        right_value = result;
                        if (kind == 5) {
                            if (task_count >= 1024) {
                                ir_error = 11;
                            }
                            else {
                                task_kind[task_count] = 3;
                                task_a[task_count] = left_value;
                                task_b[task_count] = right_value;
                                task_c[task_count] = 0;
                                task_d[task_count] = 0;
                                task_e[task_count] = 0;
                                task_f[task_count] = 0;
                                task_g[task_count] = 0;
                                task_count += 1;
                            }
                        }
                        else {
                            primitive = kind;
                        }
                    }
                }
                else {
                    primitive = kind;
                    left_value = result;
                }
            }
        }
        else if (task == 1) {
            dispatches += 1;
            if (dispatches > 4000000) {
                ir_error = 12;
            }
            else if ((b < 0) || (b >= function_code_counts[a])) {
                ir_error = 6;
            }
            else {
                opcode = code_opcodes[(function_code_starts[a] + b)];
                operand = code_operands[(function_code_starts[a] + b)];
                needed = 0;
                if ((opcode == 6) || (opcode == 7) || (opcode == 8) || (opcode == 9) || (opcode == 10) || (opcode == 15) || (opcode == 16) || (opcode == 17) || (opcode == 18) || (opcode == 20) || (opcode == 22) || (opcode == 23) || (opcode == 29) || (opcode == 30) || (opcode == 32)) {
                    needed = 1;
                }
                else if ((opcode == 13) || (opcode == 14) || (opcode == 19) || ((opcode >= 24) && (opcode <= 28))) {
                    needed = 2;
                }
                else if (opcode == 33) {
                    needed = 3;
                }
                else if (opcode == 12) {
                    needed = function_capture_counts[operand];
                }
                if ((operand_count - e) < needed) {
                    ir_error = 9;
                }
                else {
                    if (opcode != 30) {
                        next_pc = (b + 1);
                        if (opcode == 21) {
                            next_pc = operand;
                        }
                        if (opcode == 20) {
                            result = operand_values[(operand_count - 1)];
                            if ((value_kinds[result] == 1) && (value_first[result] == 0)) {
                                next_pc = operand;
                            }
                        }
                        if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 1;
                            task_a[task_count] = a;
                            task_b[task_count] = next_pc;
                            task_c[task_count] = c;
                            task_d[task_count] = d;
                            task_e[task_count] = e;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                    if (needed >= 1) {
                        left_value = operand_values[(operand_count - needed)];
                    }
                    if (needed == 2) {
                        right_value = operand_values[(operand_count - 1)];
                    }
                    if ((opcode == 0) || (opcode == 35)) {
                        if (fuel == 0) {
                            language_error = 1;
                        }
                        else {
                            fuel -= 1;
                        }
                    }
                    else if ((opcode == 1) || (opcode == 2)) {
                        new_kind = (opcode - 1);
                        new_first = operand;
                        push_result = 1;
                    }
                    else if (opcode == 3) {
                        push_result = 1;
                    }
                    else if (opcode == 4) {
                        result = local_values[(d + operand)];
                        if (result < 0) {
                            ir_error = 10;
                        }
                        else {
                            push_result = 1;
                        }
                    }
                    else if (opcode == 5) {
                        result = closure_captures[(c + operand)];
                        push_result = 1;
                    }
                    else if (opcode == 6) {
                        operand_count -= 1;
                        if ((value_kinds[left_value] != 6) || (value_first[left_value] < 0)) {
                            ir_error = 10;
                        }
                        else {
                            result = value_first[left_value];
                            push_result = 1;
                        }
                    }
                    else if (opcode == 7) {
                        operand_count -= 1;
                        if (value_kinds[left_value] == 6) {
                            ir_error = 10;
                        }
                        else {
                            new_kind = 6;
                            new_first = left_value;
                            push_result = 1;
                        }
                    }
                    else if (opcode == 8) {
                        operand_count -= 1;
                        binder = local_binders[(function_local_starts[a] + operand)];
                        if (((binder_boxed[binder] == 1) && (value_kinds[left_value] != 6)) || ((binder_boxed[binder] == 0) && (value_kinds[left_value] == 6))) {
                            ir_error = 10;
                        }
                        else {
                            local_values[(d + operand)] = left_value;
                        }
                    }
                    else if ((opcode == 9) || (opcode == 10)) {
                        operand_count -= 1;
                        if (opcode == 9) {
                            cell = local_values[(d + operand)];
                        }
                        else {
                            cell = closure_captures[(c + operand)];
                        }
                        if ((cell < 0) || (value_kinds[cell] != 6) || (value_kinds[left_value] == 6)) {
                            ir_error = 10;
                        }
                        else {
                            value_first[cell] = left_value;
                        }
                    }
                    else if (opcode == 11) {
                        language_error = 2;
                    }
                    else if (opcode == 12) {
                        if ((closure_capture_count + needed) > 8192) {
                            ir_error = 11;
                        }
                        else {
                            new_kind = 3;
                            new_first = operand;
                            new_environment = closure_capture_count;
                            operand_count -= needed;
                            for (index = 0; index < needed; index++) {
                                capture = operand_values[(operand_count + index)];
                                binder = capture_binders[(function_capture_starts[operand] + index)];
                                if (((binder_boxed[binder] == 1) && (value_kinds[capture] != 6)) || ((binder_boxed[binder] == 0) && (value_kinds[capture] == 6))) {
                                    ir_error = 10;
                                }
                                closure_captures[(closure_capture_count + index)] = capture;
                            }
                            closure_capture_count += needed;
                            push_result = 1;
                        }
                    }
                    else if (opcode == 13) {
                        operand_count -= 2;
                        if ((value_kinds[left_value] == 6) || (value_kinds[right_value] == 6)) {
                            ir_error = 10;
                        }
                        else if (task_count >= 1024) {
                            ir_error = 11;
                        }
                        else {
                            task_kind[task_count] = 3;
                            task_a[task_count] = left_value;
                            task_b[task_count] = right_value;
                            task_c[task_count] = 0;
                            task_d[task_count] = 0;
                            task_e[task_count] = 0;
                            task_f[task_count] = 0;
                            task_g[task_count] = 0;
                            task_count += 1;
                        }
                    }
                    else if (opcode == 20) {
                        operand_count -= 1;
                        if (value_kinds[left_value] == 6) {
                            ir_error = 10;
                        }
                        else if (value_kinds[left_value] != 1) {
                            language_error = 3;
                        }
                    }
                    else if (opcode == 21) {
                        result = 0;
                    }
                    else if (opcode == 22) {
                        operand_count -= 1;
                    }
                    else if (opcode == 30) {
                        if (operand_count != (e + 1)) {
                            ir_error = 9;
                        }
                        else if (value_kinds[left_value] == 6) {
                            ir_error = 10;
                        }
                        else {
                            local_count = d;
                        }
                    }
                    else if (opcode == 31) {
                        if (fuel == 0) {
                            language_error = 1;
                        }
                        else if (value_count >= 131072) {
                            ir_error = 11;
                        }
                        else {
                            fuel -= 1;
                            value_kinds[value_count] = 6;
                            value_first[value_count] = (-1);
                            value_second[value_count] = 0;
                            value_env[value_count] = 0;
                            value_sizes[value_count] = 1;
                            local_values[(d + operand)] = value_count;
                            value_count += 1;
                        }
                    }
                    else if (opcode == 32) {
                        operand_count -= 1;
                        if (value_kinds[left_value] == 6) {
                            ir_error = 10;
                        }
                        else {
                            capture_procedure = left_value;
                        }
                    }
                    else if (opcode == 33) {
                        operand_count -= 3;
                        before_value = operand_values[operand_count];
                        body_value = operand_values[(operand_count + 1)];
                        after_value = operand_values[(operand_count + 2)];
                        if ((value_kinds[before_value] == 6) || (value_kinds[body_value] == 6) || (value_kinds[after_value] == 6)) {
                            ir_error = 10;
                        }
                        else {
                            make_wind = 1;
                        }
                    }
                    else if (opcode == 34) {
                        if (operand >= input_value_count) {
                            language_error = 6;
                        }
                        else {
                            new_kind = 0;
                            new_first = input_values[operand];
                            push_result = 1;
                        }
                    }
                    else {
                        operand_count -= needed;
                        if ((value_kinds[left_value] == 6) || ((needed == 2) && (value_kinds[right_value] == 6))) {
                            ir_error = 10;
                        }
                        else {
                            primitive = 10;
                            if (opcode == 14) {
                                primitive = 9;
                            }
                            else if (opcode == 16) {
                                primitive = 11;
                            }
                            else if (opcode == 17) {
                                primitive = 12;
                            }
                            else if (opcode == 18) {
                                primitive = 13;
                            }
                            else if (opcode == 19) {
                                primitive = 14;
                            }
                            else if (opcode == 23) {
                                primitive = 17;
                            }
                            else if ((opcode >= 24) && (opcode <= 28)) {
                                primitive = (opcode - 6);
                            }
                            else if (opcode == 29) {
                                primitive = 23;
                            }
                        }
                    }
                }
            }
        }
        else if (task == 3) {
            if (fuel == 0) {
                language_error = 1;
            }
            else {
                fuel -= 1;
                if (value_kinds[a] == 7) {
                    task_count = 0;
                    operand_count = 0;
                    local_count = 0;
                    if (task_count >= 1024) {
                        ir_error = 11;
                    }
                    else {
                        task_kind[task_count] = 7;
                        task_a[task_count] = value_first[a];
                        task_b[task_count] = b;
                        task_c[task_count] = 0;
                        task_d[task_count] = 0;
                        task_e[task_count] = 0;
                        task_f[task_count] = 0;
                        task_g[task_count] = 0;
                        task_count += 1;
                    }
                }
                else if (value_kinds[a] != 3) {
                    language_error = 3;
                }
                else if (fuel == 0) {
                    language_error = 1;
                }
                else {
                    fuel -= 1;
                    if (execution_mode == 0) {
                        node = value_first[a];
                        if (bindings_count >= 131072) {
                            ir_error = 11;
                        }
                        else {
                            bindings_name[bindings_count] = node_name[node];
                            bindings_value[bindings_count] = b;
                            bindings_parent[bindings_count] = value_env[a];
                            binding = bindings_count;
                            bindings_count += 1;
                            if (task_count >= 1024) {
                                ir_error = 11;
                            }
                            else {
                                task_kind[task_count] = 0;
                                task_a[task_count] = node_left[node];
                                task_b[task_count] = binding;
                                task_c[task_count] = 0;
                                task_d[task_count] = 0;
                                task_e[task_count] = 0;
                                task_f[task_count] = 0;
                                task_g[task_count] = 0;
                                task_count += 1;
                            }
                        }
                    }
                    else {
                        function_index = value_first[a];
                        count = function_local_counts[function_index];
                        if ((local_count + count) > 65536) {
                            ir_error = 11;
                        }
                        else {
                            base = local_count;
                            for (index = 0; index < count; index++) {
                                local_values[(base + index)] = (-1);
                            }
                            parameter_slot = function_parameters[function_index];
                            binder = local_binders[(function_local_starts[function_index] + parameter_slot)];
                            parameter = b;
                            if (binder_boxed[binder] == 1) {
                                if (value_count >= 131072) {
                                    ir_error = 11;
                                }
                                else {
                                    value_kinds[value_count] = 6;
                                    value_first[value_count] = b;
                                    value_second[value_count] = 0;
                                    value_env[value_count] = 0;
                                    value_sizes[value_count] = 1;
                                    parameter = value_count;
                                    value_count += 1;
                                }
                            }
                            local_values[(base + parameter_slot)] = parameter;
                            local_count += count;
                            if (task_count >= 1024) {
                                ir_error = 11;
                            }
                            else {
                                task_kind[task_count] = 1;
                                task_a[task_count] = function_index;
                                task_b[task_count] = 0;
                                task_c[task_count] = value_env[a];
                                task_d[task_count] = base;
                                task_e[task_count] = operand_count;
                                task_f[task_count] = 0;
                                task_g[task_count] = 0;
                                task_count += 1;
                            }
                        }
                    }
                }
            }
        }
        else if (task == 4) {
            if (operand_count < 1) {
                ir_error = 9;
            }
            else if (active_count >= 1024) {
                ir_error = 11;
            }
            else {
                operand_count -= 1;
                active_winds[active_count] = a;
                active_count += 1;
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 5;
                    task_a[task_count] = a;
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 3;
                    task_a[task_count] = wind_body[a];
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
            }
        }
        else if (task == 5) {
            if (operand_count < 1) {
                ir_error = 9;
            }
            else if (active_count < 1) {
                ir_error = 10;
            }
            else if (active_winds[(active_count - 1)] != a) {
                ir_error = 10;
            }
            else {
                operand_count -= 1;
                result = operand_values[operand_count];
                active_count -= 1;
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 6;
                    task_a[task_count] = result;
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 3;
                    task_a[task_count] = wind_after[a];
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
            }
        }
        else if (task == 6) {
            if (operand_count < 1) {
                ir_error = 9;
            }
            else {
                operand_count -= 1;
                result = a;
                push_result = 1;
            }
        }
        else if (task == 7) {
            common = 0;
            while ((common < active_count) && (common < k_wind_count[a]) && (wind_before[active_winds[common]] == wind_before[snapshot_winds[(k_wind_start[a] + common)]]) && (wind_body[active_winds[common]] == wind_body[snapshot_winds[(k_wind_start[a] + common)]]) && (wind_after[active_winds[common]] == wind_after[snapshot_winds[(k_wind_start[a] + common)]])) {
                common += 1;
            }
            if (active_count > common) {
                active_count -= 1;
                wind = active_winds[active_count];
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 7;
                    task_a[task_count] = a;
                    task_b[task_count] = b;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 3;
                    task_a[task_count] = wind_after[wind];
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
            }
            else if (common < k_wind_count[a]) {
                wind = snapshot_winds[(k_wind_start[a] + common)];
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 8;
                    task_a[task_count] = wind;
                    task_b[task_count] = a;
                    task_c[task_count] = b;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 3;
                    task_a[task_count] = wind_before[wind];
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
            }
            else if (fuel == 0) {
                language_error = 1;
            }
            else {
                fuel -= 1;
                task_count = k_task_count[a];
                for (index = 0; index < task_count; index++) {
                    source = (k_task_start[a] + index);
                    task_kind[index] = snapshot_kind[source];
                    task_a[index] = snapshot_a[source];
                    task_b[index] = snapshot_b[source];
                    task_c[index] = snapshot_c[source];
                    task_d[index] = snapshot_d[source];
                    task_e[index] = snapshot_e[source];
                    task_f[index] = snapshot_f[source];
                    task_g[index] = snapshot_g[source];
                }
                operand_count = k_operand_count[a];
                for (index = 0; index < operand_count; index++) {
                    operand_values[index] = snapshot_operands[(k_operand_start[a] + index)];
                }
                local_count = k_local_count[a];
                for (index = 0; index < local_count; index++) {
                    restored_raw = snapshot_locals[(k_local_start[a] + index)];
                    if ((restored_raw >= 0) && (value_kinds[restored_raw] == 6)) {
                        if (value_count >= 131072) {
                            ir_error = 11;
                        }
                        else {
                            value_kinds[value_count] = value_kinds[restored_raw];
                            value_first[value_count] = value_first[restored_raw];
                            value_second[value_count] = value_second[restored_raw];
                            value_env[value_count] = value_env[restored_raw];
                            value_sizes[value_count] = value_sizes[restored_raw];
                            local_values[index] = value_count;
                            value_count += 1;
                        }
                    }
                    else {
                        local_values[index] = restored_raw;
                    }
                }
                result = b;
                push_result = 1;
            }
        }
        else if (task == 8) {
            if (operand_count < 1) {
                ir_error = 9;
            }
            else if (active_count >= 1024) {
                ir_error = 11;
            }
            else {
                operand_count -= 1;
                active_winds[active_count] = a;
                active_count += 1;
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 7;
                    task_a[task_count] = b;
                    task_b[task_count] = c;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
            }
        }
        if ((primitive >= 0) && (ir_error == 0) && (language_error == 0)) {
            if (primitive == 9) {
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
            else if ((primitive == 10) || (primitive == 11)) {
                if (value_kinds[left_value] != 5) {
                    language_error = 3;
                }
                else {
                    result = value_first[left_value];
                    if (primitive == 11) {
                        result = value_second[left_value];
                    }
                    push_result = 1;
                }
            }
            else if (primitive == 12) {
                if (heap_count >= 32) {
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
            else if (primitive == 13) {
                if (value_kinds[left_value] != 4) {
                    language_error = 3;
                }
                else {
                    result = heap_values[value_first[left_value]];
                    push_result = 1;
                }
            }
            else if (primitive == 14) {
                if (value_kinds[left_value] != 4) {
                    language_error = 3;
                }
                else {
                    heap_values[value_first[left_value]] = right_value;
                    result = 0;
                    push_result = 1;
                }
            }
            else if (primitive == 17) {
                if (fuel == 0) {
                    language_error = 1;
                }
                else if (trace_count >= 300) {
                    ir_error = 11;
                }
                else {
                    fuel -= 1;
                    trace_values[trace_count] = left_value;
                    trace_count += 1;
                    result = left_value;
                    push_result = 1;
                }
            }
            else if (primitive == 23) {
                if (value_kinds[left_value] != 1) {
                    language_error = 3;
                }
                else {
                    new_kind = 1;
                    new_first = (1 - value_first[left_value]);
                    push_result = 1;
                }
            }
            else if ((value_kinds[left_value] != 0) || (value_kinds[right_value] != 0)) {
                language_error = 3;
            }
            else {
                left = value_first[left_value];
                right = value_first[right_value];
                new_kind = 0;
                if (primitive == 18) {
                    new_first = Math.max((-1000), Math.min(1000, (left + right)));
                }
                else if (primitive == 19) {
                    new_first = Math.max((-1000), Math.min(1000, (left - right)));
                }
                else if (primitive == 20) {
                    new_first = Math.max((-1000), Math.min(1000, (left * right)));
                }
                else {
                    new_kind = 1;
                    if (((primitive == 21) && (left < right)) || ((primitive == 22) && (left == right))) {
                        new_first = 1;
                    }
                }
                push_result = 1;
            }
        }
        if ((capture_procedure >= 0) && (ir_error == 0) && (language_error == 0)) {
            if (fuel == 0) {
                language_error = 1;
            }
            else if ((k_count >= 1024) || ((snapshot_task_count + task_count) > 131072) || ((snapshot_operand_count + operand_count) > 2097152) || ((snapshot_local_count + local_count) > 8388608) || ((snapshot_wind_count + active_count) > 131072) || (value_count >= 131072)) {
                ir_error = 11;
            }
            else {
                fuel -= 1;
                k_task_start[k_count] = snapshot_task_count;
                saved_task_count = 0;
                for (index = 0; index < task_count; index++) {
                    if ((task_kind[index] != 7) && (task_kind[index] != 8)) {
                        target = (snapshot_task_count + saved_task_count);
                        snapshot_kind[target] = task_kind[index];
                        snapshot_a[target] = task_a[index];
                        snapshot_b[target] = task_b[index];
                        snapshot_c[target] = task_c[index];
                        snapshot_d[target] = task_d[index];
                        snapshot_e[target] = task_e[index];
                        snapshot_f[target] = task_f[index];
                        snapshot_g[target] = task_g[index];
                        saved_task_count += 1;
                    }
                }
                k_task_count[k_count] = saved_task_count;
                snapshot_task_count += saved_task_count;
                k_operand_start[k_count] = snapshot_operand_count;
                k_operand_count[k_count] = operand_count;
                for (index = 0; index < operand_count; index++) {
                    snapshot_operands[(snapshot_operand_count + index)] = operand_values[index];
                }
                snapshot_operand_count += operand_count;
                k_local_start[k_count] = snapshot_local_count;
                k_local_count[k_count] = local_count;
                for (index = 0; index < local_count; index++) {
                    snapshot_locals[(snapshot_local_count + index)] = local_values[index];
                }
                snapshot_local_count += local_count;
                k_wind_start[k_count] = snapshot_wind_count;
                k_wind_count[k_count] = active_count;
                for (index = 0; index < active_count; index++) {
                    snapshot_winds[(snapshot_wind_count + index)] = active_winds[index];
                }
                snapshot_wind_count += active_count;
                new_kind = 7;
                new_first = k_count;
                k_count += 1;
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 3;
                    task_a[task_count] = capture_procedure;
                    task_b[task_count] = value_count;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
            }
        }
        if ((make_wind == 1) && (ir_error == 0) && (language_error == 0)) {
            if (fuel == 0) {
                language_error = 1;
            }
            else if (wind_count >= 1024) {
                ir_error = 11;
            }
            else {
                fuel -= 1;
                wind_before[wind_count] = before_value;
                wind_body[wind_count] = body_value;
                wind_after[wind_count] = after_value;
                wind = wind_count;
                wind_count += 1;
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 4;
                    task_a[task_count] = wind;
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
                if (task_count >= 1024) {
                    ir_error = 11;
                }
                else {
                    task_kind[task_count] = 3;
                    task_a[task_count] = before_value;
                    task_b[task_count] = 0;
                    task_c[task_count] = 0;
                    task_d[task_count] = 0;
                    task_e[task_count] = 0;
                    task_f[task_count] = 0;
                    task_g[task_count] = 0;
                    task_count += 1;
                }
            }
        }
        if ((new_kind >= 0) && (ir_error == 0) && (language_error == 0)) {
            if (value_count >= 131072) {
                ir_error = 11;
            }
            else {
                value_kinds[value_count] = new_kind;
                value_first[value_count] = new_first;
                value_second[value_count] = new_second;
                value_env[value_count] = new_environment;
                value_sizes[value_count] = new_size;
                result = value_count;
                value_count += 1;
            }
        }
        if ((push_result == 1) && (ir_error == 0) && (language_error == 0)) {
            if (operand_count >= 8192) {
                ir_error = 11;
            }
            else {
                operand_values[operand_count] = result;
                operand_count += 1;
            }
        }
    }
    if ((ir_error == 0) && (language_error == 0) && (operand_count != 1)) {
        ir_error = 9;
    }
    if (ir_error != 0) {
        output.push(String("IR_ERROR"));
        if (ir_error == 3) {
            output.push(String("HEADER"));
        }
        else if (ir_error == 4) {
            output.push(String("LENGTH"));
        }
        else if (ir_error == 5) {
            output.push(String("BINDER"));
        }
        else if (ir_error == 6) {
            output.push(String("FUNCTION"));
        }
        else if (ir_error == 7) {
            output.push(String("OPCODE"));
        }
        else if (ir_error == 8) {
            output.push(String("OPERAND"));
        }
        else if (ir_error == 9) {
            output.push(String("STACK"));
        }
        else if (ir_error == 10) {
            output.push(String("STORAGE"));
        }
        else if (ir_error == 11) {
            output.push(String("RESOURCE"));
        }
        else {
            output.push(String("GUARD"));
        }
        return output.join(" ");
    }
    if (language_error == 0) {
        output.push(String("OK"));
    }
    else {
        output.push(String("ERROR"));
        if (language_error == 1) {
            output.push(String("FUEL"));
        }
        else if (language_error == 2) {
            output.push(String("UNBOUND"));
        }
        else if (language_error == 3) {
            output.push(String("TYPE"));
        }
        else if (language_error == 4) {
            output.push(String("HEAP"));
        }
        else if (language_error == 5) {
            output.push(String("VALUE"));
        }
        else {
            output.push(String("INPUT"));
        }
    }
    print_count = 0;
    if (language_error == 0) {
        print_stack[0] = operand_values[0];
        print_count = 1;
    }
    section = 0;
    trace_index = 0;
    heap_index = 0;
    while (section < 3) {
        while (print_count > 0) {
            print_count -= 1;
            value = print_stack[print_count];
            kind = value_kinds[value];
            if (kind == 0) {
                output.push(String("I"));
                output.push(String(value_first[value]));
            }
            else if (kind == 1) {
                output.push(String("B"));
                output.push(String(value_first[value]));
            }
            else if (kind == 2) {
                output.push(String("U"));
            }
            else if (kind == 3) {
                output.push(String("C"));
                source = value_first[value];
                if (execution_mode == 1) {
                    source = function_sources[source];
                }
                output.push(String(source));
            }
            else if (kind == 4) {
                output.push(String("R"));
                output.push(String(value_first[value]));
            }
            else if (kind == 7) {
                output.push(String("K"));
                output.push(String(value_first[value]));
            }
            else {
                output.push(String("P"));
                print_stack[print_count] = value_second[value];
                print_count += 1;
                print_stack[print_count] = value_first[value];
                print_count += 1;
            }
        }
        if (section == 0) {
            output.push(String("F"));
            output.push(String(fuel));
            output.push(String("T"));
            output.push(String(trace_count));
            section = 1;
        }
        else if (section == 1) {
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
        else if (heap_index < heap_count) {
            output.push(String(heap_index));
            print_stack[0] = heap_values[heap_index];
            print_count = 1;
            heap_index += 1;
        }
        else {
            section = 3;
        }
    }
    output.push(String("K"));
    output.push(String(k_count));
    output.push(String("W"));
    output.push(String(wind_count));
    output.push(String("A"));
    output.push(String(active_count));
    for (index = 0; index < active_count; index++) {
        output.push(String(active_winds[index]));
    }
    return output.join(" ");
}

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
