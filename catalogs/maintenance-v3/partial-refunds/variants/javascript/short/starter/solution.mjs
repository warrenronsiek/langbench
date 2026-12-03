// Legacy invoice service, amounts in integer cents. Input starts v24,
// v8, fixed_coupon, v62, v22,
// shipping_tax_basis_points, service_basis_points, v31, wallet_credit;
// then each v23's quantity, unit_price, discount_basis_points, tax_basis_points;
// then four-field commands v25, v9, v23, v2. Kind 0 quantity, 1 price,
// 2 discount, 3 tax, 4 fixed_coupon edit a draft; 5 quote, 6 commit, 7 void draft,
// 8 full refund of a committed order, 9 inspect. Unsupported kinds are ignored.
// All command IDs are consumed, even ignored commands; a duplicate returns its
// first complete cached v45, without mutation. Commit freezes original v34
// and tenders. Tax rounds half-even; line v18 and shipping tax round half-up.
// Coupon Hamilton allocation breaks remainder ties by lower v23 index. Shipping
// is waived at the subtotal threshold; empty/zero-net orders incur no service fee.
// Output is v8 followed by fixed receipts: v0,v64,v37,
// v71,v6,v5,v50,v49,v56,
// v32, then quantity,v38,v43,v35,v57,
// v51,v55 for each v23. States 0 draft, 1 committed, 2 void, 3 fully
// refunded. Existing runner and v45 format are fixed caller interfaces.
export function solve(line) {
    const v33 = [];
    const v69 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v2 = 0;
    let v3 = 0;
    let v5 = 0;
    let v6 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v15 = 0;
    let v16 = 0;
    let v17 = 0;
    let v21 = 0;
    let v22 = 0;
    let v23 = 0;
    let v24 = 0;
    let v25 = 0;
    let v26 = 0;
    let v30 = 0;
    let v31 = 0;
    let v32 = 0;
    let v37 = 0;
    let v39 = 0;
    let v40 = 0;
    let v41 = 0;
    let v42 = 0;
    let v44 = 0;
    let v46 = 0;
    let v47 = 0;
    let v48 = 0;
    let v49 = 0;
    let v50 = 0;
    let v52 = 0;
    let v53 = 0;
    let v54 = 0;
    let v56 = 0;
    let v59 = 0;
    let v60 = 0;
    let v61 = 0;
    let v62 = 0;
    let v63 = 0;
    let v64 = 0;
    let v65 = 0;
    let v66 = 0;
    let v68 = 0;
    let v70 = 0;
    let v71 = 0;
    const v36 = Array(6).fill(0);
    const v34 = Array(6).fill(0);
    const v18 = Array(6).fill(0);
    const v67 = Array(6).fill(0);
    const v29 = Array(6).fill(0);
    const v28 = Array(6).fill(0);
    const v27 = Array(6).fill(0);
    const v14 = Array(6).fill(0);
    const v13 = Array(6).fill(0);
    const v12 = Array(6).fill(0);
    const v38 = Array(6).fill(0);
    const v43 = Array(6).fill(0);
    const v35 = Array(6).fill(0);
    const v57 = Array(6).fill(0);
    const v51 = Array(6).fill(0);
    const v55 = Array(6).fill(0);
    const v58 = Array(128).fill(0);
    const v4 = Array(8192).fill(0);
    const v45 = Array(64).fill(0);
    v24 = v69[0];
    v8 = v69[1];
    v11 = v69[2];
    v62 = v69[3];
    v22 = v69[4];
    v63 = v69[5];
    v61 = v69[6];
    v31 = v69[7];
    v71 = v69[8];
    v64 = 0;
    v6 = 0;
    v5 = 0;
    v50 = 0;
    v49 = 0;
    v32 = 0;
    v53 = 0;
    v54 = 0;
    v52 = 0;
    v56 = 0;
    v46 = (10 + (v24 * 7));
    v16 = 9;
    for (v23 = 0; v23 < v24; v23++) {
        v36[v23] = v69[v16];
        v34[v23] = v69[(v16 + 1)];
        v18[v23] = v69[(v16 + 2)];
        v67[v23] = v69[(v16 + 3)];
        v16 += 4;
    }
    v33.push(String(v8));
    for (v10 = 0; v10 < v8; v10++) {
        v25 = v69[v16];
        v9 = v69[(v16 + 1)];
        v23 = v69[(v16 + 2)];
        v2 = v69[(v16 + 3)];
        v16 += 4;
        if (v58[v9] != 0) {
            for (v7 = 0; v7 < v46; v7++) {
                v33.push(String(v4[((v9 * 64) + v7)]));
            }
            continue;
        }
        v58[v9] = 1;
        v0 = 0;
        if (v64 == 0) {
            if ((v25 == 0) && (v2 <= 6)) {
                v36[v23] = v2;
                v0 = 1;
            }
            else {
                if ((v25 == 1) && (v2 <= 20000)) {
                    v34[v23] = v2;
                    v0 = 1;
                }
                else {
                    if ((v25 == 2) && (v2 <= 10000)) {
                        v18[v23] = v2;
                        v0 = 1;
                    }
                    else {
                        if ((v25 == 3) && (v2 <= 2500)) {
                            v67[v23] = v2;
                            v0 = 1;
                        }
                        else {
                            if ((v25 == 4) && (v2 <= 10000)) {
                                v11 = v2;
                                v0 = 1;
                            }
                        }
                    }
                }
            }
        }
        v70 = 0;
        for (v30 = 0; v30 < v24; v30++) {
            v29[v30] = (v36[v30] * v34[v30]);
            v17 = (v29[v30] * v18[v30]);
            v28[v30] = Math.trunc((v17 + 5000) / 10000);
            v27[v30] = (v29[v30] - v28[v30]);
            v70 += v27[v30];
        }
        v15 = Math.min(v11, v70);
        v3 = 0;
        for (v30 = 0; v30 < v24; v30++) {
            v14[v30] = 0;
            v13[v30] = 0;
            v12[v30] = 0;
            if (v70 > 0) {
                v1 = (v15 * v27[v30]);
                v14[v30] = Math.trunc(v1 / v70);
                v13[v30] = (v1 % v70);
                v3 += v14[v30];
            }
        }
        v26 = (v15 - v3);
        for (v21 = 0; v21 < v26; v21++) {
            v59 = (-1);
            for (v30 = 0; v30 < v24; v30++) {
                if ((v12[v30] == 0) && (v27[v30] > 0)) {
                    if (v59 < 0) {
                        v59 = v30;
                    }
                    else {
                        if (v13[v30] > v13[v59]) {
                            v59 = v30;
                        }
                    }
                }
            }
            if (v59 >= 0) {
                v14[v59] += 1;
                v12[v59] = 1;
            }
        }
        v42 = 0;
        v44 = 0;
        for (v30 = 0; v30 < v24; v30++) {
            v38[v30] = (v27[v30] - v14[v30]);
            v66 = (v38[v30] * v67[v30]);
            v68 = Math.trunc(v66 / 10000);
            v65 = (v66 % 10000);
            v43[v30] = v68;
            if (v65 > 5000) {
                v43[v30] += 1;
            }
            else {
                if ((v65 == 5000) && ((v68 % 2) == 1)) {
                    v43[v30] += 1;
                }
            }
            v42 += v38[v30];
            v44 += v43[v30];
        }
        v40 = 0;
        if ((v42 > 0) && (v42 < v22)) {
            v40 = v62;
        }
        v41 = Math.trunc(((v40 * v63) + 5000) / 10000);
        v60 = (((v42 + v44) + v40) + v41);
        v39 = 0;
        if (v42 > 0) {
            v39 = Math.max(v31, Math.trunc(((v60 * v61) + 5000) / 10000));
        }
        v37 = (v60 + v39);
        if ((v25 == 5) || (v25 == 9)) {
            v0 = 1;
        }
        else {
            if ((v25 == 6) && (v64 == 0)) {
                v64 = 1;
                v0 = 1;
                v32 = v37;
                v6 = Math.min(v71, v32);
                v5 = (v32 - v6);
                v71 -= v6;
                v56 = v32;
                v53 = v40;
                v54 = v41;
                v52 = v39;
                for (v30 = 0; v30 < v24; v30++) {
                    v35[v30] = v36[v30];
                    v57[v30] = v36[v30];
                    v51[v30] = v38[v30];
                    v55[v30] = v43[v30];
                }
            }
            else {
                if ((v25 == 7) && (v64 == 0)) {
                    v64 = 2;
                    v0 = 1;
                }
                else {
                    if ((v25 == 8) && (v64 == 1)) {
                        v48 = (v6 - v50);
                        v47 = (v5 - v49);
                        v71 += v48;
                        v50 += v48;
                        v49 += v47;
                        v56 = 0;
                        v53 = 0;
                        v54 = 0;
                        v52 = 0;
                        for (v30 = 0; v30 < v24; v30++) {
                            v57[v30] = 0;
                            v51[v30] = 0;
                            v55[v30] = 0;
                        }
                        v64 = 3;
                        v0 = 1;
                    }
                }
            }
        }
        v45[0] = v0;
        v45[1] = v64;
        v45[2] = v37;
        v45[3] = v71;
        v45[4] = v6;
        v45[5] = v5;
        v45[6] = v50;
        v45[7] = v49;
        v45[8] = v56;
        v45[9] = v32;
        for (v30 = 0; v30 < v24; v30++) {
            v7 = (10 + (v30 * 7));
            v45[v7] = v36[v30];
            v45[(v7 + 1)] = v38[v30];
            v45[(v7 + 2)] = v43[v30];
            v45[(v7 + 3)] = v35[v30];
            v45[(v7 + 4)] = v57[v30];
            v45[(v7 + 5)] = v51[v30];
            v45[(v7 + 6)] = v55[v30];
        }
        for (v7 = 0; v7 < v46; v7++) {
            v4[((v9 * 64) + v7)] = v45[v7];
            v33.push(String(v45[v7]));
        }
    }
    return v33.join(" ");
}
