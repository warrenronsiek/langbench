pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut binding: i64 = 0;
    let mut binding_count: i64 = 0;
    let mut environment: i64 = 0;
    let mut error: i64 = 0;
    let mut finished: i64 = 0;
    let mut frame_count: i64 = 0;
    let mut frame_index: i64 = 0;
    let mut fuel: i64 = 0;
    let mut heap_count: i64 = 0;
    let mut heap_index: i64 = 0;
    let mut kind: i64 = 0;
    let mut lambda_node: i64 = 0;
    let mut left_number: i64 = 0;
    let mut left_value: i64 = 0;
    let mut local_environment: i64 = 0;
    let mut new_environment: i64 = 0;
    let mut new_first: i64 = 0;
    let mut new_kind: i64 = 0;
    let mut new_second: i64 = 0;
    let mut new_size: i64 = 0;
    let mut next_environment: i64 = 0;
    let mut next_node: i64 = 0;
    let mut node_count: i64 = 0;
    let mut node_index: i64 = 0;
    let mut payload: i64 = 0;
    let mut pending: i64 = 0;
    let mut phase: i64 = 0;
    let mut print_count: i64 = 0;
    let mut print_kind: i64 = 0;
    let mut print_value: i64 = 0;
    let mut result: i64 = 0;
    let mut right_number: i64 = 0;
    let mut right_value: i64 = 0;
    let mut section: i64 = 0;
    let mut trace_count: i64 = 0;
    let mut trace_index: i64 = 0;
    let mut value_count: i64 = 0;
    let mut node_kinds: Vec<i64> = vec![0; 48];
    let mut node_payloads: Vec<i64> = vec![0; 48];
    let mut node_left: Vec<i64> = vec![0; 48];
    let mut node_right: Vec<i64> = vec![0; 48];
    let mut node_extra: Vec<i64> = vec![0; 48];
    let mut value_kinds: Vec<i64> = vec![0; 1024];
    let mut value_first: Vec<i64> = vec![0; 1024];
    let mut value_second: Vec<i64> = vec![0; 1024];
    let mut value_environments: Vec<i64> = vec![0; 1024];
    let mut value_sizes: Vec<i64> = vec![0; 1024];
    let mut binding_names: Vec<i64> = vec![0; 1024];
    let mut binding_values: Vec<i64> = vec![0; 1024];
    let mut binding_parents: Vec<i64> = vec![0; 1024];
    let mut heap_values: Vec<i64> = vec![0; 32];
    let mut trace_values: Vec<i64> = vec![0; 300];
    let mut frame_nodes: Vec<i64> = vec![0; 512];
    let mut frame_environments: Vec<i64> = vec![0; 512];
    let mut frame_phases: Vec<i64> = vec![0; 512];
    let mut frame_saved_values: Vec<i64> = vec![0; 512];
    let mut frame_local_environments: Vec<i64> = vec![0; 512];
    let mut print_stack: Vec<i64> = vec![0; 64];
    node_count = tokens[(0) as usize];
    fuel = tokens[(1) as usize];
    for node_index in 0..node_count {
        node_kinds[(node_index) as usize] = tokens[((2 + (5 * node_index))) as usize];
        node_payloads[(node_index) as usize] = tokens[((3 + (5 * node_index))) as usize];
        node_left[(node_index) as usize] = tokens[((4 + (5 * node_index))) as usize];
        node_right[(node_index) as usize] = tokens[((5 + (5 * node_index))) as usize];
        node_extra[(node_index) as usize] = tokens[((6 + (5 * node_index))) as usize];
    }
    value_kinds[(0) as usize] = 2;
    value_sizes[(0) as usize] = 1;
    value_count = 1;
    binding_count = 0;
    heap_count = 0;
    trace_count = 0;
    frame_nodes[(0) as usize] = (node_count - 1);
    frame_environments[(0) as usize] = (-1);
    frame_count = 1;
    result = 0;
    error = 0;
    while ((frame_count > 0) && (error == 0)) {
        frame_index = (frame_count - 1);
        node_index = frame_nodes[(frame_index) as usize];
        kind = node_kinds[(node_index) as usize];
        payload = node_payloads[(node_index) as usize];
        environment = frame_environments[(frame_index) as usize];
        phase = frame_phases[(frame_index) as usize];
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
                            while ((binding >= 0) && (binding_names[(binding) as usize] != payload)) {
                                binding = binding_parents[(binding) as usize];
                            }
                            if (binding < 0) {
                                error = 2;
                            }
                            else {
                                result = binding_values[(binding) as usize];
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
                                frame_phases[(frame_index) as usize] = 1;
                                next_node = node_left[(node_index) as usize];
                                pending = 1;
                                if (kind == 8) {
                                    binding_names[(binding_count) as usize] = (payload % 8);
                                    binding_values[(binding_count) as usize] = 0;
                                    binding_parents[(binding_count) as usize] = environment;
                                    binding_count += 1;
                                    binding_names[(binding_count) as usize] = (payload / 8);
                                    binding_values[(binding_count) as usize] = 0;
                                    binding_parents[(binding_count) as usize] = (binding_count - 1);
                                    binding_count += 1;
                                    next_environment = (binding_count - 1);
                                    frame_local_environments[(frame_index) as usize] = next_environment;
                                }
                            }
                        }
                    }
                }
            }
        }
        else {
            if (phase == 1) {
                frame_phases[(frame_index) as usize] = 2;
                if (kind == 6) {
                    binding_names[(binding_count) as usize] = payload;
                    binding_values[(binding_count) as usize] = result;
                    binding_parents[(binding_count) as usize] = environment;
                    next_environment = binding_count;
                    binding_count += 1;
                    next_node = node_right[(node_index) as usize];
                    pending = 1;
                }
                else {
                    if (kind == 7) {
                        binding = environment;
                        while ((binding >= 0) && (binding_names[(binding) as usize] != payload)) {
                            binding = binding_parents[(binding) as usize];
                        }
                        if (binding < 0) {
                            error = 2;
                        }
                        else {
                            binding_values[(binding) as usize] = result;
                            result = 0;
                        }
                        finished = 1;
                    }
                    else {
                        if (kind == 8) {
                            local_environment = frame_local_environments[(frame_index) as usize];
                            binding_values[((local_environment - 1)) as usize] = result;
                            next_environment = local_environment;
                            next_node = node_right[(node_index) as usize];
                            pending = 1;
                        }
                        else {
                            if ((kind == 10) || (kind == 11)) {
                                if (value_kinds[(result) as usize] != 5) {
                                    error = 3;
                                }
                                else {
                                    if (kind == 10) {
                                        result = value_first[(result) as usize];
                                    }
                                    else {
                                        result = value_second[(result) as usize];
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
                                        heap_values[(heap_count) as usize] = result;
                                        new_kind = 4;
                                        new_first = heap_count;
                                        heap_count += 1;
                                    }
                                    finished = 1;
                                }
                                else {
                                    if (kind == 13) {
                                        if (value_kinds[(result) as usize] != 4) {
                                            error = 3;
                                        }
                                        else {
                                            result = heap_values[(value_first[(result) as usize]) as usize];
                                        }
                                        finished = 1;
                                    }
                                    else {
                                        if (kind == 15) {
                                            if (value_kinds[(result) as usize] != 1) {
                                                error = 3;
                                            }
                                            else {
                                                next_node = node_extra[(node_index) as usize];
                                                if (value_first[(result) as usize] == 1) {
                                                    next_node = node_right[(node_index) as usize];
                                                }
                                                pending = 1;
                                            }
                                        }
                                        else {
                                            if (kind == 17) {
                                                trace_values[(trace_count) as usize] = result;
                                                trace_count += 1;
                                                finished = 1;
                                            }
                                            else {
                                                if (kind == 23) {
                                                    if (value_kinds[(result) as usize] != 1) {
                                                        error = 3;
                                                    }
                                                    else {
                                                        new_kind = 1;
                                                        new_first = (1 - value_first[(result) as usize]);
                                                    }
                                                    finished = 1;
                                                }
                                                else {
                                                    frame_saved_values[(frame_index) as usize] = result;
                                                    next_node = node_right[(node_index) as usize];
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
                    frame_phases[(frame_index) as usize] = 3;
                    left_value = frame_saved_values[(frame_index) as usize];
                    right_value = result;
                    if ((kind == 6) || (kind == 15) || (kind == 16)) {
                        finished = 1;
                    }
                    else {
                        if (kind == 8) {
                            local_environment = frame_local_environments[(frame_index) as usize];
                            binding_values[(local_environment) as usize] = result;
                            next_environment = local_environment;
                            next_node = node_extra[(node_index) as usize];
                            pending = 1;
                        }
                        else {
                            if (kind == 5) {
                                if (value_kinds[(left_value) as usize] != 3) {
                                    error = 3;
                                }
                                else {
                                    lambda_node = value_first[(left_value) as usize];
                                    binding_names[(binding_count) as usize] = node_payloads[(lambda_node) as usize];
                                    binding_values[(binding_count) as usize] = right_value;
                                    binding_parents[(binding_count) as usize] = value_environments[(left_value) as usize];
                                    next_environment = binding_count;
                                    binding_count += 1;
                                    next_node = node_left[(lambda_node) as usize];
                                    pending = 1;
                                }
                            }
                            else {
                                if (kind == 9) {
                                    new_size = ((1 + value_sizes[(left_value) as usize]) + value_sizes[(right_value) as usize]);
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
                                        if (value_kinds[(left_value) as usize] != 4) {
                                            error = 3;
                                        }
                                        else {
                                            heap_values[(value_first[(left_value) as usize]) as usize] = right_value;
                                            result = 0;
                                        }
                                        finished = 1;
                                    }
                                    else {
                                        if ((value_kinds[(left_value) as usize] != 0) || (value_kinds[(right_value) as usize] != 0)) {
                                            error = 3;
                                        }
                                        else {
                                            left_number = value_first[(left_value) as usize];
                                            right_number = value_first[(right_value) as usize];
                                            new_kind = 0;
                                            if (kind == 18) {
                                                new_first = ((-1000)).max((1000).min((left_number + right_number)));
                                            }
                                            else {
                                                if (kind == 19) {
                                                    new_first = ((-1000)).max((1000).min((left_number - right_number)));
                                                }
                                                else {
                                                    if (kind == 20) {
                                                        new_first = ((-1000)).max((1000).min((left_number * right_number)));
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
            value_kinds[(value_count) as usize] = new_kind;
            value_first[(value_count) as usize] = new_first;
            value_second[(value_count) as usize] = new_second;
            value_environments[(value_count) as usize] = new_environment;
            value_sizes[(value_count) as usize] = new_size;
            result = value_count;
            value_count += 1;
        }
        if (finished == 1) {
            frame_count -= 1;
        }
        if ((pending == 1) && (error == 0)) {
            frame_nodes[(frame_count) as usize] = next_node;
            frame_environments[(frame_count) as usize] = next_environment;
            frame_phases[(frame_count) as usize] = 0;
            frame_saved_values[(frame_count) as usize] = 0;
            frame_local_environments[(frame_count) as usize] = 0;
            frame_count += 1;
        }
    }
    if (error == 0) {
        output.push(("OK").to_string());
    }
    else {
        output.push(("ERROR").to_string());
        if (error == 1) {
            output.push(("FUEL").to_string());
        }
        else {
            if (error == 2) {
                output.push(("UNBOUND").to_string());
            }
            else {
                if (error == 3) {
                    output.push(("TYPE").to_string());
                }
                else {
                    if (error == 4) {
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
    if (error == 0) {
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
                            output.push((value_first[(print_value) as usize]).to_string());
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

#[allow(unused_parens, unused_mut, unused_assignments, unused_variables)]
pub fn compile_program(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let q51: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut q0: i64 = 0;
    let mut q1: i64 = 0;
    let mut q5: i64 = 0;
    let mut q10: i64 = 0;
    let mut q12: i64 = 0;
    let mut q14: i64 = 0;
    let mut q15: i64 = 0;
    let mut q16: i64 = 0;
    let mut q17: i64 = 0;
    let mut q18: i64 = 0;
    let mut q23: i64 = 0;
    let mut q25: i64 = 0;
    let mut q26: i64 = 0;
    let mut q33: i64 = 0;
    let mut q34: i64 = 0;
    let mut q36: i64 = 0;
    let mut q38: i64 = 0;
    let mut q47: i64 = 0;
    let mut q48: i64 = 0;
    let mut q49: i64 = 0;
    let mut q50: i64 = 0;
    let mut q41: Vec<i64> = vec![0; 48];
    let mut q43: Vec<i64> = vec![0; 48];
    let mut q42: Vec<i64> = vec![0; 48];
    let mut q46: Vec<i64> = vec![0; 48];
    let mut q39: Vec<i64> = vec![0; 48];
    let mut q45: Vec<i64> = vec![0; 48];
    let mut q44: Vec<i64> = vec![0; 48];
    let mut q40: Vec<i64> = vec![0; 48];
    let mut q37: Vec<i64> = vec![0; 48];
    let mut q6: Vec<i64> = vec![0; 144];
    let mut q7: Vec<i64> = vec![0; 144];
    let mut q2: Vec<i64> = vec![0; 144];
    let mut q4: Vec<i64> = vec![0; 144];
    let mut q3: Vec<i64> = vec![0; 144];
    let mut q31: Vec<i64> = vec![0; 49];
    let mut q30: Vec<i64> = vec![0; 49];
    let mut q29: Vec<i64> = vec![0; 49];
    let mut q28: Vec<i64> = vec![0; 49];
    let mut q24: Vec<i64> = vec![0; 49];
    let mut q32: Vec<i64> = vec![0; 49];
    let mut q27: Vec<i64> = vec![0; 49];
    let mut q35: Vec<i64> = vec![0; 7056];
    let mut q9: Vec<i64> = vec![0; 7056];
    let mut q8: Vec<i64> = vec![0; 7056];
    let mut q13: Vec<i64> = vec![0; 1024];
    let mut q11: Vec<i64> = vec![0; 1024];
    let mut q21: Vec<i64> = vec![0; 64];
    let mut q22: Vec<i64> = vec![0; 64];
    let mut q20: Vec<i64> = vec![0; 64];
    let mut q19: Vec<i64> = vec![0; 64];
    q38 = q51[(0) as usize];
    q23 = q51[(1) as usize];
    for q36 in 0..q38 {
        q41[(q36) as usize] = q51[((2 + (5 * q36))) as usize];
        q43[(q36) as usize] = q51[((3 + (5 * q36))) as usize];
        q42[(q36) as usize] = q51[((4 + (5 * q36))) as usize];
        q46[(q36) as usize] = q51[((5 + (5 * q36))) as usize];
        q39[(q36) as usize] = q51[((6 + (5 * q36))) as usize];
        q45[(q36) as usize] = (-1);
        q40[(q36) as usize] = (-1);
        q37[(q36) as usize] = (-1);
    }
    for q36 in 0..q38 {
        if (q42[(q36) as usize] >= 0) {
            q45[(q42[(q36) as usize]) as usize] = q36;
        }
        if (q46[(q36) as usize] >= 0) {
            q45[(q46[(q36) as usize]) as usize] = q36;
        }
        if (q39[(q36) as usize] >= 0) {
            q45[(q39[(q36) as usize]) as usize] = q36;
        }
    }
    q25 = 1;
    q31[(0) as usize] = (-1);
    q29[(0) as usize] = (-1);
    q30[(0) as usize] = (-1);
    for q36 in 0..q38 {
        if (q41[(q36) as usize] == 4) {
            q40[(q36) as usize] = q25;
            q31[(q25) as usize] = q36;
            q29[(q25) as usize] = (3 * q36);
            q25 += 1;
        }
    }
    for q36 in 0..q38 {
        q0 = q45[(q36) as usize];
        q48 = 0;
        while (q0 >= 0) {
            if (q41[(q0) as usize] == 4) {
                q48 = q40[(q0) as usize];
                break;
            }
            q0 = q45[(q0) as usize];
        }
        q44[(q36) as usize] = q48;
        if (q41[(q36) as usize] == 4) {
            q1 = (3 * q36);
            q6[(q1) as usize] = 1;
            q7[(q1) as usize] = q40[(q36) as usize];
            q30[(q40[(q36) as usize]) as usize] = q48;
        }
        else {
            if (q41[(q36) as usize] == 6) {
                q1 = (3 * q36);
                q6[(q1) as usize] = 1;
                q7[(q1) as usize] = q48;
            }
            else {
                if (q41[(q36) as usize] == 8) {
                    q1 = ((3 * q36) + 1);
                    q6[(q1) as usize] = 1;
                    q6[((q1 + 1)) as usize] = 1;
                    q7[(q1) as usize] = q48;
                    q7[((q1 + 1)) as usize] = q48;
                    q3[(q1) as usize] = 1;
                    q3[((q1 + 1)) as usize] = 1;
                }
            }
        }
    }
    for q36 in 0..q38 {
        if ((q41[(q36) as usize] != 3) && (q41[(q36) as usize] != 7)) {
            continue;
        }
        q15 = q36;
        q0 = q45[(q36) as usize];
        q1 = (-1);
        while ((q0 >= 0) && (q1 == (-1))) {
            if (q41[(q0) as usize] == 4) {
                if (q43[(q0) as usize] == q43[(q36) as usize]) {
                    q1 = (3 * q0);
                }
            }
            else {
                if (q41[(q0) as usize] == 6) {
                    if ((q15 == q46[(q0) as usize]) && (q43[(q0) as usize] == q43[(q36) as usize])) {
                        q1 = (3 * q0);
                    }
                }
                else {
                    if (q41[(q0) as usize] == 8) {
                        if ((q43[(q0) as usize] % 8) == q43[(q36) as usize]) {
                            q1 = ((3 * q0) + 1);
                        }
                        else {
                            if ((q43[(q0) as usize] / 8) == q43[(q36) as usize]) {
                                q1 = ((3 * q0) + 2);
                            }
                        }
                    }
                }
            }
            q15 = q0;
            q0 = q45[(q0) as usize];
        }
        q37[(q36) as usize] = q1;
        if (q1 >= 0) {
            if (q41[(q36) as usize] == 7) {
                q2[(q1) as usize] = 1;
            }
            q48 = q44[(q36) as usize];
            while (q48 != q7[(q1) as usize]) {
                q8[(((q48 * 144) + q1)) as usize] = 1;
                q4[(q1) as usize] = 1;
                q48 = q30[(q48) as usize];
            }
        }
    }
    q5 = 0;
    for q1 in 0..144 {
        if (q6[(q1) as usize] == 1) {
            q5 += 1;
            if ((q2[(q1) as usize] == 1) && (q4[(q1) as usize] == 1)) {
                q3[(q1) as usize] = 1;
            }
        }
    }
    for q26 in 0..q25 {
        for q1 in 0..144 {
            if ((q6[(q1) as usize] == 1) && (q7[(q1) as usize] == q26)) {
                q35[(((q26 * 144) + q1)) as usize] = q28[(q26) as usize];
                q28[(q26) as usize] += 1;
            }
            if (q8[(((q26 * 144) + q1)) as usize] == 1) {
                q9[(((q26 * 144) + q1)) as usize] = q24[(q26) as usize];
                q24[(q26) as usize] += 1;
            }
        }
    }
    q12 = 0;
    for q26 in 0..q25 {
        q32[(q26) as usize] = q12;
        q50 = (q38 - 1);
        if (q26 > 0) {
            q50 = q42[(q31[(q26) as usize]) as usize];
        }
        q18 = 1;
        q21[(0) as usize] = q50;
        q22[(0) as usize] = 0;
        while (q18 > 0) {
            q17 = (q18 - 1);
            q36 = q21[(q17) as usize];
            q34 = q41[(q36) as usize];
            q49 = q22[(q17) as usize];
            q10 = (-1);
            q16 = 0;
            if (q49 == 0) {
                q13[(q12) as usize] = 0;
                q11[(q12) as usize] = q36;
                q12 += 1;
                if ((q34 == 0) || (q34 == 1) || (q34 == 2)) {
                    q13[(q12) as usize] = (q34 + 1);
                    q11[(q12) as usize] = q43[(q36) as usize];
                    q12 += 1;
                    q16 = 1;
                }
                else {
                    if (q34 == 3) {
                        q1 = q37[(q36) as usize];
                        if (q1 == (-1)) {
                            q13[(q12) as usize] = 11;
                            q11[(q12) as usize] = 0;
                            q12 += 1;
                        }
                        else {
                            q13[(q12) as usize] = 4;
                            q11[(q12) as usize] = q35[(((q26 * 144) + q1)) as usize];
                            if (q7[(q1) as usize] != q26) {
                                q13[(q12) as usize] = 5;
                                q11[(q12) as usize] = q9[(((q26 * 144) + q1)) as usize];
                            }
                            q12 += 1;
                            if (q3[(q1) as usize] == 1) {
                                q13[(q12) as usize] = 6;
                                q11[(q12) as usize] = 0;
                                q12 += 1;
                            }
                        }
                        q16 = 1;
                    }
                    else {
                        if (q34 == 4) {
                            q14 = q40[(q36) as usize];
                            for q1 in 0..144 {
                                if (q8[(((q14 * 144) + q1)) as usize] == 1) {
                                    q13[(q12) as usize] = 4;
                                    q11[(q12) as usize] = q35[(((q26 * 144) + q1)) as usize];
                                    if (q7[(q1) as usize] != q26) {
                                        q13[(q12) as usize] = 5;
                                        q11[(q12) as usize] = q9[(((q26 * 144) + q1)) as usize];
                                    }
                                    q12 += 1;
                                }
                            }
                            q13[(q12) as usize] = 12;
                            q11[(q12) as usize] = q14;
                            q12 += 1;
                            q16 = 1;
                        }
                        else {
                            q22[(q17) as usize] = 1;
                            q10 = q42[(q36) as usize];
                            if (q34 == 8) {
                                q1 = ((3 * q36) + 1);
                                q13[(q12) as usize] = 31;
                                q11[(q12) as usize] = q35[(((q26 * 144) + q1)) as usize];
                                q12 += 1;
                                q13[(q12) as usize] = 31;
                                q11[(q12) as usize] = q35[((((q26 * 144) + q1) + 1)) as usize];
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
                        if (q3[(q1) as usize] == 1) {
                            q13[(q12) as usize] = 7;
                            q11[(q12) as usize] = 0;
                            q12 += 1;
                        }
                        q13[(q12) as usize] = 8;
                        q11[(q12) as usize] = q35[(((q26 * 144) + q1)) as usize];
                        q12 += 1;
                        q22[(q17) as usize] = 2;
                        q10 = q46[(q36) as usize];
                    }
                    else {
                        if (q34 == 7) {
                            q1 = q37[(q36) as usize];
                            if (q1 == (-1)) {
                                q13[(q12) as usize] = 11;
                                q11[(q12) as usize] = 0;
                                q12 += 1;
                            }
                            else {
                                q13[(q12) as usize] = 8;
                                q11[(q12) as usize] = q35[(((q26 * 144) + q1)) as usize];
                                if (q3[(q1) as usize] == 1) {
                                    if (q7[(q1) as usize] == q26) {
                                        q13[(q12) as usize] = 9;
                                    }
                                    else {
                                        q13[(q12) as usize] = 10;
                                        q11[(q12) as usize] = q9[(((q26 * 144) + q1)) as usize];
                                    }
                                }
                                q12 += 1;
                                q13[(q12) as usize] = 3;
                                q11[(q12) as usize] = 0;
                                q12 += 1;
                            }
                            q16 = 1;
                        }
                        else {
                            if (q34 == 8) {
                                q13[(q12) as usize] = 9;
                                q11[(q12) as usize] = q35[((((q26 * 144) + (3 * q36)) + 1)) as usize];
                                q12 += 1;
                                q22[(q17) as usize] = 2;
                                q10 = q46[(q36) as usize];
                            }
                            else {
                                if (q34 == 15) {
                                    q20[(q17) as usize] = q12;
                                    q13[(q12) as usize] = 20;
                                    q11[(q12) as usize] = 0;
                                    q12 += 1;
                                    q22[(q17) as usize] = 2;
                                    q10 = q46[(q36) as usize];
                                }
                                else {
                                    if (q34 == 16) {
                                        q13[(q12) as usize] = 22;
                                        q11[(q12) as usize] = 0;
                                        q12 += 1;
                                        q22[(q17) as usize] = 2;
                                        q10 = q46[(q36) as usize];
                                    }
                                    else {
                                        if ((q34 == 5) || (q34 == 9) || (q34 == 14) || ((q34 >= 18) && (q34 <= 22))) {
                                            q22[(q17) as usize] = 2;
                                            q10 = q46[(q36) as usize];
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
                                            q13[(q12) as usize] = q47;
                                            q11[(q12) as usize] = 0;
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
                                q13[(q12) as usize] = 9;
                                q11[(q12) as usize] = q35[((((q26 * 144) + (3 * q36)) + 2)) as usize];
                                q12 += 1;
                                q22[(q17) as usize] = 3;
                                q10 = q39[(q36) as usize];
                            }
                            else {
                                if (q34 == 15) {
                                    q19[(q17) as usize] = q12;
                                    q13[(q12) as usize] = 21;
                                    q11[(q12) as usize] = 0;
                                    q12 += 1;
                                    q11[(q20[(q17) as usize]) as usize] = (q12 - q32[(q26) as usize]);
                                    q22[(q17) as usize] = 3;
                                    q10 = q39[(q36) as usize];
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
                                    q13[(q12) as usize] = q47;
                                    q11[(q12) as usize] = 0;
                                    q12 += 1;
                                    q16 = 1;
                                }
                            }
                        }
                    }
                    else {
                        if (q34 == 15) {
                            q11[(q19[(q17) as usize]) as usize] = (q12 - q32[(q26) as usize]);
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
                    q21[(q18) as usize] = q10;
                    q22[(q18) as usize] = 0;
                    q18 += 1;
                }
            }
        }
        q13[(q12) as usize] = 30;
        q11[(q12) as usize] = 0;
        q12 += 1;
        q27[(q26) as usize] = (q12 - q32[(q26) as usize]);
    }
    output.push((1).to_string());
    output.push((q38).to_string());
    output.push((q23).to_string());
    output.push((q5).to_string());
    output.push((q25).to_string());
    for q1 in 0..144 {
        if (q6[(q1) as usize] == 1) {
            output.push((q1).to_string());
            output.push((q7[(q1) as usize]).to_string());
            output.push((q3[(q1) as usize]).to_string());
        }
    }
    for q26 in 0..q25 {
        output.push((q31[(q26) as usize]).to_string());
        output.push((q29[(q26) as usize]).to_string());
        output.push((q28[(q26) as usize]).to_string());
        for q1 in 0..144 {
            if ((q6[(q1) as usize] == 1) && (q7[(q1) as usize] == q26)) {
                output.push((q1).to_string());
            }
        }
        output.push((q24[(q26) as usize]).to_string());
        for q1 in 0..144 {
            if (q8[(((q26 * 144) + q1)) as usize] == 1) {
                output.push((q1).to_string());
            }
        }
        output.push((q27[(q26) as usize]).to_string());
        for q33 in 0..q27[(q26) as usize] {
            output.push((q13[((q32[(q26) as usize] + q33)) as usize]).to_string());
            output.push((q11[((q32[(q26) as usize] + q33)) as usize]).to_string());
        }
    }
    output.join(" ")
}
