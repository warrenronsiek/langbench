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
    long long answer_status = 0;
    long long answer_value = 0;
    long long arity = 0;
    long long bad_cell = 0;
    long long cell = 0;
    long long cell_count = 0;
    long long changed_mask = 0;
    long long cursor = 0;
    long long evaluation_pass = 0;
    long long expected_generation = 0;
    long long guard_failure = 0;
    long long left = 0;
    long long left_slot = 0;
    long long lower = 0;
    long long malformed = 0;
    long long newly_evaluated = 0;
    long long operand = 0;
    long long operation_count = 0;
    long long operation_index = 0;
    long long patch_count = 0;
    long long patch_cursor = 0;
    long long patch_rejected = 0;
    long long payload_length = 0;
    long long payload_start = 0;
    long long pivot = 0;
    long long query_cell = 0;
    long long ready = 0;
    long long record_kind = 0;
    long long right = 0;
    long long slot = 0;
    long long stack_count = 0;
    long long term = 0;
    long long term_index = 0;
    long long update_index = 0;
    long long update_kind = 0;
    long long update_length = 0;
    long long upper = 0;
    long long was_hit = 0;
    long long cell_types[6] = {0};
    long long literal_values[6] = {0};
    long long formula_lengths[6] = {0};
    long long formulas[96] = {0};
    long long generations[6] = {0};
    long long cache_valid[6] = {0};
    long long cache_values[6] = {0};
    long long cache_status[6] = {0};
    long long dependency_masks[6] = {0};
    long long evaluated_values[6] = {0};
    long long evaluated_status[6] = {0};
    long long stack_values[32] = {0};
    long long stack_status[32] = {0};
    long long saved_types[6] = {0};
    long long saved_values[6] = {0};
    long long saved_lengths[6] = {0};
    long long saved_formulas[96] = {0};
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
            emit_text("W");
            emit_number(cell);
            emit_number(generations[cell]);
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
                emit_text("W");
                emit_number(cell);
                emit_number(generations[cell]);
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
                            emit_text("C");
                            if (generations[cell] == tokens[(payload_start + 1)]) {
                                cell_types[cell] = 0;
                                literal_values[cell] = tokens[(payload_start + 2)];
                                formula_lengths[cell] = 0;
                                generations[cell] += 1;
                                changed_mask = (1 << cell);
                                emit_number(1);
                            }
                            else {
                                emit_number(0);
                            }
                            emit_number(generations[cell]);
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
                                emit_text("U");
                                emit_number(record_kind);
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
                                                        answer_value = (left / right);
                                                    }
                                                }
                                                else {
                                                    if (term == 204) {
                                                        answer_value = number_min(left, right);
                                                    }
                                                    else {
                                                        if (term == 205) {
                                                            answer_value = number_max(left, right);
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
                                                                                lower = number_min(stack_values[(left_slot + 1)], right);
                                                                                upper = number_max(stack_values[(left_slot + 1)], right);
                                                                                answer_value = number_max(lower, number_min(upper, left));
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
                                    answer_value = number_max((-1000), number_min(1000, answer_value));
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
            emit_text("P");
            if (guard_failure != (-1)) {
                patch_rejected = 1;
                emit_number(0);
                emit_number(1);
                emit_number(guard_failure);
                emit_number(0);
            }
            else {
                if (bad_cell != (-1)) {
                    patch_rejected = 1;
                    emit_number(0);
                    emit_number(2);
                    emit_number(bad_cell);
                    emit_number(evaluated_status[bad_cell]);
                }
                else {
                    emit_number(1);
                    emit_number(0);
                    emit_number(changed_mask);
                    emit_number(0);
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
            emit_text("E");
            emit_number(query_cell);
            emit_number(cache_status[query_cell]);
            emit_number(cache_values[query_cell]);
            emit_number(was_hit);
            emit_number(newly_evaluated);
        }
        else {
            if (record_kind == 3) {
                emit_text("S");
                emit_number(cell_count);
                for (cell = 0; cell < cell_count; cell++) {
                    emit_number(generations[cell]);
                    emit_number(cache_valid[cell]);
                    if (cache_valid[cell] != 0) {
                        emit_number(cache_status[cell]);
                        emit_number(cache_values[cell]);
                    }
                    else {
                        emit_number(0);
                        emit_number(0);
                    }
                }
            }
            else {
                if (record_kind == 5) {
                    emit_text("A");
                    emit_number(cell_count);
                    for (cell = 0; cell < cell_count; cell++) {
                        emit_number(dependency_masks[cell]);
                    }
                }
            }
        }
    }
    emit_text("F");
    emit_number(cell_count);
    for (cell = 0; cell < cell_count; cell++) {
        emit_number(cell_types[cell]);
        emit_number(formula_lengths[cell]);
        emit_number(generations[cell]);
        emit_number(cache_valid[cell]);
        if (cache_valid[cell] != 0) {
            emit_number(cache_status[cell]);
            emit_number(cache_values[cell]);
        }
        else {
            emit_number(0);
            emit_number(0);
        }
        if (cell_types[cell] == 0) {
            emit_number(literal_values[cell]);
        }
        else {
            for (term_index = 0; term_index < formula_lengths[cell]; term_index++) {
                emit_number(formulas[((cell * 16) + term_index)]);
            }
        }
    }
    return output;
}
