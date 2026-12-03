def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    parts = line.split()
    tokens = list(map(int, parts[:3]))
    symbols = {'+': 1, '-': 2, '*': 3, '/': 4, '%': 5, '<': 6, '<=': 7, '>': 8, '>=': 9, '==': 10, '!=': 11, '&&': 12, '||': 13, '!': 14, '(': 15, ')': 16, 'x': 1001, 'y': 1002, 'z': 1003}
    tokens += [10000 + int(part) if part.isascii() and part.isdecimal() else symbols.get(part, 999) for part in parts[3:]]
    def quotient(left, right):
        return int(left / right)
    precedence = [0] * 40
    precedence[13] = 1
    precedence[12] = 2
    precedence[10] = 3
    precedence[11] = 3
    for operator in range(6, 10):
        precedence[operator] = 4
    precedence[1] = 5
    precedence[2] = 5
    for operator in range(3, 6):
        precedence[operator] = 6
    precedence[21] = 7
    precedence[22] = 7
    precedence[34] = 7
    operators = [0] * 512
    operands = [0] * 512
    node_kinds = [0] * 512
    node_left = [0] * 512
    node_right = [0] * 512
    node_values = [0] * 512
    operator_count = 0
    operand_count = 0
    node_count = 0
    expect_operand = 1
    parse_error = 0
    for token_index in range(3, len(tokens) + 1):
        token = 0
        if token_index < len(tokens):
            token = tokens[token_index]
        if token >= 10000 or (token >= 1001 and token <= 1003):
            if expect_operand == 0:
                parse_error = 1
                break
            node_kinds[node_count] = 0
            if token >= 10000:
                node_values[node_count] = token - 10000
            else:
                node_values[node_count] = tokens[token - 1001]
            operands[operand_count] = node_count
            operand_count += 1
            node_count += 1
            expect_operand = 0
            continue
        if token == 15:
            if expect_operand == 0:
                parse_error = 1
                break
            operators[operator_count] = 15
            operator_count += 1
            continue
        if token >= 1 and token <= 14 and (expect_operand == 1):
            if token == 1 or token == 2 or token == 14:
                operators[operator_count] = token + 20
                operator_count += 1
                continue
            parse_error = 1
            break
        mode = 0
        if token == 0:
            mode = 3
        elif token == 16:
            mode = 2
        elif token >= 1 and token <= 13:
            mode = 1
        else:
            parse_error = 1
            break
        if expect_operand == 1:
            parse_error = 1
            break
        matched = 0
        while operator_count > 0:
            operator = operators[operator_count - 1]
            if operator == 15:
                if mode == 2:
                    operator_count -= 1
                    matched = 1
                elif mode == 3:
                    parse_error = 1
                break
            if mode == 1 and precedence[operator] < precedence[token]:
                break
            operator_count -= 1
            needed = 2
            if operator >= 20:
                needed = 1
            if operand_count < needed:
                parse_error = 1
                break
            node_kinds[node_count] = operator
            if needed == 1:
                operand_count -= 1
                node_left[node_count] = operands[operand_count]
            else:
                operand_count -= 1
                node_right[node_count] = operands[operand_count]
                operand_count -= 1
                node_left[node_count] = operands[operand_count]
            operands[operand_count] = node_count
            operand_count += 1
            node_count += 1
        if parse_error == 1:
            break
        if mode == 2 and matched == 0:
            parse_error = 1
            break
        if mode == 1:
            operators[operator_count] = token
            operator_count += 1
            expect_operand = 1
        elif mode == 2:
            expect_operand = 0
    if parse_error == 1 or operand_count != 1 or operator_count != 0:
        emit('PARSE')
        return " ".join(output)
    evaluation_nodes = [0] * 512
    evaluation_phases = [0] * 512
    evaluated = [0] * 512
    evaluation_nodes[0] = operands[0]
    evaluation_count = 1
    runtime_error = 0
    while evaluation_count > 0 and runtime_error == 0:
        position = evaluation_count - 1
        node = evaluation_nodes[position]
        operator = node_kinds[node]
        phase = evaluation_phases[position]
        if operator == 0:
            evaluated[node] = node_values[node]
            evaluation_count -= 1
            continue
        if phase == 0:
            evaluation_phases[position] = 1
            evaluation_nodes[evaluation_count] = node_left[node]
            evaluation_phases[evaluation_count] = 0
            evaluation_count += 1
            continue
        left = evaluated[node_left[node]]
        if operator >= 20:
            if operator == 21:
                evaluated[node] = left
            elif operator == 22:
                evaluated[node] = -left
            elif left == 0:
                evaluated[node] = 1
            else:
                evaluated[node] = 0
            evaluation_count -= 1
            continue
        if phase == 1:
            if operator == 12 and left == 0:
                evaluated[node] = 0
                evaluation_count -= 1
                continue
            if operator == 13 and left != 0:
                evaluated[node] = 1
                evaluation_count -= 1
                continue
            evaluation_phases[position] = 2
            evaluation_nodes[evaluation_count] = node_right[node]
            evaluation_phases[evaluation_count] = 0
            evaluation_count += 1
            continue
        right = evaluated[node_right[node]]
        result = 0
        if operator == 1:
            result = left + right
        elif operator == 2:
            result = left - right
        elif operator == 3:
            result = left * right
        elif operator == 4 or operator == 5:
            if right == 0:
                runtime_error = 1
            elif operator == 4:
                result = quotient(left, right)
            else:
                result = left - quotient(left, right) * right
        elif operator == 6:
            if left < right:
                result = 1
        elif operator == 7:
            if left <= right:
                result = 1
        elif operator == 8:
            if left > right:
                result = 1
        elif operator == 9:
            if left >= right:
                result = 1
        elif operator == 10:
            if left == right:
                result = 1
        elif operator == 11:
            if left != right:
                result = 1
        elif operator == 12 or operator == 13:
            if right != 0:
                result = 1
        evaluated[node] = result
        evaluation_count -= 1
    if runtime_error == 1:
        emit('DIV0')
    else:
        emit(evaluated[operands[0]])
    return " ".join(output)
