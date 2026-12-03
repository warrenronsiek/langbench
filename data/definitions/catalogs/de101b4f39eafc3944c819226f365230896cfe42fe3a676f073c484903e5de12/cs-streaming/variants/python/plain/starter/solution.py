def solve(line):
    tokens = list(map(int, line.split()))
    operation_count = tokens[2]
    admitted = []
    answers = []
    for operation_index in range(operation_count):
        kind, timestamp, amount = tokens[3 + operation_index * 3:6 + operation_index * 3]
        if kind == 0:
            admitted.append(amount)
        else:
            total = 0
            for event_amount in admitted:
                total += event_amount
            answers.append(str(total))
    return " ".join(answers) or "EMPTY"
