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
    const q51 = line.trim().split(/\s+/).map(Number);
    let q0 = 0;
    let q1 = 0;
    let q5 = 0;
    let q10 = 0;
    let q12 = 0;
    let q14 = 0;
    let q15 = 0;
    let q16 = 0;
    let q17 = 0;
    let q18 = 0;
    let q23 = 0;
    let q25 = 0;
    let q26 = 0;
    let q33 = 0;
    let q34 = 0;
    let q36 = 0;
    let q38 = 0;
    let q47 = 0;
    let q48 = 0;
    let q49 = 0;
    let q50 = 0;
    const q41 = Array(48).fill(0);
    const q43 = Array(48).fill(0);
    const q42 = Array(48).fill(0);
    const q46 = Array(48).fill(0);
    const q39 = Array(48).fill(0);
    const q45 = Array(48).fill(0);
    const q44 = Array(48).fill(0);
    const q40 = Array(48).fill(0);
    const q37 = Array(48).fill(0);
    const q6 = Array(144).fill(0);
    const q7 = Array(144).fill(0);
    const q2 = Array(144).fill(0);
    const q4 = Array(144).fill(0);
    const q3 = Array(144).fill(0);
    const q31 = Array(49).fill(0);
    const q30 = Array(49).fill(0);
    const q29 = Array(49).fill(0);
    const q28 = Array(49).fill(0);
    const q24 = Array(49).fill(0);
    const q32 = Array(49).fill(0);
    const q27 = Array(49).fill(0);
    const q35 = Array(7056).fill(0);
    const q9 = Array(7056).fill(0);
    const q8 = Array(7056).fill(0);
    const q13 = Array(1024).fill(0);
    const q11 = Array(1024).fill(0);
    const q21 = Array(64).fill(0);
    const q22 = Array(64).fill(0);
    const q20 = Array(64).fill(0);
    const q19 = Array(64).fill(0);
    q38 = q51[0];
    q23 = q51[1];
    for (q36 = 0; q36 < q38; q36++) {
        q41[q36] = q51[(2 + (5 * q36))];
        q43[q36] = q51[(3 + (5 * q36))];
        q42[q36] = q51[(4 + (5 * q36))];
        q46[q36] = q51[(5 + (5 * q36))];
        q39[q36] = q51[(6 + (5 * q36))];
        q45[q36] = (-1);
        q40[q36] = (-1);
        q37[q36] = (-1);
    }
    for (q36 = 0; q36 < q38; q36++) {
        if (q42[q36] >= 0) {
            q45[q42[q36]] = q36;
        }
        if (q46[q36] >= 0) {
            q45[q46[q36]] = q36;
        }
        if (q39[q36] >= 0) {
            q45[q39[q36]] = q36;
        }
    }
    q25 = 1;
    q31[0] = (-1);
    q29[0] = (-1);
    q30[0] = (-1);
    for (q36 = 0; q36 < q38; q36++) {
        if (q41[q36] == 4) {
            q40[q36] = q25;
            q31[q25] = q36;
            q29[q25] = (3 * q36);
            q25 += 1;
        }
    }
    for (q36 = 0; q36 < q38; q36++) {
        q0 = q45[q36];
        q48 = 0;
        while (q0 >= 0) {
            if (q41[q0] == 4) {
                q48 = q40[q0];
                break;
            }
            q0 = q45[q0];
        }
        q44[q36] = q48;
        if (q41[q36] == 4) {
            q1 = (3 * q36);
            q6[q1] = 1;
            q7[q1] = q40[q36];
            q30[q40[q36]] = q48;
        }
        else {
            if (q41[q36] == 6) {
                q1 = (3 * q36);
                q6[q1] = 1;
                q7[q1] = q48;
            }
            else {
                if (q41[q36] == 8) {
                    q1 = ((3 * q36) + 1);
                    q6[q1] = 1;
                    q6[(q1 + 1)] = 1;
                    q7[q1] = q48;
                    q7[(q1 + 1)] = q48;
                    q3[q1] = 1;
                    q3[(q1 + 1)] = 1;
                }
            }
        }
    }
    for (q36 = 0; q36 < q38; q36++) {
        if ((q41[q36] != 3) && (q41[q36] != 7)) {
            continue;
        }
        q15 = q36;
        q0 = q45[q36];
        q1 = (-1);
        while ((q0 >= 0) && (q1 == (-1))) {
            if (q41[q0] == 4) {
                if (q43[q0] == q43[q36]) {
                    q1 = (3 * q0);
                }
            }
            else {
                if (q41[q0] == 6) {
                    if ((q15 == q46[q0]) && (q43[q0] == q43[q36])) {
                        q1 = (3 * q0);
                    }
                }
                else {
                    if (q41[q0] == 8) {
                        if ((q43[q0] % 8) == q43[q36]) {
                            q1 = ((3 * q0) + 1);
                        }
                        else {
                            if (Math.trunc(q43[q0] / 8) == q43[q36]) {
                                q1 = ((3 * q0) + 2);
                            }
                        }
                    }
                }
            }
            q15 = q0;
            q0 = q45[q0];
        }
        q37[q36] = q1;
        if (q1 >= 0) {
            if (q41[q36] == 7) {
                q2[q1] = 1;
            }
            q48 = q44[q36];
            while (q48 != q7[q1]) {
                q8[((q48 * 144) + q1)] = 1;
                q4[q1] = 1;
                q48 = q30[q48];
            }
        }
    }
    q5 = 0;
    for (q1 = 0; q1 < 144; q1++) {
        if (q6[q1] == 1) {
            q5 += 1;
            if ((q2[q1] == 1) && (q4[q1] == 1)) {
                q3[q1] = 1;
            }
        }
    }
    for (q26 = 0; q26 < q25; q26++) {
        for (q1 = 0; q1 < 144; q1++) {
            if ((q6[q1] == 1) && (q7[q1] == q26)) {
                q35[((q26 * 144) + q1)] = q28[q26];
                q28[q26] += 1;
            }
            if (q8[((q26 * 144) + q1)] == 1) {
                q9[((q26 * 144) + q1)] = q24[q26];
                q24[q26] += 1;
            }
        }
    }
    q12 = 0;
    for (q26 = 0; q26 < q25; q26++) {
        q32[q26] = q12;
        q50 = (q38 - 1);
        if (q26 > 0) {
            q50 = q42[q31[q26]];
        }
        q18 = 1;
        q21[0] = q50;
        q22[0] = 0;
        while (q18 > 0) {
            q17 = (q18 - 1);
            q36 = q21[q17];
            q34 = q41[q36];
            q49 = q22[q17];
            q10 = (-1);
            q16 = 0;
            if (q49 == 0) {
                q13[q12] = 0;
                q11[q12] = q36;
                q12 += 1;
                if ((q34 == 0) || (q34 == 1) || (q34 == 2)) {
                    q13[q12] = (q34 + 1);
                    q11[q12] = q43[q36];
                    q12 += 1;
                    q16 = 1;
                }
                else {
                    if (q34 == 3) {
                        q1 = q37[q36];
                        if (q1 == (-1)) {
                            q13[q12] = 11;
                            q11[q12] = 0;
                            q12 += 1;
                        }
                        else {
                            q13[q12] = 4;
                            q11[q12] = q35[((q26 * 144) + q1)];
                            if (q7[q1] != q26) {
                                q13[q12] = 5;
                                q11[q12] = q9[((q26 * 144) + q1)];
                            }
                            q12 += 1;
                            if (q3[q1] == 1) {
                                q13[q12] = 6;
                                q11[q12] = 0;
                                q12 += 1;
                            }
                        }
                        q16 = 1;
                    }
                    else {
                        if (q34 == 4) {
                            q14 = q40[q36];
                            for (q1 = 0; q1 < 144; q1++) {
                                if (q8[((q14 * 144) + q1)] == 1) {
                                    q13[q12] = 4;
                                    q11[q12] = q35[((q26 * 144) + q1)];
                                    if (q7[q1] != q26) {
                                        q13[q12] = 5;
                                        q11[q12] = q9[((q26 * 144) + q1)];
                                    }
                                    q12 += 1;
                                }
                            }
                            q13[q12] = 12;
                            q11[q12] = q14;
                            q12 += 1;
                            q16 = 1;
                        }
                        else {
                            q22[q17] = 1;
                            q10 = q42[q36];
                            if (q34 == 8) {
                                q1 = ((3 * q36) + 1);
                                q13[q12] = 31;
                                q11[q12] = q35[((q26 * 144) + q1)];
                                q12 += 1;
                                q13[q12] = 31;
                                q11[q12] = q35[(((q26 * 144) + q1) + 1)];
                                q12 += 1;
                            }
                        }
                    }
                }
            }
            else {
                if (q49 == 1) {
                    if (q34 == 6) {
                        q1 = (3 * q36);
                        if (q3[q1] == 1) {
                            q13[q12] = 7;
                            q11[q12] = 0;
                            q12 += 1;
                        }
                        q13[q12] = 8;
                        q11[q12] = q35[((q26 * 144) + q1)];
                        q12 += 1;
                        q22[q17] = 2;
                        q10 = q46[q36];
                    }
                    else {
                        if (q34 == 7) {
                            q1 = q37[q36];
                            if (q1 == (-1)) {
                                q13[q12] = 11;
                                q11[q12] = 0;
                                q12 += 1;
                            }
                            else {
                                q13[q12] = 8;
                                q11[q12] = q35[((q26 * 144) + q1)];
                                if (q3[q1] == 1) {
                                    if (q7[q1] == q26) {
                                        q13[q12] = 9;
                                    }
                                    else {
                                        q13[q12] = 10;
                                        q11[q12] = q9[((q26 * 144) + q1)];
                                    }
                                }
                                q12 += 1;
                                q13[q12] = 3;
                                q11[q12] = 0;
                                q12 += 1;
                            }
                            q16 = 1;
                        }
                        else {
                            if (q34 == 8) {
                                q13[q12] = 9;
                                q11[q12] = q35[(((q26 * 144) + (3 * q36)) + 1)];
                                q12 += 1;
                                q22[q17] = 2;
                                q10 = q46[q36];
                            }
                            else {
                                if (q34 == 15) {
                                    q20[q17] = q12;
                                    q13[q12] = 20;
                                    q11[q12] = 0;
                                    q12 += 1;
                                    q22[q17] = 2;
                                    q10 = q46[q36];
                                }
                                else {
                                    if (q34 == 16) {
                                        q13[q12] = 22;
                                        q11[q12] = 0;
                                        q12 += 1;
                                        q22[q17] = 2;
                                        q10 = q46[q36];
                                    }
                                    else {
                                        if ((q34 == 5) || (q34 == 9) || (q34 == 14) || ((q34 >= 18) && (q34 <= 22))) {
                                            q22[q17] = 2;
                                            q10 = q46[q36];
                                        }
                                        else {
                                            q47 = 15;
                                            if (q34 == 11) {
                                                q47 = 16;
                                            }
                                            else {
                                                if (q34 == 12) {
                                                    q47 = 17;
                                                }
                                                else {
                                                    if (q34 == 13) {
                                                        q47 = 18;
                                                    }
                                                    else {
                                                        if (q34 == 17) {
                                                            q47 = 23;
                                                        }
                                                        else {
                                                            if (q34 == 23) {
                                                                q47 = 29;
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            q13[q12] = q47;
                                            q11[q12] = 0;
                                            q12 += 1;
                                            q16 = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                else {
                    if (q49 == 2) {
                        if ((q34 == 6) || (q34 == 16)) {
                            q16 = 1;
                        }
                        else {
                            if (q34 == 8) {
                                q13[q12] = 9;
                                q11[q12] = q35[(((q26 * 144) + (3 * q36)) + 2)];
                                q12 += 1;
                                q22[q17] = 3;
                                q10 = q39[q36];
                            }
                            else {
                                if (q34 == 15) {
                                    q19[q17] = q12;
                                    q13[q12] = 21;
                                    q11[q12] = 0;
                                    q12 += 1;
                                    q11[q20[q17]] = (q12 - q32[q26]);
                                    q22[q17] = 3;
                                    q10 = q39[q36];
                                }
                                else {
                                    q47 = 13;
                                    if (q34 == 9) {
                                        q47 = 14;
                                    }
                                    else {
                                        if (q34 == 14) {
                                            q47 = 19;
                                        }
                                        else {
                                            if ((q34 >= 18) && (q34 <= 22)) {
                                                q47 = (q34 + 6);
                                            }
                                        }
                                    }
                                    q13[q12] = q47;
                                    q11[q12] = 0;
                                    q12 += 1;
                                    q16 = 1;
                                }
                            }
                        }
                    }
                    else {
                        if (q34 == 15) {
                            q11[q19[q17]] = (q12 - q32[q26]);
                        }
                        q16 = 1;
                    }
                }
            }
            if (q16 == 1) {
                q18 -= 1;
            }
            else {
                if (q10 >= 0) {
                    q21[q18] = q10;
                    q22[q18] = 0;
                    q18 += 1;
                }
            }
        }
        q13[q12] = 30;
        q11[q12] = 0;
        q12 += 1;
        q27[q26] = (q12 - q32[q26]);
    }
    output.push(String(1));
    output.push(String(q38));
    output.push(String(q23));
    output.push(String(q5));
    output.push(String(q25));
    for (q1 = 0; q1 < 144; q1++) {
        if (q6[q1] == 1) {
            output.push(String(q1));
            output.push(String(q7[q1]));
            output.push(String(q3[q1]));
        }
    }
    for (q26 = 0; q26 < q25; q26++) {
        output.push(String(q31[q26]));
        output.push(String(q29[q26]));
        output.push(String(q28[q26]));
        for (q1 = 0; q1 < 144; q1++) {
            if ((q6[q1] == 1) && (q7[q1] == q26)) {
                output.push(String(q1));
            }
        }
        output.push(String(q24[q26]));
        for (q1 = 0; q1 < 144; q1++) {
            if (q8[((q26 * 144) + q1)] == 1) {
                output.push(String(q1));
            }
        }
        output.push(String(q27[q26]));
        for (q33 = 0; q33 < q27[q26]; q33++) {
            output.push(String(q13[(q32[q26] + q33)]));
            output.push(String(q11[(q32[q26] + q33)]));
        }
    }
    return output.join(" ");
}
