export function solve(line) {
    const tokens = line.split(/\s+/).map(Number);
    const [nodeCount, edgeCount] = tokens;
    const edges = Array.from({length: nodeCount}, () => Array(nodeCount).fill(false));
    for (let edgeIndex = 0; edgeIndex < edgeCount; edgeIndex++) {
        const [before, after] = tokens.slice(2 + edgeIndex * 2, 4 + edgeIndex * 2);
        edges[before][after] = true;
    }
    const completed = Array(nodeCount).fill(false);
    const ordering = [];
    for (let step = 0; step < nodeCount; step++) {
        let selected = -1;
        for (let candidate = 0; candidate < nodeCount; candidate++) {
            if (completed[candidate]) continue;
            let available = true;
            for (let predecessor = 0; predecessor < nodeCount; predecessor++) {
                if (edges[predecessor][candidate] && !completed[predecessor]) available = false;
            }
            if (available) { selected = candidate; break; }
        }
        if (selected < 0) return "CYCLE";
        completed[selected] = true;
        ordering.push(String(selected));
    }
    return ordering.join(" ") || "EMPTY";
}
