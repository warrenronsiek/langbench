export function solve(v102) {
    const v0 = v102.split(/\s+/).map(Number);
    const [v51, v52, v57] = v0;
    const v3 = new Map(), v53 = new Map(), v54 = new Map(), v30 = [];
    for (let v84 = 0; v84 < v57; v84++) {
        const [v9, now, v8, v10] = v0.slice(3 + v84 * 4, 7 + v84 * 4);
        for (const v59 of v3.keys()) {
            if (v53.get(v59) <= now) {
                v3.delete(v59); v53.delete(v59); v54.delete(v59);
            }
        }
        if (v9 === 0) {
            if (v51 === 0) continue;
            if (!v3.has(v8) && v3.size === v51) {
                let v56 = -1, v58 = Infinity;
                for (const [v59, v99] of v54) {
                    if (v99 < v58) { v56 = v59; v58 = v99; }
                }
                v3.delete(v56); v53.delete(v56); v54.delete(v56);
            }
            v3.set(v8, v10); v53.set(v8, now + v52); v54.set(v8, v84);
        } else if (v3.has(v8)) {
            v30.push(String(v3.get(v8))); v54.set(v8, v84);
        } else v30.push("M");
    }
    return v30.join(" ") || "EMPTY";
}
