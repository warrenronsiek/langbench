export function solve(line) {
  const tokens = line.trim().split(/\s+/);
  let balance = 0;
  for (let offset = 1; offset < 1 + Number(tokens[0]) * 3; offset += 3) {
    const [kind, eventId, value] = tokens.slice(offset, offset + 3);
    if (kind === "A") balance += Number(value);
  }
  return balance;
}
