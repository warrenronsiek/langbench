// Legacy invoice service, amounts in integer cents. Input starts v25,
// v9, fixed_coupon, v68, v23,
// shipping_tax_basis_points, service_basis_points, v32, wallet_credit;
// then each v24's quantity, unit_price, discount_basis_points, tax_basis_points;
// then four-field commands v26, v10, v24, v3. Kind 0 quantity, 1 price,
// 2 discount, 3 tax, 4 fixed_coupon edit a draft; 5 quote, 6 commit, 7 void draft,
// 8 full refund of a committed order, 9 inspect. Unsupported kinds are ignored.
// All command IDs are consumed, even ignored commands; a duplicate returns its
// first complete cached v47, without mutation. Commit freezes original v36
// and tenders. Tax rounds half-even; line v19 and shipping tax round half-up.
// Coupon Hamilton allocation breaks remainder ties by lower v24 index. Shipping
// is waived at the subtotal threshold; empty/zero-net orders incur no service fee.
// Output is v9 followed by fixed receipts: v0,v70,v39,
// v77,v7,v6,v56,v55,v62,
// v34, then quantity,v40,v45,v37,v63,
// v57,v61 for each v24. States 0 draft, 1 committed, 2 void, 3 fully
// refunded. Existing runner and v47 format are fixed caller interfaces.
pub fn solve(line: &str) -> String {
    let mut v35: Vec<String> = Vec::new();
    let v75: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v31: i64 = 0;
    let mut v32: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v39: i64 = 0;
    let mut v41: i64 = 0;
    let mut v42: i64 = 0;
    let mut v43: i64 = 0;
    let mut v44: i64 = 0;
    let mut v46: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v50: i64 = 0;
    let mut v51: i64 = 0;
    let mut v52: i64 = 0;
    let mut v53: i64 = 0;
    let mut v54: i64 = 0;
    let mut v55: i64 = 0;
    let mut v56: i64 = 0;
    let mut v58: i64 = 0;
    let mut v59: i64 = 0;
    let mut v60: i64 = 0;
    let mut v62: i64 = 0;
    let mut v65: i64 = 0;
    let mut v66: i64 = 0;
    let mut v67: i64 = 0;
    let mut v68: i64 = 0;
    let mut v69: i64 = 0;
    let mut v70: i64 = 0;
    let mut v71: i64 = 0;
    let mut v72: i64 = 0;
    let mut v74: i64 = 0;
    let mut v76: i64 = 0;
    let mut v77: i64 = 0;
    let mut v38: Vec<i64> = vec![0; 6];
    let mut v36: Vec<i64> = vec![0; 6];
    let mut v19: Vec<i64> = vec![0; 6];
    let mut v73: Vec<i64> = vec![0; 6];
    let mut v30: Vec<i64> = vec![0; 6];
    let mut v29: Vec<i64> = vec![0; 6];
    let mut v28: Vec<i64> = vec![0; 6];
    let mut v15: Vec<i64> = vec![0; 6];
    let mut v14: Vec<i64> = vec![0; 6];
    let mut v13: Vec<i64> = vec![0; 6];
    let mut v40: Vec<i64> = vec![0; 6];
    let mut v45: Vec<i64> = vec![0; 6];
    let mut v37: Vec<i64> = vec![0; 6];
    let mut v63: Vec<i64> = vec![0; 6];
    let mut v57: Vec<i64> = vec![0; 6];
    let mut v61: Vec<i64> = vec![0; 6];
    let mut v64: Vec<i64> = vec![0; 128];
    let mut v5: Vec<i64> = vec![0; 8192];
    let mut v47: Vec<i64> = vec![0; 64];
    v25 = v75[(0) as usize];
    v9 = v75[(1) as usize];
    v12 = v75[(2) as usize];
    v68 = v75[(3) as usize];
    v23 = v75[(4) as usize];
    v69 = v75[(5) as usize];
    v67 = v75[(6) as usize];
    v32 = v75[(7) as usize];
    v77 = v75[(8) as usize];
    v70 = 0;
    v7 = 0;
    v6 = 0;
    v56 = 0;
    v55 = 0;
    v34 = 0;
    v59 = 0;
    v60 = 0;
    v58 = 0;
    v62 = 0;
    v48 = (10 + (v25 * 7));
    v17 = 9;
    for v24 in 0..v25 {
        v38[(v24) as usize] = v75[(v17) as usize];
        v36[(v24) as usize] = v75[((v17 + 1)) as usize];
        v19[(v24) as usize] = v75[((v17 + 2)) as usize];
        v73[(v24) as usize] = v75[((v17 + 3)) as usize];
        v17 += 4;
    }
    v35.push((v9).to_string());
    for v11 in 0..v9 {
        v26 = v75[(v17) as usize];
        v10 = v75[((v17 + 1)) as usize];
        v24 = v75[((v17 + 2)) as usize];
        v3 = v75[((v17 + 3)) as usize];
        v17 += 4;
        if (v64[(v10) as usize] != 0) {
            for v8 in 0..v48 {
                v35.push((v5[(((v10 * 64) + v8)) as usize]).to_string());
            }
            continue;
        }
        v64[(v10) as usize] = 1;
        v0 = 0;
        if (v70 == 0) {
            if ((v26 == 0) && (v3 <= 6)) {
                v38[(v24) as usize] = v3;
                v0 = 1;
            }
            else {
                if ((v26 == 1) && (v3 <= 20000)) {
                    v36[(v24) as usize] = v3;
                    v0 = 1;
                }
                else {
                    if ((v26 == 2) && (v3 <= 10000)) {
                        v19[(v24) as usize] = v3;
                        v0 = 1;
                    }
                    else {
                        if ((v26 == 3) && (v3 <= 2500)) {
                            v73[(v24) as usize] = v3;
                            v0 = 1;
                        }
                        else {
                            if ((v26 == 4) && (v3 <= 10000)) {
                                v12 = v3;
                                v0 = 1;
                            }
                        }
                    }
                }
            }
        }
        v76 = 0;
        for v31 in 0..v25 {
            v30[(v31) as usize] = (v38[(v31) as usize] * v36[(v31) as usize]);
            v18 = (v30[(v31) as usize] * v19[(v31) as usize]);
            v29[(v31) as usize] = ((v18 + 5000) / 10000);
            v28[(v31) as usize] = (v30[(v31) as usize] - v29[(v31) as usize]);
            v76 += v28[(v31) as usize];
        }
        v16 = (v12).min(v76);
        v4 = 0;
        for v31 in 0..v25 {
            v15[(v31) as usize] = 0;
            v14[(v31) as usize] = 0;
            v13[(v31) as usize] = 0;
            if (v76 > 0) {
                v2 = (v16 * v28[(v31) as usize]);
                v15[(v31) as usize] = (v2 / v76);
                v14[(v31) as usize] = (v2 % v76);
                v4 += v15[(v31) as usize];
            }
        }
        v27 = (v16 - v4);
        for v22 in 0..v27 {
            v65 = (-1);
            for v31 in 0..v25 {
                if ((v13[(v31) as usize] == 0) && (v28[(v31) as usize] > 0)) {
                    if (v65 < 0) {
                        v65 = v31;
                    }
                    else {
                        if (v14[(v31) as usize] > v14[(v65) as usize]) {
                            v65 = v31;
                        }
                    }
                }
            }
            if (v65 >= 0) {
                v15[(v65) as usize] += 1;
                v13[(v65) as usize] = 1;
            }
        }
        v44 = 0;
        v46 = 0;
        for v31 in 0..v25 {
            v40[(v31) as usize] = (v28[(v31) as usize] - v15[(v31) as usize]);
            v72 = (v40[(v31) as usize] * v73[(v31) as usize]);
            v74 = (v72 / 10000);
            v71 = (v72 % 10000);
            v45[(v31) as usize] = v74;
            if (v71 > 5000) {
                v45[(v31) as usize] += 1;
            }
            else {
                if ((v71 == 5000) && ((v74 % 2) == 1)) {
                    v45[(v31) as usize] += 1;
                }
            }
            v44 += v40[(v31) as usize];
            v46 += v45[(v31) as usize];
        }
        v42 = 0;
        if ((v44 > 0) && (v44 < v23)) {
            v42 = v68;
        }
        v43 = (((v42 * v69) + 5000) / 10000);
        v66 = (((v44 + v46) + v42) + v43);
        v41 = 0;
        if (v44 > 0) {
            v41 = (v32).max((((v66 * v67) + 5000) / 10000));
        }
        v39 = (v66 + v41);
        if ((v26 == 5) || (v26 == 9)) {
            v0 = 1;
        }
        else {
            if ((v26 == 6) && (v70 == 0)) {
                v70 = 1;
                v0 = 1;
                v34 = v39;
                v7 = (v77).min(v34);
                v6 = (v34 - v7);
                v77 -= v7;
                v62 = v34;
                v59 = v42;
                v60 = v43;
                v58 = v41;
                for v31 in 0..v25 {
                    v37[(v31) as usize] = v38[(v31) as usize];
                    v63[(v31) as usize] = v38[(v31) as usize];
                    v57[(v31) as usize] = v40[(v31) as usize];
                    v61[(v31) as usize] = v45[(v31) as usize];
                }
            }
            else {
                if ((v26 == 7) && (v70 == 0)) {
                    v70 = 2;
                    v0 = 1;
                }
                else {
                    if ((v26 == 8) && (v70 == 1)) {
                        v51 = (v7 - v56);
                        v50 = (v6 - v55);
                        v77 += v51;
                        v56 += v51;
                        v55 += v50;
                        v62 = 0;
                        v59 = 0;
                        v60 = 0;
                        v58 = 0;
                        for v31 in 0..v25 {
                            v63[(v31) as usize] = 0;
                            v57[(v31) as usize] = 0;
                            v61[(v31) as usize] = 0;
                        }
                        v70 = 3;
                        v0 = 1;
                    }
                    else {
                        if ((v26 == 10) && (v70 == 1) && (v3 > 0) && (v3 <= v63[(v24) as usize])) {
                            v33 = v63[(v24) as usize];
                            v1 = 0;
                            for v31 in 0..v25 {
                                v1 += v63[(v31) as usize];
                            }
                            v52 = ((v57[(v24) as usize] * v3) / v33);
                            v54 = ((v61[(v24) as usize] * v3) / v33);
                            v53 = ((v58 * v3) / v1);
                            v63[(v24) as usize] -= v3;
                            v57[(v24) as usize] -= v52;
                            v61[(v24) as usize] -= v54;
                            v58 -= v53;
                            v49 = ((v52 + v54) + v53);
                            if (v1 == v3) {
                                v49 += (v59 + v60);
                                v59 = 0;
                                v60 = 0;
                                v70 = 3;
                            }
                            v51 = (v49).min((v7 - v56));
                            v50 = (v49 - v51);
                            v77 += v51;
                            v56 += v51;
                            v55 += v50;
                            v62 -= v49;
                            v0 = 1;
                        }
                    }
                }
            }
        }
        v47[(0) as usize] = v0;
        v47[(1) as usize] = v70;
        v47[(2) as usize] = v39;
        v47[(3) as usize] = v77;
        v47[(4) as usize] = v7;
        v47[(5) as usize] = v6;
        v47[(6) as usize] = v56;
        v47[(7) as usize] = v55;
        v47[(8) as usize] = v62;
        v47[(9) as usize] = v34;
        for v31 in 0..v25 {
            v8 = (10 + (v31 * 7));
            v47[(v8) as usize] = v38[(v31) as usize];
            v47[((v8 + 1)) as usize] = v40[(v31) as usize];
            v47[((v8 + 2)) as usize] = v45[(v31) as usize];
            v47[((v8 + 3)) as usize] = v37[(v31) as usize];
            v47[((v8 + 4)) as usize] = v63[(v31) as usize];
            v47[((v8 + 5)) as usize] = v57[(v31) as usize];
            v47[((v8 + 6)) as usize] = v61[(v31) as usize];
        }
        for v8 in 0..v48 {
            v5[(((v10 * 64) + v8)) as usize] = v47[(v8) as usize];
            v35.push((v47[(v8) as usize]).to_string());
        }
    }
    v35.join(" ")
}
