// Public legacy regex engine. One input line encodes independent match input.
// Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
// BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
// bytecode and uses ordered backtracking. Search tries starts left to right;
// mode1 accepts only a full-string match. Existing match spans are observable.
// The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
// unknown operators fail. No external regular-expression package is used.
pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut active_node: i64 = 0;
    let mut argument: i64 = 0;
    let mut base: i64 = 0;
    let mut branch: i64 = 0;
    let mut capture_index: i64 = 0;
    let mut copies: i64 = 0;
    let mut copy_index: i64 = 0;
    let mut copy_node: i64 = 0;
    let mut copy_start: i64 = 0;
    let mut cursor: i64 = 0;
    let mut destination: i64 = 0;
    let mut failed: i64 = 0;
    let mut found: i64 = 0;
    let mut frame: i64 = 0;
    let mut high: i64 = 0;
    let mut history_group: i64 = 0;
    let mut input_offset: i64 = 0;
    let mut instruction_index: i64 = 0;
    let mut kind: i64 = 0;
    let mut left: i64 = 0;
    let mut location: i64 = 0;
    let mut match_end: i64 = 0;
    let mut match_start: i64 = 0;
    let mut mode: i64 = 0;
    let mut node_count: i64 = 0;
    let mut node_index: i64 = 0;
    let mut operation: i64 = 0;
    let mut outcome: i64 = 0;
    let mut pc: i64 = 0;
    let mut right: i64 = 0;
    let mut search_start: i64 = 0;
    let mut slot: i64 = 0;
    let mut source: i64 = 0;
    let mut source_base: i64 = 0;
    let mut succeeded: i64 = 0;
    let mut text_index: i64 = 0;
    let mut text_length: i64 = 0;
    let mut write_position: i64 = 0;
    let mut text_values: Vec<i64> = vec![0; 16];
    let mut node_kind: Vec<i64> = vec![0; 32];
    let mut node_left: Vec<i64> = vec![0; 32];
    let mut node_right: Vec<i64> = vec![0; 32];
    let mut node_high: Vec<i64> = vec![0; 32];
    let mut node_greedy: Vec<i64> = vec![0; 32];
    let mut code_op: Vec<i64> = vec![0; 16416];
    let mut code_x: Vec<i64> = vec![0; 16416];
    let mut code_y: Vec<i64> = vec![0; 16416];
    let mut code_size: Vec<i64> = vec![0; 32];
    let mut frame_node: Vec<i64> = vec![0; 3];
    let mut frame_pc: Vec<i64> = vec![0; 3];
    let mut frame_cursor: Vec<i64> = vec![0; 3];
    let mut frame_caps: Vec<i64> = vec![0; 18];
    let mut frame_stack: Vec<i64> = vec![0; 3];
    let mut saved_pc: Vec<i64> = vec![0; 768];
    let mut saved_cursor: Vec<i64> = vec![0; 768];
    let mut saved_caps: Vec<i64> = vec![0; 4608];
    let mut answer_caps: Vec<i64> = vec![0; 6];
    mode = tokens[(0) as usize];
    text_length = tokens[(1) as usize];
    for text_index in 0..text_length {
        text_values[(text_index) as usize] = tokens[((2 + text_index)) as usize];
    }
    node_count = tokens[((2 + text_length)) as usize];
    for node_index in 0..node_count {
        input_offset = ((3 + text_length) + (5 * node_index));
        node_kind[(node_index) as usize] = tokens[(input_offset) as usize];
        node_left[(node_index) as usize] = tokens[((input_offset + 1)) as usize];
        node_right[(node_index) as usize] = tokens[((input_offset + 2)) as usize];
        node_high[(node_index) as usize] = tokens[((input_offset + 3)) as usize];
        node_greedy[(node_index) as usize] = tokens[((input_offset + 4)) as usize];
        kind = node_kind[(node_index) as usize];
        left = node_left[(node_index) as usize];
        right = node_right[(node_index) as usize];
        high = node_high[(node_index) as usize];
        base = (513 * node_index);
        write_position = 0;
        copy_node = (-1);
        copies = 0;
        if (kind == 3) {
            copies = 2;
        }
        if (kind == 4) {
            code_op[(base) as usize] = 3;
            code_x[(base) as usize] = 1;
            code_y[(base) as usize] = (code_size[(left) as usize] + 2);
            write_position = 1;
            copies = 2;
        }
        if (kind == 5) {
            copies = high;
        }
        for copy_index in 0..copies {
            copy_node = left;
            if ((kind == 3) || (kind == 4)) {
                if (copy_index == 1) {
                    copy_node = right;
                }
            }
            if (kind == 5) {
                if (copy_index >= right) {
                    code_op[((base + write_position)) as usize] = 3;
                    code_x[((base + write_position)) as usize] = (write_position + 1);
                    code_y[((base + write_position)) as usize] = (((code_size[(left) as usize] * high) + high) - right);
                    write_position += 1;
                }
            }
            source_base = (513 * copy_node);
            copy_start = write_position;
            for instruction_index in 0..code_size[(copy_node) as usize] {
                source = (source_base + instruction_index);
                destination = (base + write_position);
                code_op[(destination) as usize] = code_op[(source) as usize];
                code_x[(destination) as usize] = code_x[(source) as usize];
                code_y[(destination) as usize] = code_y[(source) as usize];
                if ((code_op[(source) as usize] == 3) || (code_op[(source) as usize] == 4)) {
                    code_x[(destination) as usize] += copy_start;
                }
                if (code_op[(source) as usize] == 3) {
                    code_y[(destination) as usize] += copy_start;
                }
                write_position += 1;
            }
            if (kind == 4) {
                if (copy_index == 0) {
                    code_op[((base + write_position)) as usize] = 4;
                    code_x[((base + write_position)) as usize] = ((code_size[(left) as usize] + code_size[(right) as usize]) + 2);
                    write_position += 1;
                }
            }
        }
        if ((kind == 1) || (kind == 2) || (kind == 9) || (kind == 10)) {
            code_op[(base) as usize] = kind;
            code_x[(base) as usize] = left;
            write_position = 1;
        }
        if ((kind == 6) || (kind == 7) || (kind == 8)) {
            code_op[(base) as usize] = 12;
            write_position = 1;
        }
        code_size[(node_index) as usize] = write_position;
        code_op[((base + write_position)) as usize] = 0;
    }
    found = 0;
    match_start = (-1);
    match_end = (-1);
    for search_start in 0..(text_length + 1) {
        if ((mode == 1) && (search_start > 0)) {
            break;
        }
        frame = 0;
        frame_node[(0) as usize] = (node_count - 1);
        frame_pc[(0) as usize] = 0;
        frame_cursor[(0) as usize] = search_start;
        frame_stack[(0) as usize] = 0;
        for capture_index in 0..6 {
            frame_caps[(capture_index) as usize] = (-1);
        }
        outcome = 0;
        while (outcome == 0) {
            active_node = frame_node[(frame) as usize];
            pc = frame_pc[(frame) as usize];
            cursor = frame_cursor[(frame) as usize];
            location = ((513 * active_node) + pc);
            operation = code_op[(location) as usize];
            argument = code_x[(location) as usize];
            branch = code_y[(location) as usize];
            failed = 0;
            succeeded = 0;
            if (operation == 0) {
                if ((frame == 0) && (mode == 1) && (cursor != text_length)) {
                    failed = 1;
                }
                else {
                    succeeded = 1;
                }
            }
            else {
                if (operation == 1) {
                    if (cursor >= text_length) {
                        failed = 1;
                    }
                    else {
                        if (text_values[(cursor) as usize] != argument) {
                            failed = 1;
                        }
                        else {
                            frame_cursor[(frame) as usize] += 1;
                            frame_pc[(frame) as usize] += 1;
                        }
                    }
                }
                else {
                    if (operation == 2) {
                        if (cursor >= text_length) {
                            failed = 1;
                        }
                        else {
                            frame_cursor[(frame) as usize] += 1;
                            frame_pc[(frame) as usize] += 1;
                        }
                    }
                    else {
                        if (operation == 3) {
                            slot = ((256 * frame) + frame_stack[(frame) as usize]);
                            saved_pc[(slot) as usize] = branch;
                            saved_cursor[(slot) as usize] = cursor;
                            for capture_index in 0..6 {
                                saved_caps[(((slot * 6) + capture_index)) as usize] = frame_caps[(((frame * 6) + capture_index)) as usize];
                            }
                            frame_stack[(frame) as usize] += 1;
                            frame_pc[(frame) as usize] = argument;
                        }
                        else {
                            if (operation == 4) {
                                frame_pc[(frame) as usize] = argument;
                            }
                            else {
                                if (operation == 9) {
                                    if (cursor == 0) {
                                        frame_pc[(frame) as usize] += 1;
                                    }
                                    else {
                                        failed = 1;
                                    }
                                }
                                else {
                                    if (operation == 10) {
                                        if (cursor == text_length) {
                                            frame_pc[(frame) as usize] += 1;
                                        }
                                        else {
                                            failed = 1;
                                        }
                                    }
                                    else {
                                        failed = 1;
                                    }
                                }
                            }
                        }
                    }
                }
            }
            if (succeeded == 1) {
                found = 1;
                match_start = search_start;
                match_end = cursor;
                for capture_index in 0..6 {
                    answer_caps[(capture_index) as usize] = frame_caps[(capture_index) as usize];
                }
                outcome = 1;
            }
            if (failed == 1) {
                if (frame_stack[(frame) as usize] > 0) {
                    frame_stack[(frame) as usize] -= 1;
                    slot = ((256 * frame) + frame_stack[(frame) as usize]);
                    frame_pc[(frame) as usize] = saved_pc[(slot) as usize];
                    frame_cursor[(frame) as usize] = saved_cursor[(slot) as usize];
                    for capture_index in 0..6 {
                        frame_caps[(((frame * 6) + capture_index)) as usize] = saved_caps[(((slot * 6) + capture_index)) as usize];
                    }
                }
                else {
                    outcome = 2;
                }
            }
        }
        if (found == 1) {
            break;
        }
    }
    if (found == 0) {
        output.push((0).to_string());
    }
    else {
        output.push((1).to_string());
        output.push((match_start).to_string());
        output.push((match_end).to_string());
        for capture_index in 0..6 {
            output.push((answer_caps[(capture_index) as usize]).to_string());
        }
        for history_group in 0..3 {
            output.push((0).to_string());
        }
    }
    output.join(" ")
}
