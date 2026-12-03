export function solve(line) {
    const output = [];
    const symbols = {"+": 1, "-": 2, "*": 3, "/": 4, "%": 5, "<": 6, "<=": 7, ">": 8, ">=": 9, "==": 10, "!=": 11, "&&": 12, "||": 13, "!": 14, "(": 15, ")": 16, "x": 1001, "y": 1002, "z": 1003};
    const tokens = line.trim().split(/\s+/).map((part, index) => index < 3 ? Number(part) : /^\d+$/.test(part) ? 10000 + Number(part) : (symbols[part] ?? 999));
    let evaluation_count = 0;
    let expect_operand = 0;
    let left = 0;
    let matched = 0;
    let mode = 0;
    let needed = 0;
    let node = 0;
    let node_count = 0;
    let operand_count = 0;
    let operator = 0;
    let operator_count = 0;
    let parse_error = 0;
    let phase = 0;
    let position = 0;
    let result = 0;
    let right = 0;
    let runtime_error = 0;
    let token = 0;
    let token_index = 0;
    const precedence = Array(40).fill(0);
    const operators = Array(512).fill(0);
    const operands = Array(512).fill(0);
    const node_kinds = Array(512).fill(0);
    const node_left = Array(512).fill(0);
    const node_right = Array(512).fill(0);
    const node_values = Array(512).fill(0);
    const evaluation_nodes = Array(512).fill(0);
    const evaluation_phases = Array(512).fill(0);
    const evaluated = Array(512).fill(0);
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
    for (token_index = 3; token_index < (tokens.length + 1); token_index++) {
        token = 0;
        if (token_index < tokens.length) {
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
        output.push(String("PARSE"));
        return output.join(" ");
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
                                result = Math.trunc(left / right);
                            }
                            else {
                                result = (left - (Math.trunc(left / right) * right));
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
        output.push(String("DIV0"));
    }
    else {
        output.push(String(evaluated[operands[0]]));
    }
    return output.join(" ");
}
