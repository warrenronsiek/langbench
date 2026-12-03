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
pub fn solve(line: &str) -> String {
    let mut v33: Vec<String> = Vec::new();
    let v69: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v21: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v30: i64 = 0;
    let mut v31: i64 = 0;
    let mut v32: i64 = 0;
    let mut v37: i64 = 0;
    let mut v39: i64 = 0;
    let mut v40: i64 = 0;
    let mut v41: i64 = 0;
    let mut v42: i64 = 0;
    let mut v44: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v50: i64 = 0;
    let mut v52: i64 = 0;
    let mut v53: i64 = 0;
    let mut v54: i64 = 0;
    let mut v56: i64 = 0;
    let mut v59: i64 = 0;
    let mut v60: i64 = 0;
    let mut v61: i64 = 0;
    let mut v62: i64 = 0;
    let mut v63: i64 = 0;
    let mut v64: i64 = 0;
    let mut v65: i64 = 0;
    let mut v66: i64 = 0;
    let mut v68: i64 = 0;
    let mut v70: i64 = 0;
    let mut v71: i64 = 0;
    let mut v36: Vec<i64> = vec![0; 6];
    let mut v34: Vec<i64> = vec![0; 6];
    let mut v18: Vec<i64> = vec![0; 6];
    let mut v67: Vec<i64> = vec![0; 6];
    let mut v29: Vec<i64> = vec![0; 6];
    let mut v28: Vec<i64> = vec![0; 6];
    let mut v27: Vec<i64> = vec![0; 6];
    let mut v14: Vec<i64> = vec![0; 6];
    let mut v13: Vec<i64> = vec![0; 6];
    let mut v12: Vec<i64> = vec![0; 6];
    let mut v38: Vec<i64> = vec![0; 6];
    let mut v43: Vec<i64> = vec![0; 6];
    let mut v35: Vec<i64> = vec![0; 6];
    let mut v57: Vec<i64> = vec![0; 6];
    let mut v51: Vec<i64> = vec![0; 6];
    let mut v55: Vec<i64> = vec![0; 6];
    let mut v58: Vec<i64> = vec![0; 128];
    let mut v4: Vec<i64> = vec![0; 8192];
    let mut v45: Vec<i64> = vec![0; 64];
    v24 = v69[(0) as usize];
    v8 = v69[(1) as usize];
    v11 = v69[(2) as usize];
    v62 = v69[(3) as usize];
    v22 = v69[(4) as usize];
    v63 = v69[(5) as usize];
    v61 = v69[(6) as usize];
    v31 = v69[(7) as usize];
    v71 = v69[(8) as usize];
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
    for v23 in 0..v24 {
        v36[(v23) as usize] = v69[(v16) as usize];
        v34[(v23) as usize] = v69[((v16 + 1)) as usize];
        v18[(v23) as usize] = v69[((v16 + 2)) as usize];
        v67[(v23) as usize] = v69[((v16 + 3)) as usize];
        v16 += 4;
    }
    v33.push((v8).to_string());
    for v10 in 0..v8 {
        v25 = v69[(v16) as usize];
        v9 = v69[((v16 + 1)) as usize];
        v23 = v69[((v16 + 2)) as usize];
        v2 = v69[((v16 + 3)) as usize];
        v16 += 4;
        if (v58[(v9) as usize] != 0) {
            for v7 in 0..v46 {
                v33.push((v4[(((v9 * 64) + v7)) as usize]).to_string());
            }
            continue;
        }
        v58[(v9) as usize] = 1;
        v0 = 0;
        if (v64 == 0) {
            if ((v25 == 0) && (v2 <= 6)) {
                v36[(v23) as usize] = v2;
                v0 = 1;
            }
            else {
                if ((v25 == 1) && (v2 <= 20000)) {
                    v34[(v23) as usize] = v2;
                    v0 = 1;
                }
                else {
                    if ((v25 == 2) && (v2 <= 10000)) {
                        v18[(v23) as usize] = v2;
                        v0 = 1;
                    }
                    else {
                        if ((v25 == 3) && (v2 <= 2500)) {
                            v67[(v23) as usize] = v2;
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
        for v30 in 0..v24 {
            v29[(v30) as usize] = (v36[(v30) as usize] * v34[(v30) as usize]);
            v17 = (v29[(v30) as usize] * v18[(v30) as usize]);
            v28[(v30) as usize] = ((v17 + 5000) / 10000);
            v27[(v30) as usize] = (v29[(v30) as usize] - v28[(v30) as usize]);
            v70 += v27[(v30) as usize];
        }
        v15 = (v11).min(v70);
        v3 = 0;
        for v30 in 0..v24 {
            v14[(v30) as usize] = 0;
            v13[(v30) as usize] = 0;
            v12[(v30) as usize] = 0;
            if (v70 > 0) {
                v1 = (v15 * v27[(v30) as usize]);
                v14[(v30) as usize] = (v1 / v70);
                v13[(v30) as usize] = (v1 % v70);
                v3 += v14[(v30) as usize];
            }
        }
        v26 = (v15 - v3);
        for v21 in 0..v26 {
            v59 = (-1);
            for v30 in 0..v24 {
                if ((v12[(v30) as usize] == 0) && (v27[(v30) as usize] > 0)) {
                    if (v59 < 0) {
                        v59 = v30;
                    }
                    else {
                        if (v13[(v30) as usize] > v13[(v59) as usize]) {
                            v59 = v30;
                        }
                    }
                }
            }
            if (v59 >= 0) {
                v14[(v59) as usize] += 1;
                v12[(v59) as usize] = 1;
            }
        }
        v42 = 0;
        v44 = 0;
        for v30 in 0..v24 {
            v38[(v30) as usize] = (v27[(v30) as usize] - v14[(v30) as usize]);
            v66 = (v38[(v30) as usize] * v67[(v30) as usize]);
            v68 = (v66 / 10000);
            v65 = (v66 % 10000);
            v43[(v30) as usize] = v68;
            if (v65 > 5000) {
                v43[(v30) as usize] += 1;
            }
            else {
                if ((v65 == 5000) && ((v68 % 2) == 1)) {
                    v43[(v30) as usize] += 1;
                }
            }
            v42 += v38[(v30) as usize];
            v44 += v43[(v30) as usize];
        }
        v40 = 0;
        if ((v42 > 0) && (v42 < v22)) {
            v40 = v62;
        }
        v41 = (((v40 * v63) + 5000) / 10000);
        v60 = (((v42 + v44) + v40) + v41);
        v39 = 0;
        if (v42 > 0) {
            v39 = (v31).max((((v60 * v61) + 5000) / 10000));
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
                v6 = (v71).min(v32);
                v5 = (v32 - v6);
                v71 -= v6;
                v56 = v32;
                v53 = v40;
                v54 = v41;
                v52 = v39;
                for v30 in 0..v24 {
                    v35[(v30) as usize] = v36[(v30) as usize];
                    v57[(v30) as usize] = v36[(v30) as usize];
                    v51[(v30) as usize] = v38[(v30) as usize];
                    v55[(v30) as usize] = v43[(v30) as usize];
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
                        for v30 in 0..v24 {
                            v57[(v30) as usize] = 0;
                            v51[(v30) as usize] = 0;
                            v55[(v30) as usize] = 0;
                        }
                        v64 = 3;
                        v0 = 1;
                    }
                }
            }
        }
        v45[(0) as usize] = v0;
        v45[(1) as usize] = v64;
        v45[(2) as usize] = v37;
        v45[(3) as usize] = v71;
        v45[(4) as usize] = v6;
        v45[(5) as usize] = v5;
        v45[(6) as usize] = v50;
        v45[(7) as usize] = v49;
        v45[(8) as usize] = v56;
        v45[(9) as usize] = v32;
        for v30 in 0..v24 {
            v7 = (10 + (v30 * 7));
            v45[(v7) as usize] = v36[(v30) as usize];
            v45[((v7 + 1)) as usize] = v38[(v30) as usize];
            v45[((v7 + 2)) as usize] = v43[(v30) as usize];
            v45[((v7 + 3)) as usize] = v35[(v30) as usize];
            v45[((v7 + 4)) as usize] = v57[(v30) as usize];
            v45[((v7 + 5)) as usize] = v51[(v30) as usize];
            v45[((v7 + 6)) as usize] = v55[(v30) as usize];
        }
        for v7 in 0..v46 {
            v4[(((v9 * 64) + v7)) as usize] = v45[(v7) as usize];
            v33.push((v45[(v7) as usize]).to_string());
        }
    }
    v33.join(" ")
}
