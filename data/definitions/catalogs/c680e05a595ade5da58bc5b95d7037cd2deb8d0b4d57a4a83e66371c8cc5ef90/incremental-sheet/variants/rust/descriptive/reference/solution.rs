pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answer_status: i64 = 0;
    let mut answer_value: i64 = 0;
    let mut arity: i64 = 0;
    let mut bad_cell: i64 = 0;
    let mut cell: i64 = 0;
    let mut cell_count: i64 = 0;
    let mut changed_mask: i64 = 0;
    let mut cursor: i64 = 0;
    let mut evaluation_pass: i64 = 0;
    let mut expected_generation: i64 = 0;
    let mut guard_failure: i64 = 0;
    let mut left: i64 = 0;
    let mut left_slot: i64 = 0;
    let mut lower: i64 = 0;
    let mut malformed: i64 = 0;
    let mut newly_evaluated: i64 = 0;
    let mut operand: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut operation_index: i64 = 0;
    let mut patch_count: i64 = 0;
    let mut patch_cursor: i64 = 0;
    let mut patch_rejected: i64 = 0;
    let mut payload_length: i64 = 0;
    let mut payload_start: i64 = 0;
    let mut pivot: i64 = 0;
    let mut query_cell: i64 = 0;
    let mut ready: i64 = 0;
    let mut record_kind: i64 = 0;
    let mut right: i64 = 0;
    let mut slot: i64 = 0;
    let mut stack_count: i64 = 0;
    let mut term: i64 = 0;
    let mut term_index: i64 = 0;
    let mut update_index: i64 = 0;
    let mut update_kind: i64 = 0;
    let mut update_length: i64 = 0;
    let mut upper: i64 = 0;
    let mut was_hit: i64 = 0;
    let mut cell_types: Vec<i64> = vec![0; 6];
    let mut literal_values: Vec<i64> = vec![0; 6];
    let mut formula_lengths: Vec<i64> = vec![0; 6];
    let mut formulas: Vec<i64> = vec![0; 96];
    let mut generations: Vec<i64> = vec![0; 6];
    let mut cache_valid: Vec<i64> = vec![0; 6];
    let mut cache_values: Vec<i64> = vec![0; 6];
    let mut cache_status: Vec<i64> = vec![0; 6];
    let mut dependency_masks: Vec<i64> = vec![0; 6];
    let mut evaluated_values: Vec<i64> = vec![0; 6];
    let mut evaluated_status: Vec<i64> = vec![0; 6];
    let mut stack_values: Vec<i64> = vec![0; 32];
    let mut stack_status: Vec<i64> = vec![0; 32];
    let mut saved_types: Vec<i64> = vec![0; 6];
    let mut saved_values: Vec<i64> = vec![0; 6];
    let mut saved_lengths: Vec<i64> = vec![0; 6];
    let mut saved_formulas: Vec<i64> = vec![0; 96];
    cell_count = tokens[(0) as usize];
    operation_count = tokens[(1) as usize];
    for cell in 0..cell_count {
        literal_values[(cell) as usize] = tokens[((2 + cell)) as usize];
    }
    cursor = (2 + cell_count);
    for operation_index in 0..operation_count {
        record_kind = tokens[(cursor) as usize];
        payload_length = tokens[((cursor + 1)) as usize];
        payload_start = (cursor + 2);
        cursor = (payload_start + payload_length);
        changed_mask = 0;
        if (record_kind == 0) {
            cell = tokens[(payload_start) as usize];
            cell_types[(cell) as usize] = 0;
            literal_values[(cell) as usize] = tokens[((payload_start + 1)) as usize];
            formula_lengths[(cell) as usize] = 0;
            generations[(cell) as usize] += 1;
            changed_mask = (1 << cell);
            output.push(("W").to_string());
            output.push((cell).to_string());
            output.push((generations[(cell) as usize]).to_string());
        }
        else {
            if (record_kind == 1) {
                cell = tokens[(payload_start) as usize];
                cell_types[(cell) as usize] = 1;
                formula_lengths[(cell) as usize] = tokens[((payload_start + 1)) as usize];
                for term_index in 0..formula_lengths[(cell) as usize] {
                    formulas[(((cell * 16) + term_index)) as usize] = tokens[(((payload_start + 2) + term_index)) as usize];
                }
                generations[(cell) as usize] += 1;
                changed_mask = (1 << cell);
                output.push(("W").to_string());
                output.push((cell).to_string());
                output.push((generations[(cell) as usize]).to_string());
            }
            else {
                if (record_kind == 2) {
                    query_cell = tokens[(payload_start) as usize];
                }
                else {
                    if ((record_kind == 3) || (record_kind == 5)) {
                        changed_mask = 0;
                    }
                    else {
                        if (record_kind == 4) {
                            cell = tokens[(payload_start) as usize];
                            output.push(("C").to_string());
                            if (generations[(cell) as usize] == tokens[((payload_start + 1)) as usize]) {
                                cell_types[(cell) as usize] = 0;
                                literal_values[(cell) as usize] = tokens[((payload_start + 2)) as usize];
                                formula_lengths[(cell) as usize] = 0;
                                generations[(cell) as usize] += 1;
                                changed_mask = (1 << cell);
                                output.push((1).to_string());
                            }
                            else {
                                output.push((0).to_string());
                            }
                            output.push((generations[(cell) as usize]).to_string());
                        }
                        else {
                            if (record_kind == 8) {
                                patch_rejected = 0;
                                guard_failure = (-1);
                                for cell in 0..cell_count {
                                    saved_types[(cell) as usize] = cell_types[(cell) as usize];
                                    saved_values[(cell) as usize] = literal_values[(cell) as usize];
                                    saved_lengths[(cell) as usize] = formula_lengths[(cell) as usize];
                                }
                                for slot in 0..96 {
                                    saved_formulas[(slot) as usize] = formulas[(slot) as usize];
                                }
                                patch_count = tokens[(payload_start) as usize];
                                patch_cursor = (payload_start + 1);
                                for update_index in 0..patch_count {
                                    update_kind = tokens[(patch_cursor) as usize];
                                    cell = tokens[((patch_cursor + 1)) as usize];
                                    expected_generation = tokens[((patch_cursor + 2)) as usize];
                                    update_length = tokens[((patch_cursor + 3)) as usize];
                                    if ((expected_generation != (-1)) && (expected_generation != generations[(cell) as usize])) {
                                        if (guard_failure == (-1)) {
                                            guard_failure = update_index;
                                        }
                                    }
                                    cell_types[(cell) as usize] = update_kind;
                                    if (update_kind == 0) {
                                        literal_values[(cell) as usize] = tokens[((patch_cursor + 4)) as usize];
                                        formula_lengths[(cell) as usize] = 0;
                                    }
                                    else {
                                        formula_lengths[(cell) as usize] = update_length;
                                        for term_index in 0..update_length {
                                            formulas[(((cell * 16) + term_index)) as usize] = tokens[(((patch_cursor + 4) + term_index)) as usize];
                                        }
                                    }
                                    changed_mask |= (1 << cell);
                                    patch_cursor += (4 + update_length);
                                }
                            }
                            else {
                                output.push(("U").to_string());
                                output.push((record_kind).to_string());
                            }
                        }
                    }
                }
            }
        }
        for cell in 0..cell_count {
            dependency_masks[(cell) as usize] = (1 << cell);
            if (cell_types[(cell) as usize] == 1) {
                for term_index in 0..formula_lengths[(cell) as usize] {
                    term = formulas[(((cell * 16) + term_index)) as usize];
                    if ((term >= 100) && (term < (100 + cell_count))) {
                        dependency_masks[(cell) as usize] |= (1 << (term - 100));
                    }
                }
            }
        }
        for pivot in 0..cell_count {
            for cell in 0..cell_count {
                if ((dependency_masks[(cell) as usize] & (1 << pivot)) != 0) {
                    dependency_masks[(cell) as usize] |= dependency_masks[(pivot) as usize];
                }
            }
        }
        if ((record_kind == 2) || (record_kind == 8)) {
            for cell in 0..cell_count {
                evaluated_status[(cell) as usize] = 0;
                evaluated_values[(cell) as usize] = 0;
                if (cell_types[(cell) as usize] == 0) {
                    evaluated_status[(cell) as usize] = 1;
                    evaluated_values[(cell) as usize] = literal_values[(cell) as usize];
                }
            }
            for evaluation_pass in 0..cell_count {
                for cell in 0..cell_count {
                    if (evaluated_status[(cell) as usize] != 0) {
                        continue;
                    }
                    ready = 1;
                    for term_index in 0..formula_lengths[(cell) as usize] {
                        term = formulas[(((cell * 16) + term_index)) as usize];
                        if ((term >= 100) && (term < (100 + cell_count))) {
                            if (evaluated_status[((term - 100)) as usize] == 0) {
                                ready = 0;
                            }
                        }
                    }
                    if (ready == 0) {
                        continue;
                    }
                    stack_count = 0;
                    malformed = 0;
                    for term_index in 0..formula_lengths[(cell) as usize] {
                        term = formulas[(((cell * 16) + term_index)) as usize];
                        if (malformed != 0) {
                            continue;
                        }
                        if (term < 100) {
                            stack_values[(stack_count) as usize] = term;
                            stack_status[(stack_count) as usize] = 1;
                            stack_count += 1;
                        }
                        else {
                            if (term < 200) {
                                stack_values[(stack_count) as usize] = evaluated_values[((term - 100)) as usize];
                                stack_status[(stack_count) as usize] = evaluated_status[((term - 100)) as usize];
                                stack_count += 1;
                            }
                            else {
                                arity = 2;
                                if ((term == 206) || (term == 210)) {
                                    arity = 3;
                                }
                                if (term == 209) {
                                    arity = 1;
                                }
                                if (stack_count < arity) {
                                    malformed = 1;
                                    continue;
                                }
                                left_slot = (stack_count - arity);
                                left = stack_values[(left_slot) as usize];
                                right = stack_values[(((left_slot + arity) - 1)) as usize];
                                answer_status = 1;
                                for operand in 0..arity {
                                    if ((answer_status == 1) && (stack_status[((left_slot + operand)) as usize] != 1)) {
                                        answer_status = stack_status[((left_slot + operand)) as usize];
                                    }
                                }
                                answer_value = 0;
                                if (answer_status == 1) {
                                    if (term == 200) {
                                        answer_value = (left + right);
                                    }
                                    else {
                                        if (term == 201) {
                                            answer_value = (left - right);
                                        }
                                        else {
                                            if (term == 202) {
                                                answer_value = (left * right);
                                            }
                                            else {
                                                if (term == 203) {
                                                    if (right == 0) {
                                                        answer_status = 2;
                                                    }
                                                    else {
                                                        answer_value = (left / right);
                                                    }
                                                }
                                                else {
                                                    if (term == 204) {
                                                        answer_value = (left).min(right);
                                                    }
                                                    else {
                                                        if (term == 205) {
                                                            answer_value = (left).max(right);
                                                        }
                                                        else {
                                                            if (term == 206) {
                                                                if (left != 0) {
                                                                    answer_value = stack_values[((left_slot + 1)) as usize];
                                                                }
                                                                else {
                                                                    answer_value = right;
                                                                }
                                                            }
                                                            else {
                                                                if (term == 207) {
                                                                    if (left == right) {
                                                                        answer_value = 1;
                                                                    }
                                                                }
                                                                else {
                                                                    if (term == 208) {
                                                                        if (left < right) {
                                                                            answer_value = 1;
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (term == 209) {
                                                                            answer_value = left;
                                                                            if (left < 0) {
                                                                                answer_value = (-left);
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (term == 210) {
                                                                                lower = (stack_values[((left_slot + 1)) as usize]).min(right);
                                                                                upper = (stack_values[((left_slot + 1)) as usize]).max(right);
                                                                                answer_value = (lower).max((upper).min(left));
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
                                    answer_value = ((-1000)).max((1000).min(answer_value));
                                }
                                stack_count = (left_slot + 1);
                                stack_values[(left_slot) as usize] = answer_value;
                                stack_status[(left_slot) as usize] = answer_status;
                            }
                        }
                    }
                    if ((malformed != 0) || (stack_count != 1)) {
                        evaluated_status[(cell) as usize] = 3;
                    }
                    else {
                        evaluated_status[(cell) as usize] = stack_status[(0) as usize];
                        evaluated_values[(cell) as usize] = stack_values[(0) as usize];
                    }
                }
            }
            for cell in 0..cell_count {
                if (evaluated_status[(cell) as usize] == 0) {
                    evaluated_status[(cell) as usize] = 4;
                }
            }
        }
        if (record_kind == 8) {
            bad_cell = (-1);
            for cell in 0..cell_count {
                if (((changed_mask & (1 << cell)) != 0) && (evaluated_status[(cell) as usize] != 1)) {
                    if (bad_cell == (-1)) {
                        bad_cell = cell;
                    }
                }
            }
            output.push(("P").to_string());
            if (guard_failure != (-1)) {
                patch_rejected = 1;
                output.push((0).to_string());
                output.push((1).to_string());
                output.push((guard_failure).to_string());
                output.push((0).to_string());
            }
            else {
                if (bad_cell != (-1)) {
                    patch_rejected = 1;
                    output.push((0).to_string());
                    output.push((2).to_string());
                    output.push((bad_cell).to_string());
                    output.push((evaluated_status[(bad_cell) as usize]).to_string());
                }
                else {
                    output.push((1).to_string());
                    output.push((0).to_string());
                    output.push((changed_mask).to_string());
                    output.push((0).to_string());
                    for cell in 0..cell_count {
                        if ((changed_mask & (1 << cell)) != 0) {
                            generations[(cell) as usize] += 1;
                        }
                    }
                }
            }
            if (patch_rejected == 1) {
                for cell in 0..cell_count {
                    cell_types[(cell) as usize] = saved_types[(cell) as usize];
                    literal_values[(cell) as usize] = saved_values[(cell) as usize];
                    formula_lengths[(cell) as usize] = saved_lengths[(cell) as usize];
                }
                for slot in 0..96 {
                    formulas[(slot) as usize] = saved_formulas[(slot) as usize];
                }
                changed_mask = 0;
            }
        }
        for cell in 0..cell_count {
            dependency_masks[(cell) as usize] = (1 << cell);
            if (cell_types[(cell) as usize] == 1) {
                for term_index in 0..formula_lengths[(cell) as usize] {
                    term = formulas[(((cell * 16) + term_index)) as usize];
                    if ((term >= 100) && (term < (100 + cell_count))) {
                        dependency_masks[(cell) as usize] |= (1 << (term - 100));
                    }
                }
            }
        }
        for pivot in 0..cell_count {
            for cell in 0..cell_count {
                if ((dependency_masks[(cell) as usize] & (1 << pivot)) != 0) {
                    dependency_masks[(cell) as usize] |= dependency_masks[(pivot) as usize];
                }
            }
        }
        for cell in 0..cell_count {
            if ((dependency_masks[(cell) as usize] & changed_mask) != 0) {
                cache_valid[(cell) as usize] = 0;
            }
        }
        if (record_kind == 2) {
            was_hit = cache_valid[(query_cell) as usize];
            newly_evaluated = 0;
            if (was_hit == 0) {
                for cell in 0..cell_count {
                    if ((dependency_masks[(query_cell) as usize] & (1 << cell)) != 0) {
                        if (cache_valid[(cell) as usize] == 0) {
                            newly_evaluated += 1;
                            cache_valid[(cell) as usize] = 1;
                            cache_status[(cell) as usize] = evaluated_status[(cell) as usize];
                            cache_values[(cell) as usize] = evaluated_values[(cell) as usize];
                        }
                    }
                }
            }
            output.push(("E").to_string());
            output.push((query_cell).to_string());
            output.push((cache_status[(query_cell) as usize]).to_string());
            output.push((cache_values[(query_cell) as usize]).to_string());
            output.push((was_hit).to_string());
            output.push((newly_evaluated).to_string());
        }
        else {
            if (record_kind == 3) {
                output.push(("S").to_string());
                output.push((cell_count).to_string());
                for cell in 0..cell_count {
                    output.push((generations[(cell) as usize]).to_string());
                    output.push((cache_valid[(cell) as usize]).to_string());
                    if (cache_valid[(cell) as usize] != 0) {
                        output.push((cache_status[(cell) as usize]).to_string());
                        output.push((cache_values[(cell) as usize]).to_string());
                    }
                    else {
                        output.push((0).to_string());
                        output.push((0).to_string());
                    }
                }
            }
            else {
                if (record_kind == 5) {
                    output.push(("A").to_string());
                    output.push((cell_count).to_string());
                    for cell in 0..cell_count {
                        output.push((dependency_masks[(cell) as usize]).to_string());
                    }
                }
            }
        }
    }
    output.push(("F").to_string());
    output.push((cell_count).to_string());
    for cell in 0..cell_count {
        output.push((cell_types[(cell) as usize]).to_string());
        output.push((formula_lengths[(cell) as usize]).to_string());
        output.push((generations[(cell) as usize]).to_string());
        output.push((cache_valid[(cell) as usize]).to_string());
        if (cache_valid[(cell) as usize] != 0) {
            output.push((cache_status[(cell) as usize]).to_string());
            output.push((cache_values[(cell) as usize]).to_string());
        }
        else {
            output.push((0).to_string());
            output.push((0).to_string());
        }
        if (cell_types[(cell) as usize] == 0) {
            output.push((literal_values[(cell) as usize]).to_string());
        }
        else {
            for term_index in 0..formula_lengths[(cell) as usize] {
                output.push((formulas[(((cell * 16) + term_index)) as usize]).to_string());
            }
        }
    }
    output.join(" ")
}
