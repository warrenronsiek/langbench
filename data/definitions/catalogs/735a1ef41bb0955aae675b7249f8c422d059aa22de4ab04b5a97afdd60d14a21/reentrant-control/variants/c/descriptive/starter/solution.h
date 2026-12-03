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

static char *solve_control(const char *line) { (void)line; return "UNSUPPORTED"; }
static char *compile_control(const char *line) { (void)line; return "UNSUPPORTED"; }
static char *control_run_ir(const char *ir, const char *inputs) { (void)ir; (void)inputs; return "UNSUPPORTED"; }
