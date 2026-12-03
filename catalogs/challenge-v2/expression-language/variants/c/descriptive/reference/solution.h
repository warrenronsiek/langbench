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
    long long tokens[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        long long code = 999;
        if (token_count < 3) code = strtoll(part, NULL, 10);
        else if (strspn(part, "0123456789") == strlen(part)) code = 10000 + strtoll(part, NULL, 10);
        else if (strcmp(part, "+") == 0) code = 1;
        else if (strcmp(part, "-") == 0) code = 2;
        else if (strcmp(part, "*") == 0) code = 3;
        else if (strcmp(part, "/") == 0) code = 4;
        else if (strcmp(part, "%") == 0) code = 5;
        else if (strcmp(part, "<") == 0) code = 6;
        else if (strcmp(part, "<=") == 0) code = 7;
        else if (strcmp(part, ">") == 0) code = 8;
        else if (strcmp(part, ">=") == 0) code = 9;
        else if (strcmp(part, "==") == 0) code = 10;
        else if (strcmp(part, "!=") == 0) code = 11;
        else if (strcmp(part, "&&") == 0) code = 12;
        else if (strcmp(part, "||") == 0) code = 13;
        else if (strcmp(part, "!") == 0) code = 14;
        else if (strcmp(part, "(") == 0) code = 15;
        else if (strcmp(part, ")") == 0) code = 16;
        else if (strcmp(part, "x") == 0) code = 1001;
        else if (strcmp(part, "y") == 0) code = 1002;
        else if (strcmp(part, "z") == 0) code = 1003;
        tokens[token_count++] = code;
        part = strtok(NULL, " \t\r\n");
    }
    long long evaluation_count = 0;
    long long expect_operand = 0;
    long long left = 0;
    long long matched = 0;
    long long mode = 0;
    long long needed = 0;
    long long node = 0;
    long long node_count = 0;
    long long operand_count = 0;
    long long operator = 0;
    long long operator_count = 0;
    long long parse_error = 0;
    long long phase = 0;
    long long position = 0;
    long long result = 0;
    long long right = 0;
    long long runtime_error = 0;
    long long token = 0;
    long long token_index = 0;
    long long precedence[40] = {0};
    long long operators[512] = {0};
    long long operands[512] = {0};
    long long node_kinds[512] = {0};
    long long node_left[512] = {0};
    long long node_right[512] = {0};
    long long node_values[512] = {0};
    long long evaluation_nodes[512] = {0};
    long long evaluation_phases[512] = {0};
    long long evaluated[512] = {0};
    precedence[13] = 1;
    precedence[12] = 2;
    precedence[10] = 3;
    precedence[11] = 3;
    for (operator = 6; operator < 10; operator++) {
        precedence[operator] = 4;
    }
    precedence[1] = 5;
    precedence[2] = 5;
    for (operator = 3; operator < 6; operator++) {
        precedence[operator] = 6;
    }
    precedence[21] = 7;
    precedence[22] = 7;
    precedence[34] = 7;
    operator_count = 0;
    operand_count = 0;
    node_count = 0;
    expect_operand = 1;
    parse_error = 0;
    for (token_index = 3; token_index < (token_count + 1); token_index++) {
        token = 0;
        if (token_index < token_count) {
            token = tokens[token_index];
        }
        if ((token >= 10000) || ((token >= 1001) && (token <= 1003))) {
            if (expect_operand == 0) {
                parse_error = 1;
                break;
            }
            node_kinds[node_count] = 0;
            if (token >= 10000) {
                node_values[node_count] = (token - 10000);
            }
            else {
                node_values[node_count] = tokens[(token - 1001)];
            }
            operands[operand_count] = node_count;
            operand_count += 1;
            node_count += 1;
            expect_operand = 0;
            continue;
        }
        if (token == 15) {
            if (expect_operand == 0) {
                parse_error = 1;
                break;
            }
            operators[operator_count] = 15;
            operator_count += 1;
            continue;
        }
        if ((token >= 1) && (token <= 14) && (expect_operand == 1)) {
            if ((token == 1) || (token == 2) || (token == 14)) {
                operators[operator_count] = (token + 20);
                operator_count += 1;
                continue;
            }
            parse_error = 1;
            break;
        }
        mode = 0;
        if (token == 0) {
            mode = 3;
        }
        else {
            if (token == 16) {
                mode = 2;
            }
            else {
                if ((token >= 1) && (token <= 13)) {
                    mode = 1;
                }
                else {
                    parse_error = 1;
                    break;
                }
            }
        }
        if (expect_operand == 1) {
            parse_error = 1;
            break;
        }
        matched = 0;
        while (operator_count > 0) {
            operator = operators[(operator_count - 1)];
            if (operator == 15) {
                if (mode == 2) {
                    operator_count -= 1;
                    matched = 1;
                }
                else {
                    if (mode == 3) {
                        parse_error = 1;
                    }
                }
                break;
            }
            if ((mode == 1) && (precedence[operator] < precedence[token])) {
                break;
            }
            operator_count -= 1;
            needed = 2;
            if (operator >= 20) {
                needed = 1;
            }
            if (operand_count < needed) {
                parse_error = 1;
                break;
            }
            node_kinds[node_count] = operator;
            if (needed == 1) {
                operand_count -= 1;
                node_left[node_count] = operands[operand_count];
            }
            else {
                operand_count -= 1;
                node_right[node_count] = operands[operand_count];
                operand_count -= 1;
                node_left[node_count] = operands[operand_count];
            }
            operands[operand_count] = node_count;
            operand_count += 1;
            node_count += 1;
        }
        if (parse_error == 1) {
            break;
        }
        if ((mode == 2) && (matched == 0)) {
            parse_error = 1;
            break;
        }
        if (mode == 1) {
            operators[operator_count] = token;
            operator_count += 1;
            expect_operand = 1;
        }
        else {
            if (mode == 2) {
                expect_operand = 0;
            }
        }
    }
    if ((parse_error == 1) || (operand_count != 1) || (operator_count != 0)) {
        emit_text("PARSE");
        return output;
    }
    evaluation_nodes[0] = operands[0];
    evaluation_count = 1;
    runtime_error = 0;
    while ((evaluation_count > 0) && (runtime_error == 0)) {
        position = (evaluation_count - 1);
        node = evaluation_nodes[position];
        operator = node_kinds[node];
        phase = evaluation_phases[position];
        if (operator == 0) {
            evaluated[node] = node_values[node];
            evaluation_count -= 1;
            continue;
        }
        if (phase == 0) {
            evaluation_phases[position] = 1;
            evaluation_nodes[evaluation_count] = node_left[node];
            evaluation_phases[evaluation_count] = 0;
            evaluation_count += 1;
            continue;
        }
        left = evaluated[node_left[node]];
        if (operator >= 20) {
            if (operator == 21) {
                evaluated[node] = left;
            }
            else {
                if (operator == 22) {
                    evaluated[node] = (-left);
                }
                else {
                    if (left == 0) {
                        evaluated[node] = 1;
                    }
                    else {
                        evaluated[node] = 0;
                    }
                }
            }
            evaluation_count -= 1;
            continue;
        }
        if (phase == 1) {
            if ((operator == 12) && (left == 0)) {
                evaluated[node] = 0;
                evaluation_count -= 1;
                continue;
            }
            if ((operator == 13) && (left != 0)) {
                evaluated[node] = 1;
                evaluation_count -= 1;
                continue;
            }
            evaluation_phases[position] = 2;
            evaluation_nodes[evaluation_count] = node_right[node];
            evaluation_phases[evaluation_count] = 0;
            evaluation_count += 1;
            continue;
        }
        right = evaluated[node_right[node]];
        result = 0;
        if (operator == 1) {
            result = (left + right);
        }
        else {
            if (operator == 2) {
                result = (left - right);
            }
            else {
                if (operator == 3) {
                    result = (left * right);
                }
                else {
                    if ((operator == 4) || (operator == 5)) {
                        if (right == 0) {
                            runtime_error = 1;
                        }
                        else {
                            if (operator == 4) {
                                result = (left / right);
                            }
                            else {
                                result = (left - ((left / right) * right));
                            }
                        }
                    }
                    else {
                        if (operator == 6) {
                            if (left < right) {
                                result = 1;
                            }
                        }
                        else {
                            if (operator == 7) {
                                if (left <= right) {
                                    result = 1;
                                }
                            }
                            else {
                                if (operator == 8) {
                                    if (left > right) {
                                        result = 1;
                                    }
                                }
                                else {
                                    if (operator == 9) {
                                        if (left >= right) {
                                            result = 1;
                                        }
                                    }
                                    else {
                                        if (operator == 10) {
                                            if (left == right) {
                                                result = 1;
                                            }
                                        }
                                        else {
                                            if (operator == 11) {
                                                if (left != right) {
                                                    result = 1;
                                                }
                                            }
                                            else {
                                                if ((operator == 12) || (operator == 13)) {
                                                    if (right != 0) {
                                                        result = 1;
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
        evaluated[node] = result;
        evaluation_count -= 1;
    }
    if (runtime_error == 1) {
        emit_text("DIV0");
    }
    else {
        emit_number(evaluated[operands[0]]);
    }
    return output;
}
