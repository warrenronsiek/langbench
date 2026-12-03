export function solve(line) {
  const tokens = line.trim().split(/\s+/).map(Number);
  const count = tokens[0];
  let remaining = [];
  for (let offset = 1; offset < count * 2 + 1; offset += 2) remaining.push([tokens[offset], tokens[offset + 1]]);
  for (let offset = count * 2 + 2; offset < tokens.length; offset += 2) {
    const lower = tokens[offset], upper = tokens[offset + 1], pieces = [];
    for (const [start, end] of remaining) {
      if (upper <= start || lower >= end) pieces.push([start, end]);
      else {
        if (start < lower) pieces.push([start, lower]);
        if (upper < end) pieces.push([upper, end]);
      }
    }
    remaining = pieces;
  }
  remaining.sort((left, right) => left[0] - right[0] || left[1] - right[1]);
  let total = 0, boundary = -101;
  for (const [start, end] of remaining) {
    total += Math.max(0, end - Math.max(start, boundary));
    boundary = Math.max(boundary, end);
  }
  return total;
}
