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
    long long atom = 0;
    long long atom_count = 0;
    long long body_atom = 0;
    long long body_length = 0;
    long long changed = 0;
    long long command = 0;
    long long command_count = 0;
    long long cursor = 0;
    long long domain = 0;
    long long duplicate_ground = 0;
    long long earlier_rule = 0;
    long long equal_ground = 0;
    long long first_variable = 0;
    long long ground_count = 0;
    long long head_left = 0;
    long long head_predicate = 0;
    long long head_right = 0;
    long long kind = 0;
    long long left = 0;
    long long predicate = 0;
    long long predicate_count = 0;
    long long query_atom = 0;
    long long reached_count = 0;
    long long right = 0;
    long long rule = 0;
    long long rule_count = 0;
    long long rule_part = 0;
    long long satisfied = 0;
    long long second_variable = 0;
    long long slot = 0;
    long long slot_count = 0;
    long long third_variable = 0;
    long long fact_atoms[14] = {0};
    long long active[14] = {0};
    long long truth[36] = {0};
    long long rule_heads[216] = {0};
    long long rule_lengths[216] = {0};
    long long rule_first[216] = {0};
    long long rule_second[216] = {0};
    long long variables[3] = {0};
    long long terms[9] = {0};
    domain = tokens[0];
    predicate_count = tokens[1];
    slot_count = tokens[2];
    rule_count = tokens[3];
    command_count = tokens[4];
    atom_count = ((predicate_count * domain) * domain);
    cursor = 5;
    for (slot = 0; slot < slot_count; slot++) {
        predicate = tokens[cursor];
        left = tokens[(cursor + 1)];
        right = tokens[(cursor + 2)];
        cursor += 3;
        if (predicate >= 0) {
            active[slot] = 1;
            fact_atoms[slot] = ((((predicate * domain) + left) * domain) + right);
        }
    }
    ground_count = 0;
    for (rule = 0; rule < rule_count; rule++) {
        head_predicate = tokens[cursor];
        head_left = tokens[(cursor + 1)];
        head_right = tokens[(cursor + 2)];
        body_length = tokens[(cursor + 3)];
        cursor += 4;
        for (rule_part = 0; rule_part < (body_length * 3); rule_part++) {
            terms[rule_part] = tokens[(cursor + rule_part)];
        }
        cursor += (body_length * 3);
        for (first_variable = 0; first_variable < domain; first_variable++) {
            variables[0] = first_variable;
            for (second_variable = 0; second_variable < domain; second_variable++) {
                variables[1] = second_variable;
                for (third_variable = 0; third_variable < domain; third_variable++) {
                    variables[2] = third_variable;
                    left = head_left;
                    right = head_right;
                    if (left < 0) {
                        left = variables[((-left) - 1)];
                    }
                    if (right < 0) {
                        right = variables[((-right) - 1)];
                    }
                    rule_heads[ground_count] = ((((head_predicate * domain) + left) * domain) + right);
                    rule_lengths[ground_count] = body_length;
                    for (rule_part = 0; rule_part < body_length; rule_part++) {
                        predicate = terms[(rule_part * 3)];
                        left = terms[((rule_part * 3) + 1)];
                        right = terms[((rule_part * 3) + 2)];
                        if (left < 0) {
                            left = variables[((-left) - 1)];
                        }
                        if (right < 0) {
                            right = variables[((-right) - 1)];
                        }
                        body_atom = ((((predicate * domain) + left) * domain) + right);
                        if (rule_part == 0) {
                            rule_first[ground_count] = body_atom;
                        }
                        else {
                            rule_second[ground_count] = body_atom;
                        }
                    }
                    duplicate_ground = 0;
                    for (earlier_rule = 0; earlier_rule < ground_count; earlier_rule++) {
                        equal_ground = 1;
                        if (rule_heads[earlier_rule] != rule_heads[ground_count]) {
                            equal_ground = 0;
                        }
                        if (rule_lengths[earlier_rule] != rule_lengths[ground_count]) {
                            equal_ground = 0;
                        }
                        if ((body_length >= 1) && (rule_first[earlier_rule] != rule_first[ground_count])) {
                            equal_ground = 0;
                        }
                        if ((body_length == 2) && (rule_second[earlier_rule] != rule_second[ground_count])) {
                            equal_ground = 0;
                        }
                        if (equal_ground != 0) {
                            duplicate_ground = 1;
                        }
                    }
                    if (duplicate_ground == 0) {
                        ground_count += 1;
                    }
                }
            }
        }
    }
    for (command = 0; command < command_count; command++) {
        kind = tokens[cursor];
        cursor += 1;
        if (kind == 0) {
            slot = tokens[cursor];
            predicate = tokens[(cursor + 1)];
            left = tokens[(cursor + 2)];
            right = tokens[(cursor + 3)];
            cursor += 4;
            active[slot] = 1;
            fact_atoms[slot] = ((((predicate * domain) + left) * domain) + right);
            emit_text("W");
            emit_number(slot);
        }
        else {
            if (kind == 1) {
                slot = tokens[cursor];
                cursor += 1;
                active[slot] = 0;
                emit_text("D");
                emit_number(slot);
            }
            else {
                for (atom = 0; atom < atom_count; atom++) {
                    truth[atom] = 0;
                }
                for (slot = 0; slot < slot_count; slot++) {
                    if (active[slot] != 0) {
                        truth[fact_atoms[slot]] = 1;
                    }
                }
                changed = 1;
                while (changed != 0) {
                    changed = 0;
                    for (rule = 0; rule < ground_count; rule++) {
                        satisfied = 1;
                        if ((rule_lengths[rule] >= 1) && (truth[rule_first[rule]] == 0)) {
                            satisfied = 0;
                        }
                        if ((rule_lengths[rule] == 2) && (truth[rule_second[rule]] == 0)) {
                            satisfied = 0;
                        }
                        if ((satisfied != 0) && (truth[rule_heads[rule]] == 0)) {
                            truth[rule_heads[rule]] = 1;
                            changed = 1;
                        }
                    }
                }
                if (kind == 3) {
                    emit_text("S");
                    reached_count = 0;
                    for (atom = 0; atom < atom_count; atom++) {
                        reached_count += truth[atom];
                    }
                    emit_number(reached_count);
                    for (atom = 0; atom < atom_count; atom++) {
                        if (truth[atom] != 0) {
                            emit_number(atom);
                        }
                    }
                }
                else {
                    predicate = tokens[cursor];
                    left = tokens[(cursor + 1)];
                    right = tokens[(cursor + 2)];
                    cursor += 3;
                    query_atom = ((((predicate * domain) + left) * domain) + right);
                    if (kind == 2) {
                        emit_text("A");
                        emit_number(truth[query_atom]);
                    }
                    else {
                        emit_text("U");
                        emit_number(kind);
                    }
                }
            }
        }
    }
    for (atom = 0; atom < atom_count; atom++) {
        truth[atom] = 0;
    }
    for (slot = 0; slot < slot_count; slot++) {
        if (active[slot] != 0) {
            truth[fact_atoms[slot]] = 1;
        }
    }
    changed = 1;
    while (changed != 0) {
        changed = 0;
        for (rule = 0; rule < ground_count; rule++) {
            satisfied = 1;
            if ((rule_lengths[rule] >= 1) && (truth[rule_first[rule]] == 0)) {
                satisfied = 0;
            }
            if ((rule_lengths[rule] == 2) && (truth[rule_second[rule]] == 0)) {
                satisfied = 0;
            }
            if ((satisfied != 0) && (truth[rule_heads[rule]] == 0)) {
                truth[rule_heads[rule]] = 1;
                changed = 1;
            }
        }
    }
    emit_text("F");
    reached_count = 0;
    for (atom = 0; atom < atom_count; atom++) {
        reached_count += truth[atom];
    }
    emit_number(reached_count);
    for (atom = 0; atom < atom_count; atom++) {
        if (truth[atom] != 0) {
            emit_number(atom);
        }
    }
    return output;
}
