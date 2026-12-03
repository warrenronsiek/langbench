export function solve(v102) {
    const v0 = v102.split(/\s+/).map(Number);
    let [v45, v57] = v0;
    const v46 = new Map(), v47 = [];
    for (let v84 = 0; v84 < v57; v84++) {
        const [v9, v48, v49] = v0.slice(2 + v84 * 3, 5 + v84 * 3);
        let v50 = 0;
        if (v9 === 0) {
            v45 += v49;
            v50 = v45;
        } else if (v9 === 1) {
            if (!v46.has(v48)) {
                v50 = Math.min(v45, v49);
                v45 -= v50;
                v46.set(v48, v50);
            }
        } else if (v9 === 2) {
            v50 = v46.get(v48) ?? 0;
            v46.delete(v48);
            v45 += v50;
        }
        v47.push(String(v50));
    }
    return (v47.join(" ") || "EMPTY") + " | " + v45;
}
