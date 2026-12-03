def solve(line: str) -> int:
    tokens = list(map(int, line.split()))
    count = tokens[0]
    available = [(tokens[offset], tokens[offset + 1]) for offset in range(1, count * 2 + 1, 2)]
    offset = count * 2 + 1
    remaining = available
    total = 0
    boundary = -101
    for start, end in sorted(remaining):
        total += max(0, end - max(start, boundary))
        boundary = max(boundary, end)
    return total
