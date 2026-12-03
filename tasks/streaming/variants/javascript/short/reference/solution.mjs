export function solve(v102) {
    const v0 = v102.split(/\s+/).map(Number);
    const [v25, v26, v57] = v0;
    let v28 = -1;
    const v29 = [], v30 = [];
    for (let v84 = 0; v84 < v57; v84++) {
        const [v9, v32, v33] = v0.slice(3 + v84 * 3, 6 + v84 * 3);
        if (v9 === 0) {
            v28 = Math.max(v28, v32);
            if (v32 >= v28 - v26) v29.push([v32, v33]);
        } else {
            let v34 = 0;
            for (const [v60, v61] of v29) {
                if (v32 - v25 < v60 && v60 <= v32) v34 += v61;
            }
            v30.push(String(v34));
        }
    }
    return v30.join(" ") || "EMPTY";
}
