def solve(line):
    tokens = list(map(int, line.split()))
    capacity, ttl, operation_count = tokens[:3]
    values, expiries, accessed = {}, {}, {}
    answers = []
    for operation_index in range(operation_count):
        kind, now, key, value = tokens[3 + operation_index * 4:7 + operation_index * 4]
        for stored_key in list(values):
            if expiries[stored_key] <= now:
                del values[stored_key]
                del expiries[stored_key]
                del accessed[stored_key]
        if kind == 0:
            if capacity == 0:
                continue
            if key not in values and len(values) == capacity:
                oldest = min(accessed, key=accessed.get)
                del values[oldest]
                del expiries[oldest]
                del accessed[oldest]
            values[key] = value
            expiries[key] = now + ttl
            accessed[key] = operation_index
        elif key in values:
            answers.append(str(values[key]))
            accessed[key] = operation_index
        else:
            answers.append("M")
    return " ".join(answers) or "EMPTY"
