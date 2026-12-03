#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char output[131072];
static void emit_text(const char *text) {
    if (output[0] != 0) strcat(output, " ");
    strcat(output, text);
}
static void emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    emit_text(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    output[0] = 0;
    long long tokens[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long binding = 0;
    long long binding_count = 0;
    long long environment = 0;
    long long error = 0;
    long long finished = 0;
    long long frame_count = 0;
    long long frame_index = 0;
    long long fuel = 0;
    long long heap_count = 0;
    long long heap_index = 0;
    long long kind = 0;
    long long lambda_node = 0;
    long long left_number = 0;
    long long left_value = 0;
    long long local_environment = 0;
    long long new_environment = 0;
    long long new_first = 0;
    long long new_kind = 0;
    long long new_second = 0;
    long long new_size = 0;
    long long next_environment = 0;
    long long next_node = 0;
    long long node_count = 0;
    long long node_index = 0;
    long long payload = 0;
    long long pending = 0;
    long long phase = 0;
    long long print_count = 0;
    long long print_kind = 0;
    long long print_value = 0;
    long long result = 0;
    long long right_number = 0;
    long long right_value = 0;
    long long section = 0;
    long long trace_count = 0;
    long long trace_index = 0;
    long long value_count = 0;
    long long node_kinds[48] = {0};
    long long node_payloads[48] = {0};
    long long node_left[48] = {0};
    long long node_right[48] = {0};
    long long node_extra[48] = {0};
    long long value_kinds[1024] = {0};
    long long value_first[1024] = {0};
    long long value_second[1024] = {0};
    long long value_environments[1024] = {0};
    long long value_sizes[1024] = {0};
    long long binding_names[1024] = {0};
    long long binding_values[1024] = {0};
    long long binding_parents[1024] = {0};
    long long heap_values[32] = {0};
    long long trace_values[300] = {0};
    long long frame_nodes[512] = {0};
    long long frame_environments[512] = {0};
    long long frame_phases[512] = {0};
    long long frame_saved_values[512] = {0};
    long long frame_local_environments[512] = {0};
    long long print_stack[64] = {0};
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
                                    binding_names[binding_count] = (payload / 8);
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
                                                new_first = number_max((-1000), number_min(1000, (left_number + right_number)));
                                            }
                                            else {
                                                if (kind == 19) {
                                                    new_first = number_max((-1000), number_min(1000, (left_number - right_number)));
                                                }
                                                else {
                                                    if (kind == 20) {
                                                        new_first = number_max((-1000), number_min(1000, (left_number * right_number)));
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
        emit_text("OK");
    }
    else {
        emit_text("ERROR");
        if (error == 1) {
            emit_text("FUEL");
        }
        else {
            if (error == 2) {
                emit_text("UNBOUND");
            }
            else {
                if (error == 3) {
                    emit_text("TYPE");
                }
                else {
                    if (error == 4) {
                        emit_text("HEAP");
                    }
                    else {
                        emit_text("VALUE");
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
                emit_text("I");
                emit_number(value_first[print_value]);
            }
            else {
                if (print_kind == 1) {
                    emit_text("B");
                    emit_number(value_first[print_value]);
                }
                else {
                    if (print_kind == 2) {
                        emit_text("U");
                    }
                    else {
                        if (print_kind == 3) {
                            emit_text("C");
                            emit_number(value_first[print_value]);
                        }
                        else {
                            if (print_kind == 4) {
                                emit_text("R");
                                emit_number(value_first[print_value]);
                            }
                            else {
                                emit_text("P");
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
            emit_text("F");
            emit_number(fuel);
            emit_text("T");
            emit_number(trace_count);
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
                    emit_text("H");
                    emit_number(heap_count);
                    section = 2;
                }
            }
            else {
                if (heap_index < heap_count) {
                    emit_number(heap_index);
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
    return output;
}


static char *compile_program(const char *line) {
    output[0] = 0;
    long long tokens[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long ancestor = 0;
    long long binding = 0;
    long long binding_count = 0;
    long long child = 0;
    long long code_count = 0;
    long long created_function = 0;
    long long descendant = 0;
    long long finished = 0;
    long long frame = 0;
    long long frame_count = 0;
    long long fuel = 0;
    long long function_count = 0;
    long long function_index = 0;
    long long instruction = 0;
    long long kind = 0;
    long long node = 0;
    long long node_count = 0;
    long long operation = 0;
    long long owner = 0;
    long long phase = 0;
    long long root_node = 0;
    long long node_kind[48] = {0};
    long long node_name[48] = {0};
    long long node_left[48] = {0};
    long long node_right[48] = {0};
    long long node_extra[48] = {0};
    long long node_parent[48] = {0};
    long long node_owner[48] = {0};
    long long node_function[48] = {0};
    long long node_binding[48] = {0};
    long long binding_exists[144] = {0};
    long long binding_owner[144] = {0};
    long long binding_assigned[144] = {0};
    long long binding_captured[144] = {0};
    long long binding_boxed[144] = {0};
    long long function_source[49] = {0};
    long long function_parent[49] = {0};
    long long function_parameter[49] = {0};
    long long function_locals[49] = {0};
    long long function_captures[49] = {0};
    long long function_start[49] = {0};
    long long function_length[49] = {0};
    long long local_slot[7056] = {0};
    long long capture_slot[7056] = {0};
    long long capture_flag[7056] = {0};
    long long code_op[1024] = {0};
    long long code_arg[1024] = {0};
    long long frame_node[64] = {0};
    long long frame_phase[64] = {0};
    long long frame_jump[64] = {0};
    long long frame_end_jump[64] = {0};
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
                            if ((node_name[ancestor] / 8) == node_name[node]) {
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
    emit_number(1);
    emit_number(node_count);
    emit_number(fuel);
    emit_number(binding_count);
    emit_number(function_count);
    for (binding = 0; binding < 144; binding++) {
        if (binding_exists[binding] == 1) {
            emit_number(binding);
            emit_number(binding_owner[binding]);
            emit_number(binding_boxed[binding]);
        }
    }
    for (function_index = 0; function_index < function_count; function_index++) {
        emit_number(function_source[function_index]);
        emit_number(function_parameter[function_index]);
        emit_number(function_locals[function_index]);
        for (binding = 0; binding < 144; binding++) {
            if ((binding_exists[binding] == 1) && (binding_owner[binding] == function_index)) {
                emit_number(binding);
            }
        }
        emit_number(function_captures[function_index]);
        for (binding = 0; binding < 144; binding++) {
            if (capture_flag[((function_index * 144) + binding)] == 1) {
                emit_number(binding);
            }
        }
        emit_number(function_length[function_index]);
        for (instruction = 0; instruction < function_length[function_index]; instruction++) {
            emit_number(code_op[(function_start[function_index] + instruction)]);
            emit_number(code_arg[(function_start[function_index] + instruction)]);
        }
    }
    return output;
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char vm_output[131072];
static void vm_emit_text(const char *text) {
    if (vm_output[0] != 0) strcat(vm_output, " ");
    strcat(vm_output, text);
}
static void vm_emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    vm_emit_text(number);
}
static long long vm_number_min(long long left, long long right) { return left < right ? left : right; }
static long long vm_number_max(long long left, long long right) { return left > right ? left : right; }

static char *vm_run_ir(const char *line) {
    vm_output[0] = 0;
    long long tokens[8192] = {0};
    long long token_count = 0;
    if (line == NULL) return "IR_ERROR TOKEN";
    size_t vm_length = 0;
    while (vm_length <= 16384 && line[vm_length] != 0) vm_length++;
    if (vm_length > 16384) return "IR_ERROR SIZE";
    const unsigned char *vm_scan = (const unsigned char *)line;
    while (*vm_scan != 0) {
        if (*vm_scan == ' ' || *vm_scan == '\t' || *vm_scan == '\r' || *vm_scan == '\n') { vm_scan++; continue; }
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
        if (vm_digits == 0 || (*vm_scan != 0 && *vm_scan != ' ' && *vm_scan != '\t' && *vm_scan != '\r' && *vm_scan != '\n')) return "IR_ERROR TOKEN";
        tokens[token_count++] = vm_sign * vm_number;
    }
    long long a = 0;
    long long b = 0;
    long long binder_count = 0;
    long long binder_id = 0;
    long long binder_index = 0;
    long long box_value = 0;
    long long boxed = 0;
    long long callee_function = 0;
    long long callee_locals = 0;
    long long capture_count = 0;
    long long capture_total = 0;
    long long capture_value = 0;
    long long closure_capture_count = 0;
    long long code_count = 0;
    long long code_total = 0;
    long long cursor = 0;
    long long dispatches = 0;
    long long expected_locals = 0;
    long long finished = 0;
    long long frame_count = 0;
    long long frame_index = 0;
    long long fuel = 0;
    long long function_count = 0;
    long long function_index = 0;
    long long heap_count = 0;
    long long heap_index = 0;
    long long input_count = 0;
    long long instruction = 0;
    long long ir_error = 0;
    long long language_error = 0;
    long long left_value = 0;
    long long local_count = 0;
    long long local_total = 0;
    long long local_value_count = 0;
    long long needed = 0;
    long long new_environment = 0;
    long long new_first = 0;
    long long new_kind = 0;
    long long new_second = 0;
    long long new_size = 0;
    long long node_count = 0;
    long long opcode = 0;
    long long operand = 0;
    long long owner = 0;
    long long parameter = 0;
    long long parameter_binder = 0;
    long long parameter_slot = 0;
    long long pc = 0;
    long long previous_binder = 0;
    long long previous_source = 0;
    long long print_count = 0;
    long long print_kind = 0;
    long long print_value = 0;
    long long push_result = 0;
    long long result = 0;
    long long right_value = 0;
    long long section = 0;
    long long slot = 0;
    long long source = 0;
    long long stack_count = 0;
    long long token_index = 0;
    long long trace_count = 0;
    long long trace_index = 0;
    long long value_count = 0;
    long long binder_ids[144] = {0};
    long long binder_owners[144] = {0};
    long long binder_boxed[144] = {0};
    long long binder_lookup[144] = {0};
    long long function_sources[49] = {0};
    long long function_parameters[49] = {0};
    long long function_local_starts[49] = {0};
    long long function_local_counts[49] = {0};
    long long function_capture_starts[49] = {0};
    long long function_capture_counts[49] = {0};
    long long function_code_starts[49] = {0};
    long long function_code_counts[49] = {0};
    long long local_binders[8192] = {0};
    long long capture_binders[8192] = {0};
    long long code_opcodes[4096] = {0};
    long long code_operands[4096] = {0};
    long long value_kinds[4096] = {0};
    long long value_first[4096] = {0};
    long long value_second[4096] = {0};
    long long value_sizes[4096] = {0};
    long long value_environments[4096] = {0};
    long long closure_captures[8192] = {0};
    long long local_values[16384] = {0};
    long long stack_values[4096] = {0};
    long long frame_functions[512] = {0};
    long long frame_pcs[512] = {0};
    long long frame_bases[512] = {0};
    long long frame_locals[512] = {0};
    long long frame_captures[512] = {0};
    long long heap_values[32] = {0};
    long long trace_values[300] = {0};
    long long print_stack[64] = {0};
    input_count = token_count;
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
                                                                                                                    new_first = vm_number_max((-1000), vm_number_min(1000, (a + b)));
                                                                                                                }
                                                                                                                else {
                                                                                                                    if (opcode == 25) {
                                                                                                                        new_first = vm_number_max((-1000), vm_number_min(1000, (a - b)));
                                                                                                                    }
                                                                                                                    else {
                                                                                                                        if (opcode == 26) {
                                                                                                                            new_first = vm_number_max((-1000), vm_number_min(1000, (a * b)));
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
        vm_emit_text("IR_ERROR");
        if (ir_error == 3) {
            vm_emit_text("HEADER");
        }
        else {
            if (ir_error == 4) {
                vm_emit_text("LENGTH");
            }
            else {
                if (ir_error == 5) {
                    vm_emit_text("BINDER");
                }
                else {
                    if (ir_error == 6) {
                        vm_emit_text("FUNCTION");
                    }
                    else {
                        if (ir_error == 7) {
                            vm_emit_text("OPCODE");
                        }
                        else {
                            if (ir_error == 8) {
                                vm_emit_text("OPERAND");
                            }
                            else {
                                if (ir_error == 9) {
                                    vm_emit_text("STACK");
                                }
                                else {
                                    if (ir_error == 10) {
                                        vm_emit_text("STORAGE");
                                    }
                                    else {
                                        if (ir_error == 11) {
                                            vm_emit_text("RESOURCE");
                                        }
                                        else {
                                            vm_emit_text("GUARD");
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        return vm_output;
    }
    vm_emit_text("IR");
    for (token_index = 0; token_index < input_count; token_index++) {
        vm_emit_number(tokens[token_index]);
    }
    vm_emit_text("RUN");
    if (language_error == 0) {
        vm_emit_text("OK");
    }
    else {
        vm_emit_text("ERROR");
        if (language_error == 1) {
            vm_emit_text("FUEL");
        }
        else {
            if (language_error == 2) {
                vm_emit_text("UNBOUND");
            }
            else {
                if (language_error == 3) {
                    vm_emit_text("TYPE");
                }
                else {
                    if (language_error == 4) {
                        vm_emit_text("HEAP");
                    }
                    else {
                        vm_emit_text("VALUE");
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
                vm_emit_text("I");
                vm_emit_number(value_first[print_value]);
            }
            else {
                if (print_kind == 1) {
                    vm_emit_text("B");
                    vm_emit_number(value_first[print_value]);
                }
                else {
                    if (print_kind == 2) {
                        vm_emit_text("U");
                    }
                    else {
                        if (print_kind == 3) {
                            vm_emit_text("C");
                            vm_emit_number(function_sources[value_first[print_value]]);
                        }
                        else {
                            if (print_kind == 4) {
                                vm_emit_text("R");
                                vm_emit_number(value_first[print_value]);
                            }
                            else {
                                vm_emit_text("P");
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
            vm_emit_text("F");
            vm_emit_number(fuel);
            vm_emit_text("T");
            vm_emit_number(trace_count);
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
                    vm_emit_text("H");
                    vm_emit_number(heap_count);
                    section = 2;
                }
            }
            else {
                if (heap_index < heap_count) {
                    vm_emit_number(heap_index);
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
    return vm_output;
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char control_compile_output[262144];
static void control_compile_emit_text(const char *text) {
    if (control_compile_output[0] != 0) strcat(control_compile_output, " ");
    strcat(control_compile_output, text);
}
static void control_compile_emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    control_compile_emit_text(number);
}
static long long control_compile_number_min(long long left, long long right) { return left < right ? left : right; }
static long long control_compile_number_max(long long left, long long right) { return left > right ? left : right; }

static char *compile_control(const char *line) {
    control_compile_output[0] = 0;
    static long long tokens[32768];
    memset(tokens, 0, sizeof(tokens));
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long ancestor = 0;
    long long binding = 0;
    long long binding_count = 0;
    long long child = 0;
    long long code_count = 0;
    long long created_function = 0;
    long long descendant = 0;
    long long finished = 0;
    long long frame = 0;
    long long frame_count = 0;
    long long fuel = 0;
    long long function_count = 0;
    long long function_index = 0;
    long long instruction = 0;
    long long kind = 0;
    long long node = 0;
    long long node_count = 0;
    long long operation = 0;
    long long owner = 0;
    long long phase = 0;
    long long root_node = 0;
    static long long node_kind[48];
    memset(node_kind, 0, sizeof(node_kind));
    static long long node_name[48];
    memset(node_name, 0, sizeof(node_name));
    static long long node_left[48];
    memset(node_left, 0, sizeof(node_left));
    static long long node_right[48];
    memset(node_right, 0, sizeof(node_right));
    static long long node_extra[48];
    memset(node_extra, 0, sizeof(node_extra));
    static long long node_parent[48];
    memset(node_parent, 0, sizeof(node_parent));
    static long long node_owner[48];
    memset(node_owner, 0, sizeof(node_owner));
    static long long node_function[48];
    memset(node_function, 0, sizeof(node_function));
    static long long node_binding[48];
    memset(node_binding, 0, sizeof(node_binding));
    static long long binding_exists[144];
    memset(binding_exists, 0, sizeof(binding_exists));
    static long long binding_owner[144];
    memset(binding_owner, 0, sizeof(binding_owner));
    static long long binding_assigned[144];
    memset(binding_assigned, 0, sizeof(binding_assigned));
    static long long binding_captured[144];
    memset(binding_captured, 0, sizeof(binding_captured));
    static long long binding_boxed[144];
    memset(binding_boxed, 0, sizeof(binding_boxed));
    static long long function_source[49];
    memset(function_source, 0, sizeof(function_source));
    static long long function_parent[49];
    memset(function_parent, 0, sizeof(function_parent));
    static long long function_parameter[49];
    memset(function_parameter, 0, sizeof(function_parameter));
    static long long function_locals[49];
    memset(function_locals, 0, sizeof(function_locals));
    static long long function_captures[49];
    memset(function_captures, 0, sizeof(function_captures));
    static long long function_start[49];
    memset(function_start, 0, sizeof(function_start));
    static long long function_length[49];
    memset(function_length, 0, sizeof(function_length));
    static long long local_slot[7056];
    memset(local_slot, 0, sizeof(local_slot));
    static long long capture_slot[7056];
    memset(capture_slot, 0, sizeof(capture_slot));
    static long long capture_flag[7056];
    memset(capture_flag, 0, sizeof(capture_flag));
    static long long code_op[1024];
    memset(code_op, 0, sizeof(code_op));
    static long long code_arg[1024];
    memset(code_arg, 0, sizeof(code_arg));
    static long long frame_node[64];
    memset(frame_node, 0, sizeof(frame_node));
    static long long frame_phase[64];
    memset(frame_phase, 0, sizeof(frame_phase));
    static long long frame_jump[64];
    memset(frame_jump, 0, sizeof(frame_jump));
    static long long frame_end_jump[64];
    memset(frame_end_jump, 0, sizeof(frame_end_jump));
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
                else if ((node_name[ancestor] / 8) == node_name[node]) {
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
    control_compile_emit_number(2);
    control_compile_emit_number(node_count);
    control_compile_emit_number(fuel);
    control_compile_emit_number(binding_count);
    control_compile_emit_number(function_count);
    for (binding = 0; binding < 144; binding++) {
        if (binding_exists[binding] == 1) {
            control_compile_emit_number(binding);
            control_compile_emit_number(binding_owner[binding]);
            control_compile_emit_number(binding_boxed[binding]);
        }
    }
    for (function_index = 0; function_index < function_count; function_index++) {
        control_compile_emit_number(function_source[function_index]);
        control_compile_emit_number(function_parameter[function_index]);
        control_compile_emit_number(function_locals[function_index]);
        for (binding = 0; binding < 144; binding++) {
            if ((binding_exists[binding] == 1) && (binding_owner[binding] == function_index)) {
                control_compile_emit_number(binding);
            }
        }
        control_compile_emit_number(function_captures[function_index]);
        for (binding = 0; binding < 144; binding++) {
            if (capture_flag[((function_index * 144) + binding)] == 1) {
                control_compile_emit_number(binding);
            }
        }
        control_compile_emit_number(function_length[function_index]);
        for (instruction = 0; instruction < function_length[function_index]; instruction++) {
            control_compile_emit_number(code_op[(function_start[function_index] + instruction)]);
            control_compile_emit_number(code_arg[(function_start[function_index] + instruction)]);
        }
    }
    return control_compile_output;
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char control_output[262144];
static void control_emit_text(const char *text) {
    if (control_output[0] != 0) strcat(control_output, " ");
    strcat(control_output, text);
}
static void control_emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    control_emit_text(number);
}
static long long control_number_min(long long left, long long right) { return left < right ? left : right; }
static long long control_number_max(long long left, long long right) { return left > right ? left : right; }

static char *control_engine(const char *line) {
    control_output[0] = 0;
    static long long tokens[32768];
    memset(tokens, 0, sizeof(tokens));
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long a = 0;
    long long active_count = 0;
    long long after_value = 0;
    long long b = 0;
    long long base = 0;
    long long before_value = 0;
    long long binder = 0;
    long long binder_count = 0;
    long long binder_id = 0;
    long long binder_index = 0;
    long long binding = 0;
    long long bindings_count = 0;
    long long body_value = 0;
    long long boxed = 0;
    long long c = 0;
    long long capture = 0;
    long long capture_count = 0;
    long long capture_procedure = 0;
    long long capture_total = 0;
    long long cell = 0;
    long long closure_capture_count = 0;
    long long code_count = 0;
    long long code_total = 0;
    long long common = 0;
    long long count = 0;
    long long cursor = 0;
    long long d = 0;
    long long dispatches = 0;
    long long e = 0;
    long long environment = 0;
    long long execution_mode = 0;
    long long expected_locals = 0;
    long long f = 0;
    long long fuel = 0;
    long long function_count = 0;
    long long function_index = 0;
    long long g = 0;
    long long heap_count = 0;
    long long heap_index = 0;
    long long index = 0;
    long long input_count = 0;
    long long input_value_count = 0;
    long long instruction = 0;
    long long ir_error = 0;
    long long k_count = 0;
    long long kind = 0;
    long long language_error = 0;
    long long left = 0;
    long long left_value = 0;
    long long local_count = 0;
    long long local_environment = 0;
    long long local_total = 0;
    long long make_wind = 0;
    long long name = 0;
    long long needed = 0;
    long long new_environment = 0;
    long long new_first = 0;
    long long new_kind = 0;
    long long new_second = 0;
    long long new_size = 0;
    long long next_pc = 0;
    long long node = 0;
    long long node_count = 0;
    long long opcode = 0;
    long long operand = 0;
    long long operand_count = 0;
    long long owner = 0;
    long long parameter = 0;
    long long parameter_slot = 0;
    long long phase = 0;
    long long previous_binder = 0;
    long long previous_source = 0;
    long long primitive = 0;
    long long print_count = 0;
    long long push_result = 0;
    long long restored_raw = 0;
    long long result = 0;
    long long right = 0;
    long long right_value = 0;
    long long saved_task_count = 0;
    long long section = 0;
    long long slot = 0;
    long long snapshot_local_count = 0;
    long long snapshot_operand_count = 0;
    long long snapshot_task_count = 0;
    long long snapshot_wind_count = 0;
    long long source = 0;
    long long target = 0;
    long long task = 0;
    long long task_count = 0;
    long long total_input_count = 0;
    long long trace_count = 0;
    long long trace_index = 0;
    long long value = 0;
    long long value_count = 0;
    long long wind = 0;
    long long wind_count = 0;
    static long long input_values[8];
    memset(input_values, 0, sizeof(input_values));
    static long long node_kind[48];
    memset(node_kind, 0, sizeof(node_kind));
    static long long node_name[48];
    memset(node_name, 0, sizeof(node_name));
    static long long node_left[48];
    memset(node_left, 0, sizeof(node_left));
    static long long node_right[48];
    memset(node_right, 0, sizeof(node_right));
    static long long node_extra[48];
    memset(node_extra, 0, sizeof(node_extra));
    static long long value_kinds[131072];
    memset(value_kinds, 0, sizeof(value_kinds));
    static long long value_first[131072];
    memset(value_first, 0, sizeof(value_first));
    static long long value_second[131072];
    memset(value_second, 0, sizeof(value_second));
    static long long value_env[131072];
    memset(value_env, 0, sizeof(value_env));
    static long long value_sizes[131072];
    memset(value_sizes, 0, sizeof(value_sizes));
    static long long bindings_name[131072];
    memset(bindings_name, 0, sizeof(bindings_name));
    static long long bindings_value[131072];
    memset(bindings_value, 0, sizeof(bindings_value));
    static long long bindings_parent[131072];
    memset(bindings_parent, 0, sizeof(bindings_parent));
    static long long closure_captures[8192];
    memset(closure_captures, 0, sizeof(closure_captures));
    static long long local_values[65536];
    memset(local_values, 0, sizeof(local_values));
    static long long operand_values[8192];
    memset(operand_values, 0, sizeof(operand_values));
    static long long task_kind[1024];
    memset(task_kind, 0, sizeof(task_kind));
    static long long task_a[1024];
    memset(task_a, 0, sizeof(task_a));
    static long long task_b[1024];
    memset(task_b, 0, sizeof(task_b));
    static long long task_c[1024];
    memset(task_c, 0, sizeof(task_c));
    static long long task_d[1024];
    memset(task_d, 0, sizeof(task_d));
    static long long task_e[1024];
    memset(task_e, 0, sizeof(task_e));
    static long long task_f[1024];
    memset(task_f, 0, sizeof(task_f));
    static long long task_g[1024];
    memset(task_g, 0, sizeof(task_g));
    static long long snapshot_kind[131072];
    memset(snapshot_kind, 0, sizeof(snapshot_kind));
    static long long snapshot_a[131072];
    memset(snapshot_a, 0, sizeof(snapshot_a));
    static long long snapshot_b[131072];
    memset(snapshot_b, 0, sizeof(snapshot_b));
    static long long snapshot_c[131072];
    memset(snapshot_c, 0, sizeof(snapshot_c));
    static long long snapshot_d[131072];
    memset(snapshot_d, 0, sizeof(snapshot_d));
    static long long snapshot_e[131072];
    memset(snapshot_e, 0, sizeof(snapshot_e));
    static long long snapshot_f[131072];
    memset(snapshot_f, 0, sizeof(snapshot_f));
    static long long snapshot_g[131072];
    memset(snapshot_g, 0, sizeof(snapshot_g));
    static long long snapshot_operands[2097152];
    memset(snapshot_operands, 0, sizeof(snapshot_operands));
    static long long snapshot_locals[8388608];
    memset(snapshot_locals, 0, sizeof(snapshot_locals));
    static long long snapshot_winds[131072];
    memset(snapshot_winds, 0, sizeof(snapshot_winds));
    static long long k_task_start[1024];
    memset(k_task_start, 0, sizeof(k_task_start));
    static long long k_task_count[1024];
    memset(k_task_count, 0, sizeof(k_task_count));
    static long long k_operand_start[1024];
    memset(k_operand_start, 0, sizeof(k_operand_start));
    static long long k_operand_count[1024];
    memset(k_operand_count, 0, sizeof(k_operand_count));
    static long long k_local_start[1024];
    memset(k_local_start, 0, sizeof(k_local_start));
    static long long k_local_count[1024];
    memset(k_local_count, 0, sizeof(k_local_count));
    static long long k_wind_start[1024];
    memset(k_wind_start, 0, sizeof(k_wind_start));
    static long long k_wind_count[1024];
    memset(k_wind_count, 0, sizeof(k_wind_count));
    static long long wind_before[1024];
    memset(wind_before, 0, sizeof(wind_before));
    static long long wind_body[1024];
    memset(wind_body, 0, sizeof(wind_body));
    static long long wind_after[1024];
    memset(wind_after, 0, sizeof(wind_after));
    static long long active_winds[1024];
    memset(active_winds, 0, sizeof(active_winds));
    static long long heap_values[32];
    memset(heap_values, 0, sizeof(heap_values));
    static long long trace_values[300];
    memset(trace_values, 0, sizeof(trace_values));
    static long long print_stack[64];
    memset(print_stack, 0, sizeof(print_stack));
    static long long binder_ids[144];
    memset(binder_ids, 0, sizeof(binder_ids));
    static long long binder_owners[144];
    memset(binder_owners, 0, sizeof(binder_owners));
    static long long binder_boxed[144];
    memset(binder_boxed, 0, sizeof(binder_boxed));
    static long long binder_lookup[144];
    memset(binder_lookup, 0, sizeof(binder_lookup));
    static long long function_sources[49];
    memset(function_sources, 0, sizeof(function_sources));
    static long long function_parameters[49];
    memset(function_parameters, 0, sizeof(function_parameters));
    static long long function_local_starts[49];
    memset(function_local_starts, 0, sizeof(function_local_starts));
    static long long function_local_counts[49];
    memset(function_local_counts, 0, sizeof(function_local_counts));
    static long long function_capture_starts[49];
    memset(function_capture_starts, 0, sizeof(function_capture_starts));
    static long long function_capture_counts[49];
    memset(function_capture_counts, 0, sizeof(function_capture_counts));
    static long long function_code_starts[49];
    memset(function_code_starts, 0, sizeof(function_code_starts));
    static long long function_code_counts[49];
    memset(function_code_counts, 0, sizeof(function_code_counts));
    static long long local_binders[8192];
    memset(local_binders, 0, sizeof(local_binders));
    static long long capture_binders[8192];
    memset(capture_binders, 0, sizeof(capture_binders));
    static long long code_opcodes[4096];
    memset(code_opcodes, 0, sizeof(code_opcodes));
    static long long code_operands[4096];
    memset(code_operands, 0, sizeof(code_operands));
    execution_mode = tokens[0];
    input_count = tokens[1];
    total_input_count = (token_count - 2);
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
                                    bindings_name[bindings_count] = (name / 8);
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
                    new_first = control_number_max((-1000), control_number_min(1000, (left + right)));
                }
                else if (primitive == 19) {
                    new_first = control_number_max((-1000), control_number_min(1000, (left - right)));
                }
                else if (primitive == 20) {
                    new_first = control_number_max((-1000), control_number_min(1000, (left * right)));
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
        control_emit_text("IR_ERROR");
        if (ir_error == 3) {
            control_emit_text("HEADER");
        }
        else if (ir_error == 4) {
            control_emit_text("LENGTH");
        }
        else if (ir_error == 5) {
            control_emit_text("BINDER");
        }
        else if (ir_error == 6) {
            control_emit_text("FUNCTION");
        }
        else if (ir_error == 7) {
            control_emit_text("OPCODE");
        }
        else if (ir_error == 8) {
            control_emit_text("OPERAND");
        }
        else if (ir_error == 9) {
            control_emit_text("STACK");
        }
        else if (ir_error == 10) {
            control_emit_text("STORAGE");
        }
        else if (ir_error == 11) {
            control_emit_text("RESOURCE");
        }
        else {
            control_emit_text("GUARD");
        }
        return control_output;
    }
    if (language_error == 0) {
        control_emit_text("OK");
    }
    else {
        control_emit_text("ERROR");
        if (language_error == 1) {
            control_emit_text("FUEL");
        }
        else if (language_error == 2) {
            control_emit_text("UNBOUND");
        }
        else if (language_error == 3) {
            control_emit_text("TYPE");
        }
        else if (language_error == 4) {
            control_emit_text("HEAP");
        }
        else if (language_error == 5) {
            control_emit_text("VALUE");
        }
        else {
            control_emit_text("INPUT");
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
                control_emit_text("I");
                control_emit_number(value_first[value]);
            }
            else if (kind == 1) {
                control_emit_text("B");
                control_emit_number(value_first[value]);
            }
            else if (kind == 2) {
                control_emit_text("U");
            }
            else if (kind == 3) {
                control_emit_text("C");
                source = value_first[value];
                if (execution_mode == 1) {
                    source = function_sources[source];
                }
                control_emit_number(source);
            }
            else if (kind == 4) {
                control_emit_text("R");
                control_emit_number(value_first[value]);
            }
            else if (kind == 7) {
                control_emit_text("K");
                control_emit_number(value_first[value]);
            }
            else {
                control_emit_text("P");
                print_stack[print_count] = value_second[value];
                print_count += 1;
                print_stack[print_count] = value_first[value];
                print_count += 1;
            }
        }
        if (section == 0) {
            control_emit_text("F");
            control_emit_number(fuel);
            control_emit_text("T");
            control_emit_number(trace_count);
            section = 1;
        }
        else if (section == 1) {
            if (trace_index < trace_count) {
                print_stack[0] = trace_values[trace_index];
                print_count = 1;
                trace_index += 1;
            }
            else {
                control_emit_text("H");
                control_emit_number(heap_count);
                section = 2;
            }
        }
        else if (heap_index < heap_count) {
            control_emit_number(heap_index);
            print_stack[0] = heap_values[heap_index];
            print_count = 1;
            heap_index += 1;
        }
        else {
            section = 3;
        }
    }
    control_emit_text("K");
    control_emit_number(k_count);
    control_emit_text("W");
    control_emit_number(wind_count);
    control_emit_text("A");
    control_emit_number(active_count);
    for (index = 0; index < active_count; index++) {
        control_emit_number(active_winds[index]);
    }
    return control_output;
}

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
