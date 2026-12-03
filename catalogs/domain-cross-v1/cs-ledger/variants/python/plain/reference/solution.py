def solve(line: str) -> int:
    tokens = line.split()
    balance = 0
    seen = set()
    additions = {}
    reversed_ids = set()
    for offset in range(1, 1 + int(tokens[0]) * 3, 3):
        kind, event_id, value = tokens[offset:offset + 3]
        if event_id in seen:
            continue
        seen.add(event_id)
        if kind == "A":
            amount = int(value)
            additions[event_id] = amount
            balance += amount
        elif value in additions and value not in reversed_ids:
            balance -= additions[value]
            reversed_ids.add(value)
    return balance
