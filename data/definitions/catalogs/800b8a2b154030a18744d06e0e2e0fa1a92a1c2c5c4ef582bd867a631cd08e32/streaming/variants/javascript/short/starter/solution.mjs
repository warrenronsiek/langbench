export function solve(v102) {
    const v0 = v102.split(/\s+/).map(Number);
    const v57 = v0[2];
    const v29 = [], v30 = [];
    for (let v84 = 0; v84 < v57; v84++) {
        const [v9, v32, v33] = v0.slice(3 + v84 * 3, 6 + v84 * 3);
        if (v9 === 0) {
            v29.push(v33);
        } else {
            let v34 = 0;
            for (const v61 of v29) v34 += v61;
            v30.push(String(v34));
        }
    }
    return v30.join(" ") || "EMPTY";
}
