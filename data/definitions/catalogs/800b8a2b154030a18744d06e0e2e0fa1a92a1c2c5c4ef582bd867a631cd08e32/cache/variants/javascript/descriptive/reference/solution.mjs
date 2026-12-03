export function solve(line) {
    const tokens = line.split(/\s+/).map(Number);
    const [capacity, ttl, operationCount] = tokens;
    const values = new Map(), expiries = new Map(), accessed = new Map(), answers = [];
    for (let operationIndex = 0; operationIndex < operationCount; operationIndex++) {
        const [kind, now, key, value] = tokens.slice(3 + operationIndex * 4, 7 + operationIndex * 4);
        for (const storedKey of values.keys()) {
            if (expiries.get(storedKey) <= now) {
                values.delete(storedKey); expiries.delete(storedKey); accessed.delete(storedKey);
            }
        }
        if (kind === 0) {
            if (capacity === 0) continue;
            if (!values.has(key) && values.size === capacity) {
                let oldest = -1, oldestAge = Infinity;
                for (const [storedKey, age] of accessed) {
                    if (age < oldestAge) { oldest = storedKey; oldestAge = age; }
                }
                values.delete(oldest); expiries.delete(oldest); accessed.delete(oldest);
            }
            values.set(key, value); expiries.set(key, now + ttl); accessed.set(key, operationIndex);
        } else if (values.has(key)) {
            answers.push(String(values.get(key))); accessed.set(key, operationIndex);
        } else answers.push("M");
    }
    return answers.join(" ") || "EMPTY";
}
