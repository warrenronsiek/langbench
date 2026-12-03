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
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut ancestor: i64 = 0;
    let mut binding: i64 = 0;
    let mut binding_count: i64 = 0;
    let mut child: i64 = 0;
    let mut code_count: i64 = 0;
    let mut created_function: i64 = 0;
    let mut descendant: i64 = 0;
    let mut finished: i64 = 0;
    let mut frame: i64 = 0;
    let mut frame_count: i64 = 0;
    let mut fuel: i64 = 0;
    let mut function_count: i64 = 0;
    let mut function_index: i64 = 0;
    let mut instruction: i64 = 0;
    let mut kind: i64 = 0;
    let mut node: i64 = 0;
    let mut node_count: i64 = 0;
    let mut operation: i64 = 0;
    let mut owner: i64 = 0;
    let mut phase: i64 = 0;
    let mut root_node: i64 = 0;
    let mut node_kind: Vec<i64> = vec![0; 48];
    let mut node_name: Vec<i64> = vec![0; 48];
    let mut node_left: Vec<i64> = vec![0; 48];
    let mut node_right: Vec<i64> = vec![0; 48];
    let mut node_extra: Vec<i64> = vec![0; 48];
    let mut node_parent: Vec<i64> = vec![0; 48];
    let mut node_owner: Vec<i64> = vec![0; 48];
    let mut node_function: Vec<i64> = vec![0; 48];
    let mut node_binding: Vec<i64> = vec![0; 48];
    let mut binding_exists: Vec<i64> = vec![0; 144];
    let mut binding_owner: Vec<i64> = vec![0; 144];
    let mut binding_assigned: Vec<i64> = vec![0; 144];
    let mut binding_captured: Vec<i64> = vec![0; 144];
    let mut binding_boxed: Vec<i64> = vec![0; 144];
    let mut function_source: Vec<i64> = vec![0; 49];
    let mut function_parent: Vec<i64> = vec![0; 49];
    let mut function_parameter: Vec<i64> = vec![0; 49];
    let mut function_locals: Vec<i64> = vec![0; 49];
    let mut function_captures: Vec<i64> = vec![0; 49];
    let mut function_start: Vec<i64> = vec![0; 49];
    let mut function_length: Vec<i64> = vec![0; 49];
    let mut local_slot: Vec<i64> = vec![0; 7056];
    let mut capture_slot: Vec<i64> = vec![0; 7056];
    let mut capture_flag: Vec<i64> = vec![0; 7056];
    let mut code_op: Vec<i64> = vec![0; 1024];
    let mut code_arg: Vec<i64> = vec![0; 1024];
    let mut frame_node: Vec<i64> = vec![0; 64];
    let mut frame_phase: Vec<i64> = vec![0; 64];
    let mut frame_jump: Vec<i64> = vec![0; 64];
    let mut frame_end_jump: Vec<i64> = vec![0; 64];
    node_count = tokens[(0) as usize];
    fuel = tokens[(1) as usize];
    for node in 0..node_count {
        node_kind[(node) as usize] = tokens[((2 + (5 * node))) as usize];
        node_name[(node) as usize] = tokens[((3 + (5 * node))) as usize];
        node_left[(node) as usize] = tokens[((4 + (5 * node))) as usize];
        node_right[(node) as usize] = tokens[((5 + (5 * node))) as usize];
        node_extra[(node) as usize] = tokens[((6 + (5 * node))) as usize];
        node_parent[(node) as usize] = (-1);
        node_function[(node) as usize] = (-1);
        node_binding[(node) as usize] = (-1);
    }
    for node in 0..node_count {
        if (node_left[(node) as usize] >= 0) {
            node_parent[(node_left[(node) as usize]) as usize] = node;
        }
        if (node_right[(node) as usize] >= 0) {
            node_parent[(node_right[(node) as usize]) as usize] = node;
        }
        if (node_extra[(node) as usize] >= 0) {
            node_parent[(node_extra[(node) as usize]) as usize] = node;
        }
    }
    function_count = 1;
    function_source[(0) as usize] = (-1);
    function_parameter[(0) as usize] = (-1);
    function_parent[(0) as usize] = (-1);
    for node in 0..node_count {
        if (node_kind[(node) as usize] == 4) {
            node_function[(node) as usize] = function_count;
            function_source[(function_count) as usize] = node;
            function_parameter[(function_count) as usize] = (3 * node);
            function_count += 1;
        }
    }
    for node in 0..node_count {
        ancestor = node_parent[(node) as usize];
        owner = 0;
        while (ancestor >= 0) {
            if (node_kind[(ancestor) as usize] == 4) {
                owner = node_function[(ancestor) as usize];
                break;
            }
            ancestor = node_parent[(ancestor) as usize];
        }
        node_owner[(node) as usize] = owner;
        if (node_kind[(node) as usize] == 4) {
            binding = (3 * node);
            binding_exists[(binding) as usize] = 1;
            binding_owner[(binding) as usize] = node_function[(node) as usize];
            function_parent[(node_function[(node) as usize]) as usize] = owner;
        }
        else {
            if (node_kind[(node) as usize] == 6) {
                binding = (3 * node);
                binding_exists[(binding) as usize] = 1;
                binding_owner[(binding) as usize] = owner;
            }
            else {
                if (node_kind[(node) as usize] == 8) {
                    binding = ((3 * node) + 1);
                    binding_exists[(binding) as usize] = 1;
                    binding_exists[((binding + 1)) as usize] = 1;
                    binding_owner[(binding) as usize] = owner;
                    binding_owner[((binding + 1)) as usize] = owner;
                    binding_boxed[(binding) as usize] = 1;
                    binding_boxed[((binding + 1)) as usize] = 1;
                }
            }
        }
    }
    for node in 0..node_count {
        if ((node_kind[(node) as usize] != 3) && (node_kind[(node) as usize] != 7)) {
            continue;
        }
        descendant = node;
        ancestor = node_parent[(node) as usize];
        binding = (-1);
        while ((ancestor >= 0) && (binding == (-1))) {
            if (node_kind[(ancestor) as usize] == 4) {
                if (node_name[(ancestor) as usize] == node_name[(node) as usize]) {
                    binding = (3 * ancestor);
                }
            }
            else {
                if (node_kind[(ancestor) as usize] == 6) {
                    if ((descendant == node_right[(ancestor) as usize]) && (node_name[(ancestor) as usize] == node_name[(node) as usize])) {
                        binding = (3 * ancestor);
                    }
                }
                else {
                    if (node_kind[(ancestor) as usize] == 8) {
                        if ((node_name[(ancestor) as usize] % 8) == node_name[(node) as usize]) {
                            binding = ((3 * ancestor) + 1);
                        }
                        else {
                            if ((node_name[(ancestor) as usize] / 8) == node_name[(node) as usize]) {
                                binding = ((3 * ancestor) + 2);
                            }
                        }
                    }
                }
            }
            descendant = ancestor;
            ancestor = node_parent[(ancestor) as usize];
        }
        node_binding[(node) as usize] = binding;
        if (binding >= 0) {
            if (node_kind[(node) as usize] == 7) {
                binding_assigned[(binding) as usize] = 1;
            }
            owner = node_owner[(node) as usize];
            while (owner != binding_owner[(binding) as usize]) {
                capture_flag[(((owner * 144) + binding)) as usize] = 1;
                binding_captured[(binding) as usize] = 1;
                owner = function_parent[(owner) as usize];
            }
        }
    }
    binding_count = 0;
    for binding in 0..144 {
        if (binding_exists[(binding) as usize] == 1) {
            binding_count += 1;
            if ((binding_assigned[(binding) as usize] == 1) && (binding_captured[(binding) as usize] == 1)) {
                binding_boxed[(binding) as usize] = 1;
            }
        }
    }
    for function_index in 0..function_count {
        for binding in 0..144 {
            if ((binding_exists[(binding) as usize] == 1) && (binding_owner[(binding) as usize] == function_index)) {
                local_slot[(((function_index * 144) + binding)) as usize] = function_locals[(function_index) as usize];
                function_locals[(function_index) as usize] += 1;
            }
            if (capture_flag[(((function_index * 144) + binding)) as usize] == 1) {
                capture_slot[(((function_index * 144) + binding)) as usize] = function_captures[(function_index) as usize];
                function_captures[(function_index) as usize] += 1;
            }
        }
    }
    code_count = 0;
    for function_index in 0..function_count {
        function_start[(function_index) as usize] = code_count;
        root_node = (node_count - 1);
        if (function_index > 0) {
            root_node = node_left[(function_source[(function_index) as usize]) as usize];
        }
        frame_count = 1;
        frame_node[(0) as usize] = root_node;
        frame_phase[(0) as usize] = 0;
        while (frame_count > 0) {
            frame = (frame_count - 1);
            node = frame_node[(frame) as usize];
            kind = node_kind[(node) as usize];
            phase = frame_phase[(frame) as usize];
            child = (-1);
            finished = 0;
            if (phase == 0) {
                code_op[(code_count) as usize] = 0;
                code_arg[(code_count) as usize] = node;
                code_count += 1;
                if ((kind == 0) || (kind == 1) || (kind == 2)) {
                    code_op[(code_count) as usize] = (kind + 1);
                    code_arg[(code_count) as usize] = node_name[(node) as usize];
                    code_count += 1;
                    finished = 1;
                }
                else {
                    if (kind == 3) {
                        binding = node_binding[(node) as usize];
                        if (binding == (-1)) {
                            code_op[(code_count) as usize] = 11;
                            code_arg[(code_count) as usize] = 0;
                            code_count += 1;
                        }
                        else {
                            code_op[(code_count) as usize] = 4;
                            code_arg[(code_count) as usize] = local_slot[(((function_index * 144) + binding)) as usize];
                            if (binding_owner[(binding) as usize] != function_index) {
                                code_op[(code_count) as usize] = 5;
                                code_arg[(code_count) as usize] = capture_slot[(((function_index * 144) + binding)) as usize];
                            }
                            code_count += 1;
                            if (binding_boxed[(binding) as usize] == 1) {
                                code_op[(code_count) as usize] = 6;
                                code_arg[(code_count) as usize] = 0;
                                code_count += 1;
                            }
                        }
                        finished = 1;
                    }
                    else {
                        if (kind == 4) {
                            created_function = node_function[(node) as usize];
                            for binding in 0..144 {
                                if (capture_flag[(((created_function * 144) + binding)) as usize] == 1) {
                                    code_op[(code_count) as usize] = 4;
                                    code_arg[(code_count) as usize] = local_slot[(((function_index * 144) + binding)) as usize];
                                    if (binding_owner[(binding) as usize] != function_index) {
                                        code_op[(code_count) as usize] = 5;
                                        code_arg[(code_count) as usize] = capture_slot[(((function_index * 144) + binding)) as usize];
                                    }
                                    code_count += 1;
                                }
                            }
                            code_op[(code_count) as usize] = 12;
                            code_arg[(code_count) as usize] = created_function;
                            code_count += 1;
                            finished = 1;
                        }
                        else {
                            frame_phase[(frame) as usize] = 1;
                            child = node_left[(node) as usize];
                            if (kind == 8) {
                                binding = ((3 * node) + 1);
                                code_op[(code_count) as usize] = 31;
                                code_arg[(code_count) as usize] = local_slot[(((function_index * 144) + binding)) as usize];
                                code_count += 1;
                                code_op[(code_count) as usize] = 31;
                                code_arg[(code_count) as usize] = local_slot[((((function_index * 144) + binding) + 1)) as usize];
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
                        if (binding_boxed[(binding) as usize] == 1) {
                            code_op[(code_count) as usize] = 7;
                            code_arg[(code_count) as usize] = 0;
                            code_count += 1;
                        }
                        code_op[(code_count) as usize] = 8;
                        code_arg[(code_count) as usize] = local_slot[(((function_index * 144) + binding)) as usize];
                        code_count += 1;
                        frame_phase[(frame) as usize] = 2;
                        child = node_right[(node) as usize];
                    }
                    else {
                        if (kind == 7) {
                            binding = node_binding[(node) as usize];
                            if (binding == (-1)) {
                                code_op[(code_count) as usize] = 11;
                                code_arg[(code_count) as usize] = 0;
                                code_count += 1;
                            }
                            else {
                                code_op[(code_count) as usize] = 8;
                                code_arg[(code_count) as usize] = local_slot[(((function_index * 144) + binding)) as usize];
                                if (binding_boxed[(binding) as usize] == 1) {
                                    if (binding_owner[(binding) as usize] == function_index) {
                                        code_op[(code_count) as usize] = 9;
                                    }
                                    else {
                                        code_op[(code_count) as usize] = 10;
                                        code_arg[(code_count) as usize] = capture_slot[(((function_index * 144) + binding)) as usize];
                                    }
                                }
                                code_count += 1;
                                code_op[(code_count) as usize] = 3;
                                code_arg[(code_count) as usize] = 0;
                                code_count += 1;
                            }
                            finished = 1;
                        }
                        else {
                            if (kind == 8) {
                                code_op[(code_count) as usize] = 9;
                                code_arg[(code_count) as usize] = local_slot[((((function_index * 144) + (3 * node)) + 1)) as usize];
                                code_count += 1;
                                frame_phase[(frame) as usize] = 2;
                                child = node_right[(node) as usize];
                            }
                            else {
                                if (kind == 15) {
                                    frame_jump[(frame) as usize] = code_count;
                                    code_op[(code_count) as usize] = 20;
                                    code_arg[(code_count) as usize] = 0;
                                    code_count += 1;
                                    frame_phase[(frame) as usize] = 2;
                                    child = node_right[(node) as usize];
                                }
                                else {
                                    if (kind == 16) {
                                        code_op[(code_count) as usize] = 22;
                                        code_arg[(code_count) as usize] = 0;
                                        code_count += 1;
                                        frame_phase[(frame) as usize] = 2;
                                        child = node_right[(node) as usize];
                                    }
                                    else {
                                        if ((kind == 5) || (kind == 9) || (kind == 14) || ((kind >= 18) && (kind <= 22))) {
                                            frame_phase[(frame) as usize] = 2;
                                            child = node_right[(node) as usize];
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
                                            code_op[(code_count) as usize] = operation;
                                            code_arg[(code_count) as usize] = 0;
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
                                code_op[(code_count) as usize] = 9;
                                code_arg[(code_count) as usize] = local_slot[((((function_index * 144) + (3 * node)) + 2)) as usize];
                                code_count += 1;
                                frame_phase[(frame) as usize] = 3;
                                child = node_extra[(node) as usize];
                            }
                            else {
                                if (kind == 15) {
                                    frame_end_jump[(frame) as usize] = code_count;
                                    code_op[(code_count) as usize] = 21;
                                    code_arg[(code_count) as usize] = 0;
                                    code_count += 1;
                                    code_arg[(frame_jump[(frame) as usize]) as usize] = (code_count - function_start[(function_index) as usize]);
                                    frame_phase[(frame) as usize] = 3;
                                    child = node_extra[(node) as usize];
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
                                    code_op[(code_count) as usize] = operation;
                                    code_arg[(code_count) as usize] = 0;
                                    code_count += 1;
                                    finished = 1;
                                }
                            }
                        }
                    }
                    else {
                        if (kind == 15) {
                            code_arg[(frame_end_jump[(frame) as usize]) as usize] = (code_count - function_start[(function_index) as usize]);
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
                    frame_node[(frame_count) as usize] = child;
                    frame_phase[(frame_count) as usize] = 0;
                    frame_count += 1;
                }
            }
        }
        code_op[(code_count) as usize] = 30;
        code_arg[(code_count) as usize] = 0;
        code_count += 1;
        function_length[(function_index) as usize] = (code_count - function_start[(function_index) as usize]);
    }
    output.push((1).to_string());
    output.push((node_count).to_string());
    output.push((fuel).to_string());
    output.push((binding_count).to_string());
    output.push((function_count).to_string());
    for binding in 0..144 {
        if (binding_exists[(binding) as usize] == 1) {
            output.push((binding).to_string());
            output.push((binding_owner[(binding) as usize]).to_string());
            output.push((binding_boxed[(binding) as usize]).to_string());
        }
    }
    for function_index in 0..function_count {
        output.push((function_source[(function_index) as usize]).to_string());
        output.push((function_parameter[(function_index) as usize]).to_string());
        output.push((function_locals[(function_index) as usize]).to_string());
        for binding in 0..144 {
            if ((binding_exists[(binding) as usize] == 1) && (binding_owner[(binding) as usize] == function_index)) {
                output.push((binding).to_string());
            }
        }
        output.push((function_captures[(function_index) as usize]).to_string());
        for binding in 0..144 {
            if (capture_flag[(((function_index * 144) + binding)) as usize] == 1) {
                output.push((binding).to_string());
            }
        }
        output.push((function_length[(function_index) as usize]).to_string());
        for instruction in 0..function_length[(function_index) as usize] {
            output.push((code_op[((function_start[(function_index) as usize] + instruction)) as usize]).to_string());
            output.push((code_arg[((function_start[(function_index) as usize] + instruction)) as usize]).to_string());
        }
    }
    output.join(" ")
}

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

pub fn solve_control(_line: &str) -> String { "UNSUPPORTED".to_string() }
pub fn compile_control(_line: &str) -> String { "UNSUPPORTED".to_string() }
pub fn run_control_ir(_ir: &str, _inputs: &str) -> String { "UNSUPPORTED".to_string() }
