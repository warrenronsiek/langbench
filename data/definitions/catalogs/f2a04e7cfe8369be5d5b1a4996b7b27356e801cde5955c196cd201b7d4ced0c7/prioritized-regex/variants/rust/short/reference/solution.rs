// Public legacy regex engine. One input line encodes independent match input.
// Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
// BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
// bytecode and uses ordered backtracking. Search tries starts left to right;
// mode1 accepts only a full-string match. Existing match spans are observable.
// The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
// unknown operators fail. No external regular-expression package is used.
pub fn solve(line: &str) -> String {
    let mut v62: Vec<String> = Vec::new();
    let v80: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v35: i64 = 0;
    let mut v36: i64 = 0;
    let mut v38: i64 = 0;
    let mut v40: i64 = 0;
    let mut v41: i64 = 0;
    let mut v45: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v50: i64 = 0;
    let mut v51: i64 = 0;
    let mut v52: i64 = 0;
    let mut v53: i64 = 0;
    let mut v56: i64 = 0;
    let mut v60: i64 = 0;
    let mut v61: i64 = 0;
    let mut v63: i64 = 0;
    let mut v64: i64 = 0;
    let mut v65: i64 = 0;
    let mut v70: i64 = 0;
    let mut v71: i64 = 0;
    let mut v72: i64 = 0;
    let mut v73: i64 = 0;
    let mut v74: i64 = 0;
    let mut v75: i64 = 0;
    let mut v76: i64 = 0;
    let mut v77: i64 = 0;
    let mut v78: i64 = 0;
    let mut v81: i64 = 0;
    let mut v79: Vec<i64> = vec![0; 16];
    let mut v57: Vec<i64> = vec![0; 32];
    let mut v58: Vec<i64> = vec![0; 32];
    let mut v59: Vec<i64> = vec![0; 32];
    let mut v55: Vec<i64> = vec![0; 32];
    let mut v54: Vec<i64> = vec![0; 32];
    let mut v9: Vec<i64> = vec![0; 16416];
    let mut v11: Vec<i64> = vec![0; 16416];
    let mut v12: Vec<i64> = vec![0; 16416];
    let mut v10: Vec<i64> = vec![0; 32];
    let mut v31: Vec<i64> = vec![0; 3];
    let mut v28: Vec<i64> = vec![0; 3];
    let mut v68: Vec<i64> = vec![0; 768];
    let mut v42: Vec<i64> = vec![0; 140000];
    let mut v39: Vec<i64> = vec![0; 140000];
    let mut v44: Vec<i64> = vec![0; 140000];
    let mut v37: Vec<i64> = vec![0; 140000];
    let mut v43: Vec<i64> = vec![0; 8192];
    let mut v29: Vec<i64> = vec![0; 3];
    let mut v30: Vec<i64> = vec![0; 3];
    let mut v27: Vec<i64> = vec![0; 3];
    let mut v26: Vec<i64> = vec![0; 18];
    let mut v32: Vec<i64> = vec![0; 3];
    let mut v69: Vec<i64> = vec![0; 768];
    let mut v67: Vec<i64> = vec![0; 768];
    let mut v66: Vec<i64> = vec![0; 4608];
    let mut v1: Vec<i64> = vec![0; 6];
    v52 = v80[(0) as usize];
    v78 = v80[(1) as usize];
    for v77 in 0..v78 {
        v79[(v77) as usize] = v80[((2 + v77)) as usize];
    }
    v53 = v80[((2 + v78)) as usize];
    for v56 in 0..v53 {
        v45 = ((3 + v78) + (5 * v56));
        v57[(v56) as usize] = v80[(v45) as usize];
        v58[(v56) as usize] = v80[((v45 + 1)) as usize];
        v59[(v56) as usize] = v80[((v45 + 2)) as usize];
        v55[(v56) as usize] = v80[((v45 + 3)) as usize];
        v54[(v56) as usize] = v80[((v45 + 4)) as usize];
        v47 = v57[(v56) as usize];
        v48 = v58[(v56) as usize];
        v65 = v59[(v56) as usize];
        v34 = v55[(v56) as usize];
        v4 = (513 * v56);
        v81 = 0;
        v16 = (-1);
        v14 = 0;
        if (v47 == 3) {
            v14 = 2;
        }
        if (v47 == 4) {
            v9[(v4) as usize] = 3;
            v11[(v4) as usize] = 1;
            v12[(v4) as usize] = (v10[(v48) as usize] + 2);
            v81 = 1;
            v14 = 2;
        }
        if (v47 == 5) {
            v14 = v34;
        }
        if (v47 == 6) {
            v9[(v4) as usize] = 5;
            v11[(v4) as usize] = v65;
            v81 = 1;
            v14 = 1;
        }
        for v15 in 0..v14 {
            v16 = v48;
            if ((v47 == 3) || (v47 == 4)) {
                if (v15 == 1) {
                    v16 = v65;
                }
            }
            if (v47 == 5) {
                if (v15 >= v65) {
                    v9[((v4 + v81)) as usize] = 3;
                    v11[((v4 + v81)) as usize] = (v81 + 1);
                    v12[((v4 + v81)) as usize] = (((v10[(v48) as usize] * v34) + v34) - v65);
                    if (v54[(v56) as usize] == 0) {
                        v75 = v11[((v4 + v81)) as usize];
                        v11[((v4 + v81)) as usize] = v12[((v4 + v81)) as usize];
                        v12[((v4 + v81)) as usize] = v75;
                    }
                    v81 += 1;
                }
            }
            v73 = (513 * v16);
            v17 = v81;
            for v46 in 0..v10[(v16) as usize] {
                v72 = (v73 + v46);
                v19 = (v4 + v81);
                v9[(v19) as usize] = v9[(v72) as usize];
                v11[(v19) as usize] = v11[(v72) as usize];
                v12[(v19) as usize] = v12[(v72) as usize];
                if ((v9[(v72) as usize] == 3) || (v9[(v72) as usize] == 4)) {
                    v11[(v19) as usize] += v17;
                }
                if (v9[(v72) as usize] == 3) {
                    v12[(v19) as usize] += v17;
                }
                v81 += 1;
            }
            if (v47 == 4) {
                if (v15 == 0) {
                    v9[((v4 + v81)) as usize] = 4;
                    v11[((v4 + v81)) as usize] = ((v10[(v48) as usize] + v10[(v65) as usize]) + 2);
                    v81 += 1;
                }
            }
        }
        if ((v47 == 1) || (v47 == 2) || (v47 == 9) || (v47 == 10)) {
            v9[(v4) as usize] = v47;
            v11[(v4) as usize] = v48;
            v81 = 1;
        }
        if (v47 == 6) {
            v9[((v4 + v81)) as usize] = 6;
            v11[((v4 + v81)) as usize] = v65;
            v81 += 1;
        }
        if ((v47 == 7) || (v47 == 8)) {
            v9[(v4) as usize] = v47;
            v11[(v4) as usize] = v48;
            v12[(v4) as usize] = v65;
            v81 = 1;
        }
        v10[(v56) as usize] = v81;
        v9[((v4 + v81)) as usize] = 0;
    }
    v35 = 0;
    v2 = 0;
    v24 = 0;
    v51 = (-1);
    v50 = (-1);
    for v70 in 0..(v78 + 1) {
        if ((v52 == 1) && (v70 > 0)) {
            break;
        }
        v25 = 0;
        v29[(0) as usize] = (v53 - 1);
        v30[(0) as usize] = 0;
        v27[(0) as usize] = v70;
        v32[(0) as usize] = 0;
        v28[(0) as usize] = 0;
        for v7 in 0..6 {
            v26[(v7) as usize] = (-1);
        }
        v61 = 0;
        while (v61 == 0) {
            v0 = v29[(v25) as usize];
            v63 = v30[(v25) as usize];
            v18 = v27[(v25) as usize];
            v49 = ((513 * v0) + v63);
            v60 = v9[(v49) as usize];
            v3 = v11[(v49) as usize];
            v5 = v12[(v49) as usize];
            v23 = 0;
            v74 = 0;
            if (v60 == 0) {
                if ((v25 == 0) && (v52 == 1) && (v18 != v78)) {
                    v23 = 1;
                }
                else {
                    v74 = 1;
                }
            }
            else {
                if (v60 == 1) {
                    if (v18 >= v78) {
                        v23 = 1;
                    }
                    else {
                        if (v79[(v18) as usize] != v3) {
                            v23 = 1;
                        }
                        else {
                            v27[(v25) as usize] += 1;
                            v30[(v25) as usize] += 1;
                        }
                    }
                }
                else {
                    if (v60 == 2) {
                        if (v18 >= v78) {
                            v23 = 1;
                        }
                        else {
                            v27[(v25) as usize] += 1;
                            v30[(v25) as usize] += 1;
                        }
                    }
                    else {
                        if (v60 == 3) {
                            v71 = ((256 * v25) + v32[(v25) as usize]);
                            v68[(v71) as usize] = v28[(v25) as usize];
                            v69[(v71) as usize] = v5;
                            v67[(v71) as usize] = v18;
                            for v7 in 0..6 {
                                v66[(((v71 * 6) + v7)) as usize] = v26[(((v25 * 6) + v7)) as usize];
                            }
                            v32[(v25) as usize] += 1;
                            v30[(v25) as usize] = v3;
                        }
                        else {
                            if (v60 == 4) {
                                v30[(v25) as usize] = v3;
                            }
                            else {
                                if (v60 == 5) {
                                    v26[(((v25 * 6) + (2 * v3))) as usize] = v18;
                                    v26[((((v25 * 6) + (2 * v3)) + 1)) as usize] = (-1);
                                    v30[(v25) as usize] += 1;
                                }
                                else {
                                    if (v60 == 6) {
                                        v26[((((v25 * 6) + (2 * v3)) + 1)) as usize] = v18;
                                        v35 += 1;
                                        v42[(v35) as usize] = v28[(v25) as usize];
                                        v39[(v35) as usize] = v3;
                                        v44[(v35) as usize] = v26[(((v25 * 6) + (2 * v3))) as usize];
                                        v37[(v35) as usize] = v18;
                                        v28[(v25) as usize] = v35;
                                        v30[(v25) as usize] += 1;
                                    }
                                    else {
                                        if (v60 == 7) {
                                            v8 = v26[(((v25 * 6) + (2 * v3))) as usize];
                                            v6 = v26[((((v25 * 6) + (2 * v3)) + 1)) as usize];
                                            if ((v8 < 0) || (v6 < v8)) {
                                                v23 = 1;
                                            }
                                            else {
                                                if (((v18 + v6) - v8) > v78) {
                                                    v23 = 1;
                                                }
                                                else {
                                                    for v13 in 0..(v6 - v8) {
                                                        if (v79[((v18 + v13)) as usize] != v79[((v8 + v13)) as usize]) {
                                                            v23 = 1;
                                                        }
                                                    }
                                                    if (v23 == 0) {
                                                        v27[(v25) as usize] += (v6 - v8);
                                                        v30[(v25) as usize] += 1;
                                                    }
                                                }
                                            }
                                        }
                                        else {
                                            if (v60 == 8) {
                                                v30[(v25) as usize] += 1;
                                                v25 += 1;
                                                v29[(v25) as usize] = v3;
                                                v30[(v25) as usize] = 0;
                                                v27[(v25) as usize] = v18;
                                                v32[(v25) as usize] = 0;
                                                v31[(v25) as usize] = v5;
                                                v28[(v25) as usize] = v28[((v25 - 1)) as usize];
                                                for v7 in 0..6 {
                                                    v26[(((v25 * 6) + v7)) as usize] = v26[((((v25 - 1) * 6) + v7)) as usize];
                                                }
                                                continue;
                                            }
                                            else {
                                                if (v60 == 9) {
                                                    if (v18 == 0) {
                                                        v30[(v25) as usize] += 1;
                                                    }
                                                    else {
                                                        v23 = 1;
                                                    }
                                                }
                                                else {
                                                    if (v60 == 10) {
                                                        if (v18 == v78) {
                                                            v30[(v25) as usize] += 1;
                                                        }
                                                        else {
                                                            v23 = 1;
                                                        }
                                                    }
                                                    else {
                                                        v23 = 1;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            v76 = 0;
            if (v74 == 1) {
                v76 = 1;
            }
            if (v23 == 1) {
                v76 = 2;
            }
            while (v76 != 0) {
                if ((v76 == 2) && (v32[(v25) as usize] > 0)) {
                    v32[(v25) as usize] -= 1;
                    v71 = ((256 * v25) + v32[(v25) as usize]);
                    v30[(v25) as usize] = v69[(v71) as usize];
                    v27[(v25) as usize] = v67[(v71) as usize];
                    v28[(v25) as usize] = v68[(v71) as usize];
                    for v7 in 0..6 {
                        v26[(((v25 * 6) + v7)) as usize] = v66[(((v71 * 6) + v7)) as usize];
                    }
                    v76 = 0;
                }
                else {
                    if (v25 == 0) {
                        v61 = v76;
                        if (v76 == 1) {
                            v24 = 1;
                            v51 = v70;
                            v50 = v27[(0) as usize];
                            v2 = v28[(0) as usize];
                            for v7 in 0..6 {
                                v1[(v7) as usize] = v26[(v7) as usize];
                            }
                        }
                        v76 = 0;
                    }
                    else {
                        v64 = v31[(v25) as usize];
                        if ((v76 == 1) && (v64 == 1)) {
                            v28[((v25 - 1)) as usize] = v28[(v25) as usize];
                            for v7 in 0..6 {
                                v26[((((v25 - 1) * 6) + v7)) as usize] = v26[(((v25 * 6) + v7)) as usize];
                            }
                        }
                        v25 -= 1;
                        if ((v76 == 1) && (v64 == 1)) {
                            v76 = 0;
                        }
                        else {
                            if ((v76 == 2) && (v64 == 0)) {
                                v76 = 0;
                            }
                            else {
                                v76 = 2;
                            }
                        }
                    }
                }
            }
        }
        if (v24 == 1) {
            break;
        }
    }
    if (v24 == 0) {
        v62.push((0).to_string());
    }
    else {
        v62.push((1).to_string());
        v62.push((v51).to_string());
        v62.push((v50).to_string());
        for v7 in 0..6 {
            v62.push((v1[(v7) as usize]).to_string());
        }
        v41 = 0;
        v36 = v2;
        while (v36 != 0) {
            v43[(v41) as usize] = v36;
            v41 += 1;
            v36 = v42[(v36) as usize];
        }
        for v38 in 0..3 {
            v33 = 0;
            for v40 in 0..v41 {
                v22 = v43[(v40) as usize];
                if (v39[(v22) as usize] == v38) {
                    v33 += 1;
                }
            }
            v62.push((v33).to_string());
            for v40 in 0..v41 {
                v22 = v43[(((v41 - v40) - 1)) as usize];
                if (v39[(v22) as usize] == v38) {
                    v62.push((v44[(v22) as usize]).to_string());
                    v62.push((v37[(v22) as usize]).to_string());
                }
            }
        }
    }
    v62.join(" ")
}
