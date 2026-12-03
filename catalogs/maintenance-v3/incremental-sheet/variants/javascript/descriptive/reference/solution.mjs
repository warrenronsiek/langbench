export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let answer_status = 0;
    let answer_value = 0;
    let arity = 0;
    let bad_cell = 0;
    let cell = 0;
    let cell_count = 0;
    let changed_mask = 0;
    let cursor = 0;
    let evaluation_pass = 0;
    let expected_generation = 0;
    let guard_failure = 0;
    let left = 0;
    let left_slot = 0;
    let lower = 0;
    let malformed = 0;
    let newly_evaluated = 0;
    let operand = 0;
    let operation_count = 0;
    let operation_index = 0;
    let patch_count = 0;
    let patch_cursor = 0;
    let patch_rejected = 0;
    let payload_length = 0;
    let payload_start = 0;
    let pivot = 0;
    let query_cell = 0;
    let ready = 0;
    let record_kind = 0;
    let right = 0;
    let slot = 0;
    let stack_count = 0;
    let term = 0;
    let term_index = 0;
    let update_index = 0;
    let update_kind = 0;
    let update_length = 0;
    let upper = 0;
    let was_hit = 0;
    const cell_types = Array(6).fill(0);
    const literal_values = Array(6).fill(0);
    const formula_lengths = Array(6).fill(0);
    const formulas = Array(96).fill(0);
    const generations = Array(6).fill(0);
    const cache_valid = Array(6).fill(0);
    const cache_values = Array(6).fill(0);
    const cache_status = Array(6).fill(0);
    const dependency_masks = Array(6).fill(0);
    const evaluated_values = Array(6).fill(0);
    const evaluated_status = Array(6).fill(0);
    const stack_values = Array(32).fill(0);
    const stack_status = Array(32).fill(0);
    const saved_types = Array(6).fill(0);
    const saved_values = Array(6).fill(0);
    const saved_lengths = Array(6).fill(0);
    const saved_formulas = Array(96).fill(0);
    cell_count = tokens[0];
    operation_count = tokens[1];
    for (cell = 0; cell < cell_count; cell++) {
        literal_values[cell] = tokens[(2 + cell)];
    }
    cursor = (2 + cell_count);
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        record_kind = tokens[cursor];
        payload_length = tokens[(cursor + 1)];
        payload_start = (cursor + 2);
        cursor = (payload_start + payload_length);
        changed_mask = 0;
        if (record_kind == 0) {
            cell = tokens[payload_start];
            cell_types[cell] = 0;
            literal_values[cell] = tokens[(payload_start + 1)];
            formula_lengths[cell] = 0;
            generations[cell] += 1;
            changed_mask = (1 << cell);
            output.push(String("W"));
            output.push(String(cell));
            output.push(String(generations[cell]));
        }
        else {
            if (record_kind == 1) {
                cell = tokens[payload_start];
                cell_types[cell] = 1;
                formula_lengths[cell] = tokens[(payload_start + 1)];
                for (term_index = 0; term_index < formula_lengths[cell]; term_index++) {
                    formulas[((cell * 16) + term_index)] = tokens[((payload_start + 2) + term_index)];
                }
                generations[cell] += 1;
                changed_mask = (1 << cell);
                output.push(String("W"));
                output.push(String(cell));
                output.push(String(generations[cell]));
            }
            else {
                if (record_kind == 2) {
                    query_cell = tokens[payload_start];
                }
                else {
                    if ((record_kind == 3) || (record_kind == 5)) {
                        changed_mask = 0;
                    }
                    else {
                        if (record_kind == 4) {
                            cell = tokens[payload_start];
                            output.push(String("C"));
                            if (generations[cell] == tokens[(payload_start + 1)]) {
                                cell_types[cell] = 0;
                                literal_values[cell] = tokens[(payload_start + 2)];
                                formula_lengths[cell] = 0;
                                generations[cell] += 1;
                                changed_mask = (1 << cell);
                                output.push(String(1));
                            }
                            else {
                                output.push(String(0));
                            }
                            output.push(String(generations[cell]));
                        }
                        else {
                            if (record_kind == 8) {
                                patch_rejected = 0;
                                guard_failure = (-1);
                                for (cell = 0; cell < cell_count; cell++) {
                                    saved_types[cell] = cell_types[cell];
                                    saved_values[cell] = literal_values[cell];
                                    saved_lengths[cell] = formula_lengths[cell];
                                }
                                for (slot = 0; slot < 96; slot++) {
                                    saved_formulas[slot] = formulas[slot];
                                }
                                patch_count = tokens[payload_start];
                                patch_cursor = (payload_start + 1);
                                for (update_index = 0; update_index < patch_count; update_index++) {
                                    update_kind = tokens[patch_cursor];
                                    cell = tokens[(patch_cursor + 1)];
                                    expected_generation = tokens[(patch_cursor + 2)];
                                    update_length = tokens[(patch_cursor + 3)];
                                    if ((expected_generation != (-1)) && (expected_generation != generations[cell])) {
                                        if (guard_failure == (-1)) {
                                            guard_failure = update_index;
                                        }
                                    }
                                    cell_types[cell] = update_kind;
                                    if (update_kind == 0) {
                                        literal_values[cell] = tokens[(patch_cursor + 4)];
                                        formula_lengths[cell] = 0;
                                    }
                                    else {
                                        formula_lengths[cell] = update_length;
                                        for (term_index = 0; term_index < update_length; term_index++) {
                                            formulas[((cell * 16) + term_index)] = tokens[((patch_cursor + 4) + term_index)];
                                        }
                                    }
                                    changed_mask |= (1 << cell);
                                    patch_cursor += (4 + update_length);
                                }
                            }
                            else {
                                output.push(String("U"));
                                output.push(String(record_kind));
                            }
                        }
                    }
                }
            }
        }
        for (cell = 0; cell < cell_count; cell++) {
            dependency_masks[cell] = (1 << cell);
            if (cell_types[cell] == 1) {
                for (term_index = 0; term_index < formula_lengths[cell]; term_index++) {
                    term = formulas[((cell * 16) + term_index)];
                    if ((term >= 100) && (term < (100 + cell_count))) {
                        dependency_masks[cell] |= (1 << (term - 100));
                    }
                }
            }
        }
        for (pivot = 0; pivot < cell_count; pivot++) {
            for (cell = 0; cell < cell_count; cell++) {
                if ((dependency_masks[cell] & (1 << pivot)) != 0) {
                    dependency_masks[cell] |= dependency_masks[pivot];
                }
            }
        }
        if ((record_kind == 2) || (record_kind == 8)) {
            for (cell = 0; cell < cell_count; cell++) {
                evaluated_status[cell] = 0;
                evaluated_values[cell] = 0;
                if (cell_types[cell] == 0) {
                    evaluated_status[cell] = 1;
                    evaluated_values[cell] = literal_values[cell];
                }
            }
            for (evaluation_pass = 0; evaluation_pass < cell_count; evaluation_pass++) {
                for (cell = 0; cell < cell_count; cell++) {
                    if (evaluated_status[cell] != 0) {
                        continue;
                    }
                    ready = 1;
                    for (term_index = 0; term_index < formula_lengths[cell]; term_index++) {
                        term = formulas[((cell * 16) + term_index)];
                        if ((term >= 100) && (term < (100 + cell_count))) {
                            if (evaluated_status[(term - 100)] == 0) {
                                ready = 0;
                            }
                        }
                    }
                    if (ready == 0) {
                        continue;
                    }
                    stack_count = 0;
                    malformed = 0;
                    for (term_index = 0; term_index < formula_lengths[cell]; term_index++) {
                        term = formulas[((cell * 16) + term_index)];
                        if (malformed != 0) {
                            continue;
                        }
                        if (term < 100) {
                            stack_values[stack_count] = term;
                            stack_status[stack_count] = 1;
                            stack_count += 1;
                        }
                        else {
                            if (term < 200) {
                                stack_values[stack_count] = evaluated_values[(term - 100)];
                                stack_status[stack_count] = evaluated_status[(term - 100)];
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
                                left = stack_values[left_slot];
                                right = stack_values[((left_slot + arity) - 1)];
                                answer_status = 1;
                                for (operand = 0; operand < arity; operand++) {
                                    if ((answer_status == 1) && (stack_status[(left_slot + operand)] != 1)) {
                                        answer_status = stack_status[(left_slot + operand)];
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
                                                        answer_value = Math.trunc(left / right);
                                                    }
                                                }
                                                else {
                                                    if (term == 204) {
                                                        answer_value = Math.min(left, right);
                                                    }
                                                    else {
                                                        if (term == 205) {
                                                            answer_value = Math.max(left, right);
                                                        }
                                                        else {
                                                            if (term == 206) {
                                                                if (left != 0) {
                                                                    answer_value = stack_values[(left_slot + 1)];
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
                                                                                lower = Math.min(stack_values[(left_slot + 1)], right);
                                                                                upper = Math.max(stack_values[(left_slot + 1)], right);
                                                                                answer_value = Math.max(lower, Math.min(upper, left));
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
                                    answer_value = Math.max((-1000), Math.min(1000, answer_value));
                                }
                                stack_count = (left_slot + 1);
                                stack_values[left_slot] = answer_value;
                                stack_status[left_slot] = answer_status;
                            }
                        }
                    }
                    if ((malformed != 0) || (stack_count != 1)) {
                        evaluated_status[cell] = 3;
                    }
                    else {
                        evaluated_status[cell] = stack_status[0];
                        evaluated_values[cell] = stack_values[0];
                    }
                }
            }
            for (cell = 0; cell < cell_count; cell++) {
                if (evaluated_status[cell] == 0) {
                    evaluated_status[cell] = 4;
                }
            }
        }
        if (record_kind == 8) {
            bad_cell = (-1);
            for (cell = 0; cell < cell_count; cell++) {
                if (((changed_mask & (1 << cell)) != 0) && (evaluated_status[cell] != 1)) {
                    if (bad_cell == (-1)) {
                        bad_cell = cell;
                    }
                }
            }
            output.push(String("P"));
            if (guard_failure != (-1)) {
                patch_rejected = 1;
                output.push(String(0));
                output.push(String(1));
                output.push(String(guard_failure));
                output.push(String(0));
            }
            else {
                if (bad_cell != (-1)) {
                    patch_rejected = 1;
                    output.push(String(0));
                    output.push(String(2));
                    output.push(String(bad_cell));
                    output.push(String(evaluated_status[bad_cell]));
                }
                else {
                    output.push(String(1));
                    output.push(String(0));
                    output.push(String(changed_mask));
                    output.push(String(0));
                    for (cell = 0; cell < cell_count; cell++) {
                        if ((changed_mask & (1 << cell)) != 0) {
                            generations[cell] += 1;
                        }
                    }
                }
            }
            if (patch_rejected == 1) {
                for (cell = 0; cell < cell_count; cell++) {
                    cell_types[cell] = saved_types[cell];
                    literal_values[cell] = saved_values[cell];
                    formula_lengths[cell] = saved_lengths[cell];
                }
                for (slot = 0; slot < 96; slot++) {
                    formulas[slot] = saved_formulas[slot];
                }
                changed_mask = 0;
            }
        }
        for (cell = 0; cell < cell_count; cell++) {
            dependency_masks[cell] = (1 << cell);
            if (cell_types[cell] == 1) {
                for (term_index = 0; term_index < formula_lengths[cell]; term_index++) {
                    term = formulas[((cell * 16) + term_index)];
                    if ((term >= 100) && (term < (100 + cell_count))) {
                        dependency_masks[cell] |= (1 << (term - 100));
                    }
                }
            }
        }
        for (pivot = 0; pivot < cell_count; pivot++) {
            for (cell = 0; cell < cell_count; cell++) {
                if ((dependency_masks[cell] & (1 << pivot)) != 0) {
                    dependency_masks[cell] |= dependency_masks[pivot];
                }
            }
        }
        for (cell = 0; cell < cell_count; cell++) {
            if ((dependency_masks[cell] & changed_mask) != 0) {
                cache_valid[cell] = 0;
            }
        }
        if (record_kind == 2) {
            was_hit = cache_valid[query_cell];
            newly_evaluated = 0;
            if (was_hit == 0) {
                for (cell = 0; cell < cell_count; cell++) {
                    if ((dependency_masks[query_cell] & (1 << cell)) != 0) {
                        if (cache_valid[cell] == 0) {
                            newly_evaluated += 1;
                            cache_valid[cell] = 1;
                            cache_status[cell] = evaluated_status[cell];
                            cache_values[cell] = evaluated_values[cell];
                        }
                    }
                }
            }
            output.push(String("E"));
            output.push(String(query_cell));
            output.push(String(cache_status[query_cell]));
            output.push(String(cache_values[query_cell]));
            output.push(String(was_hit));
            output.push(String(newly_evaluated));
        }
        else {
            if (record_kind == 3) {
                output.push(String("S"));
                output.push(String(cell_count));
                for (cell = 0; cell < cell_count; cell++) {
                    output.push(String(generations[cell]));
                    output.push(String(cache_valid[cell]));
                    if (cache_valid[cell] != 0) {
                        output.push(String(cache_status[cell]));
                        output.push(String(cache_values[cell]));
                    }
                    else {
                        output.push(String(0));
                        output.push(String(0));
                    }
                }
            }
            else {
                if (record_kind == 5) {
                    output.push(String("A"));
                    output.push(String(cell_count));
                    for (cell = 0; cell < cell_count; cell++) {
                        output.push(String(dependency_masks[cell]));
                    }
                }
            }
        }
    }
    output.push(String("F"));
    output.push(String(cell_count));
    for (cell = 0; cell < cell_count; cell++) {
        output.push(String(cell_types[cell]));
        output.push(String(formula_lengths[cell]));
        output.push(String(generations[cell]));
        output.push(String(cache_valid[cell]));
        if (cache_valid[cell] != 0) {
            output.push(String(cache_status[cell]));
            output.push(String(cache_values[cell]));
        }
        else {
            output.push(String(0));
            output.push(String(0));
        }
        if (cell_types[cell] == 0) {
            output.push(String(literal_values[cell]));
        }
        else {
            for (term_index = 0; term_index < formula_lengths[cell]; term_index++) {
                output.push(String(formulas[((cell * 16) + term_index)]));
            }
        }
    }
    return output.join(" ");
}
