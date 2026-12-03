export function solve(line) {
    const tokens = line.split(/\s+/).map(Number);
    let [stock, operationCount] = tokens;
    const reservations = new Map(), receipts = [];
    for (let operationIndex = 0; operationIndex < operationCount; operationIndex++) {
        const [kind, identity, quantity] = tokens.slice(2 + operationIndex * 3, 5 + operationIndex * 3);
        let receipt = 0;
        if (kind === 0) {
            stock += quantity;
            receipt = stock;
        } else if (kind === 1) {
            if (!reservations.has(identity)) {
                receipt = Math.min(stock, quantity);
                stock -= receipt;
                reservations.set(identity, receipt);
            }
        } else if (kind === 2) {
            receipt = reservations.get(identity) ?? 0;
            reservations.delete(identity);
            stock += receipt;
        }
        receipts.push(String(receipt));
    }
    return (receipts.join(" ") || "EMPTY") + " | " + stock;
}
