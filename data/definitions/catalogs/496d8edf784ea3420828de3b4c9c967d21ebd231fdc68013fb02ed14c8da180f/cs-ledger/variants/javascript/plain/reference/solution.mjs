export function solve(line) {
  const tokens = line.trim().split(/\s+/);
  let balance = 0;
  const seen = new Set(), additions = new Map(), reversedIds = new Set();
  for (let offset = 1; offset < 1 + Number(tokens[0]) * 3; offset += 3) {
    const [kind, eventId, value] = tokens.slice(offset, offset + 3);
    if (seen.has(eventId)) continue;
    seen.add(eventId);
    if (kind === "A") {
      const amount = Number(value);
      additions.set(eventId, amount);
      balance += amount;
    } else if (additions.has(value) && !reversedIds.has(value)) {
      balance -= additions.get(value);
      reversedIds.add(value);
    }
  }
  return balance;
}
