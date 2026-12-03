export function solve(v46) {
  const v0 = v46.trim().split(/\s+/);
  const [v23, v24] = v0;
  let v25 = false;
  for (let v6 = 3; v6 < 3 + Number(v0[2]) * 3; v6 += 3) {
    const [v26, v28, v29] = v0.slice(v6, v6 + 3);
    let v31 = v29 === "*" || v29 === v24;
    if (v29.endsWith("/*")) v31 = v24.startsWith(v29.slice(0, -1));
    if ((v28 === "*" || v28 === v23) && v31) {
      if (v26 === "deny") return 0;
      v25 = true;
    }
  }
  return Number(v25);
}
