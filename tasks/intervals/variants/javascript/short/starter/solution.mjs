export function solve(v46) {
  const v0 = v46.trim().split(/\s+/).map(Number);
  const v21 = v0[0];
  let v13 = [];
  for (let v6 = 1; v6 < v21 * 2 + 1; v6 += 2) v13.push([v0[v6], v0[v6 + 1]]);
  v13.sort((v42, v43) => v42[0] - v43[0] || v42[1] - v43[1]);
  let v19 = 0, v20 = -101;
  for (const [v17, v18] of v13) {
    v19 += Math.max(0, v18 - Math.max(v17, v20));
    v20 = Math.max(v20, v18);
  }
  return v19;
}
