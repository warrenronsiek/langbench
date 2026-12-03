def solve(line):
    tokens = list(map(int, line.split()))
    node_count, edge_count = tokens[:2]
    edges = [[False] * node_count for _ in range(node_count)]
    for edge_index in range(edge_count):
        before, after = tokens[2 + edge_index * 2:4 + edge_index * 2]
        edges[before][after] = True
    completed = [False] * node_count
    ordering = []
    for step in range(node_count):
        selected = -1
        for candidate in range(node_count):
            if completed[candidate]:
                continue
            available = True
            for predecessor in range(node_count):
                if edges[predecessor][candidate] and not completed[predecessor]:
                    available = False
            if available:
                selected = candidate
                break
        if selected < 0:
            return "CYCLE"
        completed[selected] = True
        ordering.append(str(selected))
    return " ".join(ordering) or "EMPTY"
