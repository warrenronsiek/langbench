def solve(line):
    tokens = list(map(int, line.split()))
    width, lateness, operation_count = tokens[:3]
    watermark = -1
    admitted = []
    answers = []
    for operation_index in range(operation_count):
        kind, timestamp, amount = tokens[3 + operation_index * 3:6 + operation_index * 3]
        if kind == 0:
            watermark = max(watermark, timestamp)
            if timestamp >= watermark - lateness:
                admitted.append((timestamp, amount))
        else:
            total = 0
            for event_time, event_amount in admitted:
                if timestamp - width < event_time <= timestamp:
                    total += event_amount
            answers.append(str(total))
    return " ".join(answers) or "EMPTY"
