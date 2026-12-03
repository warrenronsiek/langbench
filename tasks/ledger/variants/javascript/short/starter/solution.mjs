export function solve(v46) {
  const v0 = v46.trim().split(/\s+/);
  let v1 = 0;
  for (let v6 = 1; v6 < 1 + Number(v0[0]) * 3; v6 += 3) {
    const [v37, v8, v9] = v0.slice(v6, v6 + 3);
    if (v37 === "A") v1 += Number(v9);
  }
  return v1;
}
