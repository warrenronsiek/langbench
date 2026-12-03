export function solve(v102) {
    const v0 = v102.split(/\s+/).map(Number);
    const [v76, v77] = v0;
    const v3 = Array(v76).fill("M");
    let v4 = 2;
    for (let v78 = 0; v78 < v77; v78++) {
        const v79 = v0[v4++];
        for (let v80 = 0; v80 < v79; v80++) {
            const [v8, v9, v10] = v0.slice(v4, v4 + 3);
            v4 += 3;
            if (v9 === 0) v3[v8] = String(v10);
            else if (v9 === 1) v3[v8] = "N";
            else if (v9 === 2) v3[v8] = "M";
        }
    }
    return v3.join(" ");
}
