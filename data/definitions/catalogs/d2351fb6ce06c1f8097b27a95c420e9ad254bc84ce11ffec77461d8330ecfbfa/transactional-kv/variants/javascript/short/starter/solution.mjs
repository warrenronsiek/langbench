export function solve(line) {
    const v11 = [];
    const v13 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v3 = 0;
    let v6 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v14 = 0;
    const v2 = Array(8).fill(0);
    const v12 = Array(8).fill(0);
    v7 = v13[0];
    v9 = v13[1];
    for (v6 = 0; v6 < v7; v6++) {
        v2[v6] = v13[(2 + v6)];
    }
    v0 = 0;
    v3 = (2 + v7);
    for (v10 = 0; v10 < v9; v10++) {
        v8 = v13[v3];
        v1 = v13[(v3 + 1)];
        v14 = v13[(v3 + 2)];
        v3 += 3;
        if (v8 == 0) {
            v11.push(String("G"));
            if (v0 == 1) {
                v11.push(String(v12[v1]));
            }
            else {
                v11.push(String(v2[v1]));
            }
        }
        else {
            if (v8 == 1) {
                if (v0 == 1) {
                    v12[v1] = v14;
                }
                else {
                    v2[v1] = v14;
                }
                v11.push(String("W"));
            }
            else {
                if (v8 == 2) {
                    if (v0 == 1) {
                        v11.push(String("BUSY"));
                    }
                    else {
                        for (v6 = 0; v6 < v7; v6++) {
                            v12[v6] = v2[v6];
                        }
                        v0 = 1;
                        v11.push(String("B"));
                    }
                }
                else {
                    if (v8 == 3) {
                        if (v0 == 0) {
                            v11.push(String("NONE"));
                        }
                        else {
                            for (v6 = 0; v6 < v7; v6++) {
                                v2[v6] = v12[v6];
                            }
                            v0 = 0;
                            v11.push(String("C"));
                        }
                    }
                    else {
                        if (v8 == 4) {
                            if (v0 == 0) {
                                v11.push(String("NONE"));
                            }
                            else {
                                v0 = 0;
                                v11.push(String("R"));
                            }
                        }
                        else {
                            if (v8 == 7) {
                                v2[v1] = v14;
                                v11.push(String("W"));
                            }
                            else {
                                v11.push(String("NONE"));
                            }
                        }
                    }
                }
            }
        }
    }
    v11.push(String("|"));
    for (v6 = 0; v6 < v7; v6++) {
        v11.push(String(v2[v6]));
    }
    return v11.join(" ");
}
