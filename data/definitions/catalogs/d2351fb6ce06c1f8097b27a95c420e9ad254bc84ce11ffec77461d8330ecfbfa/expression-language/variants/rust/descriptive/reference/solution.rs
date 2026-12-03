pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().enumerate().map(|(index, part)| {
        if index < 3 { return part.parse::<i64>().unwrap(); }
        if part.bytes().all(|byte| byte.is_ascii_digit()) { return 10000 + part.parse::<i64>().unwrap(); }
        match part { "+" => 1, "-" => 2, "*" => 3, "/" => 4, "%" => 5, "<" => 6, "<=" => 7, ">" => 8, ">=" => 9, "==" => 10, "!=" => 11, "&&" => 12, "||" => 13, "!" => 14, "(" => 15, ")" => 16, "x" => 1001, "y" => 1002, "z" => 1003, _ => 999 }
    }).collect();
    let mut evaluation_count: i64 = 0;
    let mut expect_operand: i64 = 0;
    let mut left: i64 = 0;
    let mut matched: i64 = 0;
    let mut mode: i64 = 0;
    let mut needed: i64 = 0;
    let mut node: i64 = 0;
    let mut node_count: i64 = 0;
    let mut operand_count: i64 = 0;
    let mut operator: i64 = 0;
    let mut operator_count: i64 = 0;
    let mut parse_error: i64 = 0;
    let mut phase: i64 = 0;
    let mut position: i64 = 0;
    let mut result: i64 = 0;
    let mut right: i64 = 0;
    let mut runtime_error: i64 = 0;
    let mut token: i64 = 0;
    let mut token_index: i64 = 0;
    let mut precedence: Vec<i64> = vec![0; 40];
    let mut operators: Vec<i64> = vec![0; 512];
    let mut operands: Vec<i64> = vec![0; 512];
    let mut node_kinds: Vec<i64> = vec![0; 512];
    let mut node_left: Vec<i64> = vec![0; 512];
    let mut node_right: Vec<i64> = vec![0; 512];
    let mut node_values: Vec<i64> = vec![0; 512];
    let mut evaluation_nodes: Vec<i64> = vec![0; 512];
    let mut evaluation_phases: Vec<i64> = vec![0; 512];
    let mut evaluated: Vec<i64> = vec![0; 512];
    precedence[(13) as usize] = 1;
    precedence[(12) as usize] = 2;
    precedence[(10) as usize] = 3;
    precedence[(11) as usize] = 3;
    for operator in 6..10 {
        precedence[(operator) as usize] = 4;
    }
    precedence[(1) as usize] = 5;
    precedence[(2) as usize] = 5;
    for operator in 3..6 {
        precedence[(operator) as usize] = 6;
    }
    precedence[(21) as usize] = 7;
    precedence[(22) as usize] = 7;
    precedence[(34) as usize] = 7;
    operator_count = 0;
    operand_count = 0;
    node_count = 0;
    expect_operand = 1;
    parse_error = 0;
    for token_index in 3..(tokens.len() as i64 + 1) {
        token = 0;
        if (token_index < tokens.len() as i64) {
            token = tokens[(token_index) as usize];
        }
        if ((token >= 10000) || ((token >= 1001) && (token <= 1003))) {
            if (expect_operand == 0) {
                parse_error = 1;
                break;
            }
            node_kinds[(node_count) as usize] = 0;
            if (token >= 10000) {
                node_values[(node_count) as usize] = (token - 10000);
            }
            else {
                node_values[(node_count) as usize] = tokens[((token - 1001)) as usize];
            }
            operands[(operand_count) as usize] = node_count;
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
            operators[(operator_count) as usize] = 15;
            operator_count += 1;
            continue;
        }
        if ((token >= 1) && (token <= 14) && (expect_operand == 1)) {
            if ((token == 1) || (token == 2) || (token == 14)) {
                operators[(operator_count) as usize] = (token + 20);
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
            operator = operators[((operator_count - 1)) as usize];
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
            if ((mode == 1) && (precedence[(operator) as usize] < precedence[(token) as usize])) {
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
            node_kinds[(node_count) as usize] = operator;
            if (needed == 1) {
                operand_count -= 1;
                node_left[(node_count) as usize] = operands[(operand_count) as usize];
            }
            else {
                operand_count -= 1;
                node_right[(node_count) as usize] = operands[(operand_count) as usize];
                operand_count -= 1;
                node_left[(node_count) as usize] = operands[(operand_count) as usize];
            }
            operands[(operand_count) as usize] = node_count;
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
            operators[(operator_count) as usize] = token;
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
        output.push(("PARSE").to_string());
        return output.join(" ");
    }
    evaluation_nodes[(0) as usize] = operands[(0) as usize];
    evaluation_count = 1;
    runtime_error = 0;
    while ((evaluation_count > 0) && (runtime_error == 0)) {
        position = (evaluation_count - 1);
        node = evaluation_nodes[(position) as usize];
        operator = node_kinds[(node) as usize];
        phase = evaluation_phases[(position) as usize];
        if (operator == 0) {
            evaluated[(node) as usize] = node_values[(node) as usize];
            evaluation_count -= 1;
            continue;
        }
        if (phase == 0) {
            evaluation_phases[(position) as usize] = 1;
            evaluation_nodes[(evaluation_count) as usize] = node_left[(node) as usize];
            evaluation_phases[(evaluation_count) as usize] = 0;
            evaluation_count += 1;
            continue;
        }
        left = evaluated[(node_left[(node) as usize]) as usize];
        if (operator >= 20) {
            if (operator == 21) {
                evaluated[(node) as usize] = left;
            }
            else {
                if (operator == 22) {
                    evaluated[(node) as usize] = (-left);
                }
                else {
                    if (left == 0) {
                        evaluated[(node) as usize] = 1;
                    }
                    else {
                        evaluated[(node) as usize] = 0;
                    }
                }
            }
            evaluation_count -= 1;
            continue;
        }
        if (phase == 1) {
            if ((operator == 12) && (left == 0)) {
                evaluated[(node) as usize] = 0;
                evaluation_count -= 1;
                continue;
            }
            if ((operator == 13) && (left != 0)) {
                evaluated[(node) as usize] = 1;
                evaluation_count -= 1;
                continue;
            }
            evaluation_phases[(position) as usize] = 2;
            evaluation_nodes[(evaluation_count) as usize] = node_right[(node) as usize];
            evaluation_phases[(evaluation_count) as usize] = 0;
            evaluation_count += 1;
            continue;
        }
        right = evaluated[(node_right[(node) as usize]) as usize];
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
        evaluated[(node) as usize] = result;
        evaluation_count -= 1;
    }
    if (runtime_error == 1) {
        output.push(("DIV0").to_string());
    }
    else {
        output.push((evaluated[(operands[(0) as usize]) as usize]).to_string());
    }
    output.join(" ")
}
