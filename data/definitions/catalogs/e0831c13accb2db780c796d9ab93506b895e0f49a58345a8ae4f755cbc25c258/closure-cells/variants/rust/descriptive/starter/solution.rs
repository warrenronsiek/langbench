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

pub fn compile_program(_line: &str) -> String { "UNSUPPORTED".to_string() }
