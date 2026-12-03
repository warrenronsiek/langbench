def solve(line: str) -> int:
    tokens = line.split()
    balance = 0
    for offset in range(1, 1 + int(tokens[0]) * 3, 3):
        kind, event_id, value = tokens[offset:offset + 3]
        if kind == "A":
            balance += int(value)
    return balance
