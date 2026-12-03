export function solve(line) {
    const tokens = line.split(/\s+/).map(Number);
    const operationCount = tokens[2];
    const admitted = [], answers = [];
    for (let operationIndex = 0; operationIndex < operationCount; operationIndex++) {
        const [kind, timestamp, amount] = tokens.slice(3 + operationIndex * 3, 6 + operationIndex * 3);
        if (kind === 0) {
            admitted.push(amount);
        } else {
            let total = 0;
            for (const eventAmount of admitted) total += eventAmount;
            answers.push(String(total));
        }
    }
    return answers.join(" ") || "EMPTY";
}
