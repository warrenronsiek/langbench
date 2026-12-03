export function solve(v46) {
  const v0 = v46.trim().split(/\s+/);
  let v1 = 0;
  const v2 = new Set(), v3 = new Map(), v5 = new Set();
  for (let v6 = 1; v6 < 1 + Number(v0[0]) * 3; v6 += 3) {
    const [v37, v8, v9] = v0.slice(v6, v6 + 3);
    if (v2.has(v8)) continue;
    v2.add(v8);
    if (v37 === "A") {
      const v10 = Number(v9);
      v3.set(v8, v10);
      v1 += v10;
    } else if (v3.has(v9) && !v5.has(v9)) {
      v1 -= v3.get(v9);
      v5.add(v9);
    }
  }
  return v1;
}
