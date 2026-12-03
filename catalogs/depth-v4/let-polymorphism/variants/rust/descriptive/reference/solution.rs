pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut allow_generalization: i64 = 0;
    let mut canonical_bucket: i64 = 0;
    let mut canonical_count: i64 = 0;
    let mut canonical_first: i64 = 0;
    let mut canonical_id: i64 = 0;
    let mut canonical_second: i64 = 0;
    let mut child_level: i64 = 0;
    let mut child_node: i64 = 0;
    let mut child_type: i64 = 0;
    let mut container_type: i64 = 0;
    let mut copied: i64 = 0;
    let mut copied_kind: i64 = 0;
    let mut copy_count: i64 = 0;
    let mut copy_slot: i64 = 0;
    let mut current_kind: i64 = 0;
    let mut current_level: i64 = 0;
    let mut current_node: i64 = 0;
    let mut element_type: i64 = 0;
    let mut env_count: i64 = 0;
    let mut env_slot: i64 = 0;
    let mut failed: i64 = 0;
    let mut finished: i64 = 0;
    let mut first_part: i64 = 0;
    let mut first_placeholder: i64 = 0;
    let mut first_type: i64 = 0;
    let mut frame_count: i64 = 0;
    let mut frame_slot: i64 = 0;
    let mut function_type: i64 = 0;
    let mut inspected: i64 = 0;
    let mut left_type: i64 = 0;
    let mut list_type: i64 = 0;
    let mut mark_serial: i64 = 0;
    let mut node_count: i64 = 0;
    let mut node_index: i64 = 0;
    let mut pair_type: i64 = 0;
    let mut parameter_type: i64 = 0;
    let mut phase: i64 = 0;
    let mut reference_type: i64 = 0;
    let mut replacement: i64 = 0;
    let mut result_type: i64 = 0;
    let mut right_type: i64 = 0;
    let mut root_type: i64 = 0;
    let mut scan_count: i64 = 0;
    let mut second_part: i64 = 0;
    let mut second_placeholder: i64 = 0;
    let mut second_type: i64 = 0;
    let mut source_type: i64 = 0;
    let mut swap_type: i64 = 0;
    let mut type_count: i64 = 0;
    let mut type_index: i64 = 0;
    let mut variable_count: i64 = 0;
    let mut work_count: i64 = 0;
    let mut node_kinds: Vec<i64> = vec![0; 48];
    let mut node_names: Vec<i64> = vec![0; 48];
    let mut node_left: Vec<i64> = vec![0; 48];
    let mut node_right: Vec<i64> = vec![0; 48];
    let mut node_extra: Vec<i64> = vec![0; 48];
    let mut node_values: Vec<i64> = vec![0; 48];
    let mut node_types: Vec<i64> = vec![0; 48];
    let mut type_kind: Vec<i64> = vec![0; 131072];
    let mut type_left: Vec<i64> = vec![0; 131072];
    let mut type_right: Vec<i64> = vec![0; 131072];
    let mut type_parent: Vec<i64> = vec![0; 131072];
    let mut type_level: Vec<i64> = vec![0; 131072];
    let mut visit_mark: Vec<i64> = vec![0; 131072];
    let mut copy_map: Vec<i64> = vec![0; 131072];
    let mut work_left: Vec<i64> = vec![0; 131072];
    let mut work_right: Vec<i64> = vec![0; 131072];
    let mut scan_nodes: Vec<i64> = vec![0; 131072];
    let mut copy_nodes: Vec<i64> = vec![0; 131072];
    let mut copy_phase: Vec<i64> = vec![0; 131072];
    let mut frame_nodes: Vec<i64> = vec![0; 64];
    let mut frame_phases: Vec<i64> = vec![0; 64];
    let mut frame_levels: Vec<i64> = vec![0; 64];
    let mut frame_saved_env: Vec<i64> = vec![0; 64];
    let mut frame_first: Vec<i64> = vec![0; 64];
    let mut frame_second: Vec<i64> = vec![0; 64];
    let mut env_names: Vec<i64> = vec![0; 128];
    let mut env_types: Vec<i64> = vec![0; 128];
    let mut canonical_kind: Vec<i64> = vec![0; 131072];
    let mut canonical_left: Vec<i64> = vec![0; 131072];
    let mut canonical_right: Vec<i64> = vec![0; 131072];
    let mut canonical_next: Vec<i64> = vec![0; 131072];
    let mut canonical_buckets: Vec<i64> = vec![0; 32768];
    node_count = tokens[(0) as usize];
    for node_index in 0..node_count {
        node_kinds[(node_index) as usize] = tokens[((1 + (node_index * 5))) as usize];
        node_names[(node_index) as usize] = tokens[((2 + (node_index * 5))) as usize];
        node_left[(node_index) as usize] = tokens[((3 + (node_index * 5))) as usize];
        node_right[(node_index) as usize] = tokens[((4 + (node_index * 5))) as usize];
        node_extra[(node_index) as usize] = tokens[((5 + (node_index * 5))) as usize];
        node_values[(node_index) as usize] = 0;
        if ((node_kinds[(node_index) as usize] < 5) || (node_kinds[(node_index) as usize] == 18)) {
            node_values[(node_index) as usize] = 1;
        }
        else {
            if ((node_kinds[(node_index) as usize] == 6) || (node_kinds[(node_index) as usize] == 19)) {
                if ((node_values[(node_left[(node_index) as usize]) as usize] == 1) && (node_values[(node_right[(node_index) as usize]) as usize] == 1)) {
                    node_values[(node_index) as usize] = 1;
                }
            }
        }
    }
    for type_index in 0..3 {
        type_kind[(type_index) as usize] = (type_index + 1);
        type_parent[(type_index) as usize] = type_index;
    }
    type_count = 3;
    mark_serial = 0;
    env_count = 0;
    frame_count = 1;
    frame_nodes[(0) as usize] = (node_count - 1);
    failed = 0;
    while ((frame_count > 0) && (failed == 0)) {
        frame_slot = (frame_count - 1);
        current_node = frame_nodes[(frame_slot) as usize];
        current_kind = node_kinds[(current_node) as usize];
        current_level = frame_levels[(frame_slot) as usize];
        phase = frame_phases[(frame_slot) as usize];
        result_type = 0;
        finished = 0;
        child_node = (-1);
        child_level = current_level;
        work_count = 0;
        if (phase == 0) {
            frame_saved_env[(frame_slot) as usize] = env_count;
            if (current_kind < 3) {
                result_type = current_kind;
                finished = 1;
            }
            else {
                if (current_kind == 3) {
                    source_type = (-1);
                    for env_slot in 0..env_count {
                        if (env_names[(env_slot) as usize] == node_names[(current_node) as usize]) {
                            source_type = env_types[(env_slot) as usize];
                        }
                    }
                    if (source_type == (-1)) {
                        failed = 1;
                    }
                    else {
                        mark_serial += 1;
                        copy_count = 1;
                        copy_nodes[(0) as usize] = source_type;
                        copy_phase[(0) as usize] = 0;
                        while (copy_count > 0) {
                            copy_slot = (copy_count - 1);
                            copied = copy_nodes[(copy_slot) as usize];
                            while (type_parent[(copied) as usize] != copied) {
                                copied = type_parent[(copied) as usize];
                            }
                            copy_nodes[(copy_slot) as usize] = copied;
                            if (visit_mark[(copied) as usize] == mark_serial) {
                                copy_count -= 1;
                                continue;
                            }
                            copied_kind = type_kind[(copied) as usize];
                            if (copied_kind <= 3) {
                                replacement = copied;
                                if ((copied_kind == 0) && (type_level[(copied) as usize] == (-1))) {
                                    replacement = type_count;
                                    type_count += 1;
                                    type_parent[(replacement) as usize] = replacement;
                                    type_level[(replacement) as usize] = current_level;
                                }
                                copy_map[(copied) as usize] = replacement;
                                visit_mark[(copied) as usize] = mark_serial;
                                copy_count -= 1;
                            }
                            else {
                                if (copy_phase[(copy_slot) as usize] == 0) {
                                    copy_phase[(copy_slot) as usize] = 1;
                                    child_type = type_left[(copied) as usize];
                                    while (type_parent[(child_type) as usize] != child_type) {
                                        child_type = type_parent[(child_type) as usize];
                                    }
                                    copy_nodes[(copy_count) as usize] = child_type;
                                    copy_phase[(copy_count) as usize] = 0;
                                    copy_count += 1;
                                }
                                else {
                                    if ((copy_phase[(copy_slot) as usize] == 1) && ((copied_kind == 4) || (copied_kind == 5))) {
                                        copy_phase[(copy_slot) as usize] = 2;
                                        child_type = type_right[(copied) as usize];
                                        while (type_parent[(child_type) as usize] != child_type) {
                                            child_type = type_parent[(child_type) as usize];
                                        }
                                        copy_nodes[(copy_count) as usize] = child_type;
                                        copy_phase[(copy_count) as usize] = 0;
                                        copy_count += 1;
                                    }
                                    else {
                                        replacement = type_count;
                                        type_count += 1;
                                        type_kind[(replacement) as usize] = copied_kind;
                                        type_parent[(replacement) as usize] = replacement;
                                        child_type = type_left[(copied) as usize];
                                        while (type_parent[(child_type) as usize] != child_type) {
                                            child_type = type_parent[(child_type) as usize];
                                        }
                                        type_left[(replacement) as usize] = copy_map[(child_type) as usize];
                                        if ((copied_kind == 4) || (copied_kind == 5)) {
                                            child_type = type_right[(copied) as usize];
                                            while (type_parent[(child_type) as usize] != child_type) {
                                                child_type = type_parent[(child_type) as usize];
                                            }
                                            type_right[(replacement) as usize] = copy_map[(child_type) as usize];
                                        }
                                        copy_map[(copied) as usize] = replacement;
                                        visit_mark[(copied) as usize] = mark_serial;
                                        copy_count -= 1;
                                    }
                                }
                            }
                        }
                        while (type_parent[(source_type) as usize] != source_type) {
                            source_type = type_parent[(source_type) as usize];
                        }
                        result_type = copy_map[(source_type) as usize];
                    }
                    finished = 1;
                }
                else {
                    if (current_kind == 18) {
                        element_type = type_count;
                        type_count += 1;
                        type_parent[(element_type) as usize] = element_type;
                        type_level[(element_type) as usize] = current_level;
                        result_type = type_count;
                        type_count += 1;
                        type_parent[(result_type) as usize] = result_type;
                        type_kind[(result_type) as usize] = 7;
                        type_left[(result_type) as usize] = element_type;
                        finished = 1;
                    }
                    else {
                        if ((current_kind == 14) || (current_kind == 15)) {
                            frame_phases[(frame_slot) as usize] = 1;
                            child_node = node_left[(current_node) as usize];
                            child_level = (current_level + 1);
                            if (current_kind == 15) {
                                first_placeholder = type_count;
                                type_count += 1;
                                type_parent[(first_placeholder) as usize] = first_placeholder;
                                type_level[(first_placeholder) as usize] = child_level;
                                second_placeholder = type_count;
                                type_count += 1;
                                type_parent[(second_placeholder) as usize] = second_placeholder;
                                type_level[(second_placeholder) as usize] = child_level;
                                frame_first[(frame_slot) as usize] = first_placeholder;
                                frame_second[(frame_slot) as usize] = second_placeholder;
                                env_names[(env_count) as usize] = (node_names[(current_node) as usize] % 8);
                                env_types[(env_count) as usize] = first_placeholder;
                                env_count += 1;
                                env_names[(env_count) as usize] = (node_names[(current_node) as usize] / 8);
                                env_types[(env_count) as usize] = second_placeholder;
                                env_count += 1;
                            }
                        }
                        else {
                            frame_phases[(frame_slot) as usize] = 1;
                            child_node = node_left[(current_node) as usize];
                            if (current_kind == 4) {
                                parameter_type = type_count;
                                type_count += 1;
                                type_parent[(parameter_type) as usize] = parameter_type;
                                type_level[(parameter_type) as usize] = current_level;
                                frame_first[(frame_slot) as usize] = parameter_type;
                                env_names[(env_count) as usize] = node_names[(current_node) as usize];
                                env_types[(env_count) as usize] = parameter_type;
                                env_count += 1;
                            }
                        }
                    }
                }
            }
        }
        else {
            if (phase == 1) {
                left_type = node_types[(node_left[(current_node) as usize]) as usize];
                if (current_kind == 4) {
                    result_type = type_count;
                    type_count += 1;
                    type_parent[(result_type) as usize] = result_type;
                    type_kind[(result_type) as usize] = 4;
                    type_left[(result_type) as usize] = frame_first[(frame_slot) as usize];
                    type_right[(result_type) as usize] = left_type;
                    env_count = frame_saved_env[(frame_slot) as usize];
                    finished = 1;
                }
                else {
                    if ((current_kind == 13) || (current_kind == 14)) {
                        if (current_kind == 14) {
                            source_type = left_type;
                            allow_generalization = node_values[(node_left[(current_node) as usize]) as usize];
                            scan_count = 1;
                            scan_nodes[(0) as usize] = source_type;
                            mark_serial += 1;
                            while (scan_count > 0) {
                                scan_count -= 1;
                                inspected = scan_nodes[(scan_count) as usize];
                                while (type_parent[(inspected) as usize] != inspected) {
                                    inspected = type_parent[(inspected) as usize];
                                }
                                if (visit_mark[(inspected) as usize] == mark_serial) {
                                    continue;
                                }
                                visit_mark[(inspected) as usize] = mark_serial;
                                if (type_kind[(inspected) as usize] == 0) {
                                    if (type_level[(inspected) as usize] > current_level) {
                                        if (allow_generalization == 1) {
                                            type_level[(inspected) as usize] = (-1);
                                        }
                                        else {
                                            type_level[(inspected) as usize] = current_level;
                                        }
                                    }
                                }
                                else {
                                    if (type_kind[(inspected) as usize] >= 4) {
                                        scan_nodes[(scan_count) as usize] = type_left[(inspected) as usize];
                                        scan_count += 1;
                                        if ((type_kind[(inspected) as usize] == 4) || (type_kind[(inspected) as usize] == 5)) {
                                            scan_nodes[(scan_count) as usize] = type_right[(inspected) as usize];
                                            scan_count += 1;
                                        }
                                    }
                                }
                            }
                        }
                        env_names[(env_count) as usize] = node_names[(current_node) as usize];
                        env_types[(env_count) as usize] = left_type;
                        env_count += 1;
                        frame_phases[(frame_slot) as usize] = 2;
                        child_node = node_right[(current_node) as usize];
                    }
                    else {
                        if (current_kind == 15) {
                            work_left[(0) as usize] = frame_first[(frame_slot) as usize];
                            work_right[(0) as usize] = left_type;
                            work_count = 1;
                            frame_phases[(frame_slot) as usize] = 2;
                            child_node = node_right[(current_node) as usize];
                            child_level = (current_level + 1);
                        }
                        else {
                            if ((current_kind == 7) || (current_kind == 8)) {
                                first_part = type_count;
                                type_count += 1;
                                type_parent[(first_part) as usize] = first_part;
                                type_level[(first_part) as usize] = current_level;
                                second_part = type_count;
                                type_count += 1;
                                type_parent[(second_part) as usize] = second_part;
                                type_level[(second_part) as usize] = current_level;
                                pair_type = type_count;
                                type_count += 1;
                                type_parent[(pair_type) as usize] = pair_type;
                                type_kind[(pair_type) as usize] = 5;
                                type_left[(pair_type) as usize] = first_part;
                                type_right[(pair_type) as usize] = second_part;
                                work_left[(0) as usize] = left_type;
                                work_right[(0) as usize] = pair_type;
                                work_count = 1;
                                result_type = first_part;
                                if (current_kind == 8) {
                                    result_type = second_part;
                                }
                                finished = 1;
                            }
                            else {
                                if (current_kind == 10) {
                                    result_type = type_count;
                                    type_count += 1;
                                    type_parent[(result_type) as usize] = result_type;
                                    type_kind[(result_type) as usize] = 6;
                                    type_left[(result_type) as usize] = left_type;
                                    finished = 1;
                                }
                                else {
                                    if ((current_kind == 11) || (current_kind == 20)) {
                                        result_type = type_count;
                                        type_count += 1;
                                        type_parent[(result_type) as usize] = result_type;
                                        type_level[(result_type) as usize] = current_level;
                                        container_type = type_count;
                                        type_count += 1;
                                        type_parent[(container_type) as usize] = container_type;
                                        type_kind[(container_type) as usize] = 6;
                                        if (current_kind == 20) {
                                            type_kind[(container_type) as usize] = 7;
                                        }
                                        type_left[(container_type) as usize] = result_type;
                                        work_left[(0) as usize] = left_type;
                                        work_right[(0) as usize] = container_type;
                                        work_count = 1;
                                        finished = 1;
                                    }
                                    else {
                                        frame_first[(frame_slot) as usize] = left_type;
                                        frame_phases[(frame_slot) as usize] = 2;
                                        child_node = node_right[(current_node) as usize];
                                        if (current_kind == 9) {
                                            work_left[(0) as usize] = left_type;
                                            work_right[(0) as usize] = 1;
                                            work_count = 1;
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
                    left_type = frame_first[(frame_slot) as usize];
                    right_type = node_types[(node_right[(current_node) as usize]) as usize];
                    if ((current_kind == 13) || (current_kind == 14)) {
                        result_type = right_type;
                        env_count = frame_saved_env[(frame_slot) as usize];
                        finished = 1;
                    }
                    else {
                        if (current_kind == 15) {
                            work_left[(0) as usize] = frame_second[(frame_slot) as usize];
                            work_right[(0) as usize] = right_type;
                            work_count = 1;
                            frame_phases[(frame_slot) as usize] = 3;
                        }
                        else {
                            if (current_kind == 9) {
                                frame_second[(frame_slot) as usize] = right_type;
                                frame_phases[(frame_slot) as usize] = 3;
                                child_node = node_extra[(current_node) as usize];
                            }
                            else {
                                if (current_kind == 5) {
                                    result_type = type_count;
                                    type_count += 1;
                                    type_parent[(result_type) as usize] = result_type;
                                    type_level[(result_type) as usize] = current_level;
                                    function_type = type_count;
                                    type_count += 1;
                                    type_parent[(function_type) as usize] = function_type;
                                    type_kind[(function_type) as usize] = 4;
                                    type_left[(function_type) as usize] = right_type;
                                    type_right[(function_type) as usize] = result_type;
                                    work_left[(0) as usize] = left_type;
                                    work_right[(0) as usize] = function_type;
                                    work_count = 1;
                                    finished = 1;
                                }
                                else {
                                    if (current_kind == 6) {
                                        result_type = type_count;
                                        type_count += 1;
                                        type_parent[(result_type) as usize] = result_type;
                                        type_kind[(result_type) as usize] = 5;
                                        type_left[(result_type) as usize] = left_type;
                                        type_right[(result_type) as usize] = right_type;
                                        finished = 1;
                                    }
                                    else {
                                        if (current_kind == 12) {
                                            reference_type = type_count;
                                            type_count += 1;
                                            type_parent[(reference_type) as usize] = reference_type;
                                            type_kind[(reference_type) as usize] = 6;
                                            type_left[(reference_type) as usize] = right_type;
                                            work_left[(0) as usize] = left_type;
                                            work_right[(0) as usize] = reference_type;
                                            work_count = 1;
                                            result_type = 2;
                                            finished = 1;
                                        }
                                        else {
                                            if ((current_kind == 16) || (current_kind == 17)) {
                                                work_left[(0) as usize] = left_type;
                                                work_right[(0) as usize] = 0;
                                                work_left[(1) as usize] = right_type;
                                                work_right[(1) as usize] = 0;
                                                work_count = 2;
                                                result_type = 0;
                                                if (current_kind == 17) {
                                                    result_type = 1;
                                                }
                                                finished = 1;
                                            }
                                            else {
                                                if (current_kind == 19) {
                                                    list_type = type_count;
                                                    type_count += 1;
                                                    type_parent[(list_type) as usize] = list_type;
                                                    type_kind[(list_type) as usize] = 7;
                                                    type_left[(list_type) as usize] = left_type;
                                                    work_left[(0) as usize] = right_type;
                                                    work_right[(0) as usize] = list_type;
                                                    work_count = 1;
                                                    result_type = right_type;
                                                    finished = 1;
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
                    if (phase == 3) {
                        if (current_kind == 15) {
                            allow_generalization = 1;
                            source_type = frame_first[(frame_slot) as usize];
                            scan_count = 1;
                            scan_nodes[(0) as usize] = source_type;
                            mark_serial += 1;
                            while (scan_count > 0) {
                                scan_count -= 1;
                                inspected = scan_nodes[(scan_count) as usize];
                                while (type_parent[(inspected) as usize] != inspected) {
                                    inspected = type_parent[(inspected) as usize];
                                }
                                if (visit_mark[(inspected) as usize] == mark_serial) {
                                    continue;
                                }
                                visit_mark[(inspected) as usize] = mark_serial;
                                if (type_kind[(inspected) as usize] == 0) {
                                    if (type_level[(inspected) as usize] > current_level) {
                                        if (allow_generalization == 1) {
                                            type_level[(inspected) as usize] = (-1);
                                        }
                                        else {
                                            type_level[(inspected) as usize] = current_level;
                                        }
                                    }
                                }
                                else {
                                    if (type_kind[(inspected) as usize] >= 4) {
                                        scan_nodes[(scan_count) as usize] = type_left[(inspected) as usize];
                                        scan_count += 1;
                                        if ((type_kind[(inspected) as usize] == 4) || (type_kind[(inspected) as usize] == 5)) {
                                            scan_nodes[(scan_count) as usize] = type_right[(inspected) as usize];
                                            scan_count += 1;
                                        }
                                    }
                                }
                            }
                            source_type = frame_second[(frame_slot) as usize];
                            scan_count = 1;
                            scan_nodes[(0) as usize] = source_type;
                            mark_serial += 1;
                            while (scan_count > 0) {
                                scan_count -= 1;
                                inspected = scan_nodes[(scan_count) as usize];
                                while (type_parent[(inspected) as usize] != inspected) {
                                    inspected = type_parent[(inspected) as usize];
                                }
                                if (visit_mark[(inspected) as usize] == mark_serial) {
                                    continue;
                                }
                                visit_mark[(inspected) as usize] = mark_serial;
                                if (type_kind[(inspected) as usize] == 0) {
                                    if (type_level[(inspected) as usize] > current_level) {
                                        if (allow_generalization == 1) {
                                            type_level[(inspected) as usize] = (-1);
                                        }
                                        else {
                                            type_level[(inspected) as usize] = current_level;
                                        }
                                    }
                                }
                                else {
                                    if (type_kind[(inspected) as usize] >= 4) {
                                        scan_nodes[(scan_count) as usize] = type_left[(inspected) as usize];
                                        scan_count += 1;
                                        if ((type_kind[(inspected) as usize] == 4) || (type_kind[(inspected) as usize] == 5)) {
                                            scan_nodes[(scan_count) as usize] = type_right[(inspected) as usize];
                                            scan_count += 1;
                                        }
                                    }
                                }
                            }
                            child_node = node_extra[(current_node) as usize];
                            frame_phases[(frame_slot) as usize] = 4;
                        }
                        else {
                            result_type = node_types[(node_extra[(current_node) as usize]) as usize];
                            work_left[(0) as usize] = frame_second[(frame_slot) as usize];
                            work_right[(0) as usize] = result_type;
                            work_count = 1;
                            finished = 1;
                        }
                    }
                    else {
                        if (phase == 4) {
                            result_type = node_types[(node_extra[(current_node) as usize]) as usize];
                            env_count = frame_saved_env[(frame_slot) as usize];
                            finished = 1;
                        }
                    }
                }
            }
        }
        while ((work_count > 0) && (failed == 0)) {
            work_count -= 1;
            first_type = work_left[(work_count) as usize];
            second_type = work_right[(work_count) as usize];
            while (type_parent[(first_type) as usize] != first_type) {
                first_type = type_parent[(first_type) as usize];
            }
            while (type_parent[(second_type) as usize] != second_type) {
                second_type = type_parent[(second_type) as usize];
            }
            if (first_type == second_type) {
                continue;
            }
            if ((type_kind[(first_type) as usize] != 0) && (type_kind[(second_type) as usize] == 0)) {
                swap_type = first_type;
                first_type = second_type;
                second_type = swap_type;
            }
            if (type_kind[(first_type) as usize] == 0) {
                scan_count = 1;
                scan_nodes[(0) as usize] = second_type;
                mark_serial += 1;
                while ((scan_count > 0) && (failed == 0)) {
                    scan_count -= 1;
                    inspected = scan_nodes[(scan_count) as usize];
                    while (type_parent[(inspected) as usize] != inspected) {
                        inspected = type_parent[(inspected) as usize];
                    }
                    if (inspected == first_type) {
                        failed = 1;
                    }
                    else {
                        if (visit_mark[(inspected) as usize] != mark_serial) {
                            visit_mark[(inspected) as usize] = mark_serial;
                            if (type_kind[(inspected) as usize] == 0) {
                                type_level[(inspected) as usize] = (type_level[(inspected) as usize]).min(type_level[(first_type) as usize]);
                            }
                            else {
                                if (type_kind[(inspected) as usize] >= 4) {
                                    scan_nodes[(scan_count) as usize] = type_left[(inspected) as usize];
                                    scan_count += 1;
                                    if ((type_kind[(inspected) as usize] == 4) || (type_kind[(inspected) as usize] == 5)) {
                                        scan_nodes[(scan_count) as usize] = type_right[(inspected) as usize];
                                        scan_count += 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (failed == 0) {
                    type_parent[(first_type) as usize] = second_type;
                }
            }
            else {
                if (type_kind[(first_type) as usize] != type_kind[(second_type) as usize]) {
                    failed = 1;
                }
                else {
                    if (type_kind[(first_type) as usize] >= 4) {
                        work_left[(work_count) as usize] = type_left[(first_type) as usize];
                        work_right[(work_count) as usize] = type_left[(second_type) as usize];
                        work_count += 1;
                        if ((type_kind[(first_type) as usize] == 4) || (type_kind[(first_type) as usize] == 5)) {
                            work_left[(work_count) as usize] = type_right[(first_type) as usize];
                            work_right[(work_count) as usize] = type_right[(second_type) as usize];
                            work_count += 1;
                        }
                    }
                }
            }
        }
        if (finished == 1) {
            node_types[(current_node) as usize] = result_type;
            frame_count -= 1;
        }
        else {
            if (child_node != (-1)) {
                frame_nodes[(frame_count) as usize] = child_node;
                frame_phases[(frame_count) as usize] = 0;
                frame_levels[(frame_count) as usize] = child_level;
                frame_count += 1;
            }
        }
    }
    if (failed == 1) {
        output.push(("E").to_string());
    }
    else {
        canonical_count = 0;
        variable_count = 0;
        mark_serial += 1;
        copy_count = 1;
        copy_nodes[(0) as usize] = node_types[((node_count - 1)) as usize];
        copy_phase[(0) as usize] = 0;
        while (copy_count > 0) {
            copy_slot = (copy_count - 1);
            copied = copy_nodes[(copy_slot) as usize];
            while (type_parent[(copied) as usize] != copied) {
                copied = type_parent[(copied) as usize];
            }
            copy_nodes[(copy_slot) as usize] = copied;
            copied_kind = type_kind[(copied) as usize];
            if (visit_mark[(copied) as usize] == mark_serial) {
                copy_count -= 1;
                continue;
            }
            if ((copied_kind >= 4) && (copy_phase[(copy_slot) as usize] == 0)) {
                copy_phase[(copy_slot) as usize] = 1;
                copy_nodes[(copy_count) as usize] = type_left[(copied) as usize];
                copy_phase[(copy_count) as usize] = 0;
                copy_count += 1;
            }
            else {
                if (((copied_kind == 4) || (copied_kind == 5)) && (copy_phase[(copy_slot) as usize] == 1)) {
                    copy_phase[(copy_slot) as usize] = 2;
                    copy_nodes[(copy_count) as usize] = type_right[(copied) as usize];
                    copy_phase[(copy_count) as usize] = 0;
                    copy_count += 1;
                }
                else {
                    canonical_first = (-1);
                    canonical_second = (-1);
                    if (copied_kind == 0) {
                        canonical_first = variable_count;
                        variable_count += 1;
                    }
                    else {
                        if (copied_kind >= 4) {
                            child_type = type_left[(copied) as usize];
                            while (type_parent[(child_type) as usize] != child_type) {
                                child_type = type_parent[(child_type) as usize];
                            }
                            canonical_first = copy_map[(child_type) as usize];
                            if ((copied_kind == 4) || (copied_kind == 5)) {
                                child_type = type_right[(copied) as usize];
                                while (type_parent[(child_type) as usize] != child_type) {
                                    child_type = type_parent[(child_type) as usize];
                                }
                                canonical_second = copy_map[(child_type) as usize];
                            }
                        }
                    }
                    canonical_bucket = ((((copied_kind * 1000003) + ((canonical_first + 2) * 9176)) + ((canonical_second + 2) * 131)) % 32768);
                    canonical_id = (canonical_buckets[(canonical_bucket) as usize] - 1);
                    while (canonical_id != (-1)) {
                        if ((canonical_kind[(canonical_id) as usize] == copied_kind) && (canonical_left[(canonical_id) as usize] == canonical_first) && (canonical_right[(canonical_id) as usize] == canonical_second)) {
                            break;
                        }
                        canonical_id = (canonical_next[(canonical_id) as usize] - 1);
                    }
                    if (canonical_id == (-1)) {
                        canonical_id = canonical_count;
                        canonical_count += 1;
                        canonical_kind[(canonical_id) as usize] = copied_kind;
                        canonical_left[(canonical_id) as usize] = canonical_first;
                        canonical_right[(canonical_id) as usize] = canonical_second;
                        canonical_next[(canonical_id) as usize] = canonical_buckets[(canonical_bucket) as usize];
                        canonical_buckets[(canonical_bucket) as usize] = (canonical_id + 1);
                    }
                    copy_map[(copied) as usize] = canonical_id;
                    visit_mark[(copied) as usize] = mark_serial;
                    copy_count -= 1;
                }
            }
        }
        root_type = node_types[((node_count - 1)) as usize];
        while (type_parent[(root_type) as usize] != root_type) {
            root_type = type_parent[(root_type) as usize];
        }
        output.push(("T").to_string());
        output.push((canonical_count).to_string());
        output.push((copy_map[(root_type) as usize]).to_string());
        for canonical_id in 0..canonical_count {
            output.push((canonical_kind[(canonical_id) as usize]).to_string());
            output.push((canonical_left[(canonical_id) as usize]).to_string());
            output.push((canonical_right[(canonical_id) as usize]).to_string());
        }
    }
    output.join(" ")
}
