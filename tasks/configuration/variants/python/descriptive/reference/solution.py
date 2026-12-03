def solve(line):
    tokens = list(map(int, line.split()))
    key_count, layer_count = tokens[:2]
    values = ["M"] * key_count
    cursor = 2
    for layer_index in range(layer_count):
        entry_count = tokens[cursor]
        cursor += 1
        for entry_index in range(entry_count):
            key, kind, value = tokens[cursor:cursor + 3]
            cursor += 3
            if kind == 0:
                values[key] = str(value)
            elif kind == 1:
                values[key] = "N"
            elif kind == 2:
                values[key] = "M"
    return " ".join(values)
