export function solve(v102) {
    const v0 = v102.split(/\s+/).map(Number);
    const [v81, v82] = v0;
    const v13 = Array.from({length: v81}, () => Array(v81).fill(false));
    for (let v83 = 0; v83 < v82; v83++) {
        const [v15, v16] = v0.slice(2 + v83 * 2, 4 + v83 * 2);
        v13[v15][v16] = true;
    }
    const v17 = Array(v81).fill(false);
    const v18 = [];
    for (let v19 = 0; v19 < v81; v19++) {
        let v23 = -1;
        for (let v20 = 0; v20 < v81; v20++) {
            if (v17[v20]) continue;
            let v21 = true;
            for (let v22 = 0; v22 < v81; v22++) {
                if (v13[v22][v20] && !v17[v22]) v21 = false;
            }
            if (v21) { v23 = v20; break; }
        }
        if (v23 < 0) return "CYCLE";
        v17[v23] = true;
        v18.push(String(v23));
    }
    return v18.join(" ") || "EMPTY";
}
