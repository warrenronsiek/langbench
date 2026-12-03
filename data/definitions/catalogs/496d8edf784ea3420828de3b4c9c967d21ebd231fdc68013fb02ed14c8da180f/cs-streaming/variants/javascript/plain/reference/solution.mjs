export function solve(line) {
    const tokens = line.split(/\s+/).map(Number);
    const [width, lateness, operationCount] = tokens;
    let watermark = -1;
    const admitted = [], answers = [];
    for (let operationIndex = 0; operationIndex < operationCount; operationIndex++) {
        const [kind, timestamp, amount] = tokens.slice(3 + operationIndex * 3, 6 + operationIndex * 3);
        if (kind === 0) {
            watermark = Math.max(watermark, timestamp);
            if (timestamp >= watermark - lateness) admitted.push([timestamp, amount]);
        } else {
            let total = 0;
            for (const [eventTime, eventAmount] of admitted) {
                if (timestamp - width < eventTime && eventTime <= timestamp) total += eventAmount;
            }
            answers.push(String(total));
        }
    }
    return answers.join(" ") || "EMPTY";
}
