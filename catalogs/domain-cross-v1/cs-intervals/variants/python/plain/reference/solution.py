def solve(line: str) -> int:
    tokens = list(map(int, line.split()))
    count = tokens[0]
    available = [(tokens[offset], tokens[offset + 1]) for offset in range(1, count * 2 + 1, 2)]
    offset = count * 2 + 1
    excluded = [(tokens[index], tokens[index + 1]) for index in range(offset + 1, len(tokens), 2)]
    remaining = available
    for lower, upper in excluded:
        pieces = []
        for start, end in remaining:
            if upper <= start or lower >= end:
                pieces.append((start, end))
            else:
                if start < lower:
                    pieces.append((start, lower))
                if upper < end:
                    pieces.append((upper, end))
        remaining = pieces
    total = 0
    boundary = -101
    for start, end in sorted(remaining):
        total += max(0, end - max(start, boundary))
        boundary = max(boundary, end)
    return total
