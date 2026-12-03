export function solve(line) {
    const tokens = line.split(/\s+/).map(Number);
    const [jobCount, maxAttempts, eventCount] = tokens;
    const states = Array(jobCount).fill("pending"), attempts = Array(jobCount).fill(0);
    for (let eventIndex = 0; eventIndex < eventCount; eventIndex++) {
        const [kind, job] = tokens.slice(3 + eventIndex * 2, 5 + eventIndex * 2);
        if (kind === 0 && states[job] === "pending") {
            states[job] = "running"; attempts[job]++;
        } else if (kind === 1 && states[job] === "running") states[job] = "succeeded";
        else if (kind === 2 && states[job] === "running") {
            states[job] = attempts[job] < maxAttempts ? "pending" : "failed";
        } else if (kind === 3 && ["pending", "running"].includes(states[job])) states[job] = "cancelled";
    }
    return states.map((state, job) => state + ":" + attempts[job]).join(" ");
}
