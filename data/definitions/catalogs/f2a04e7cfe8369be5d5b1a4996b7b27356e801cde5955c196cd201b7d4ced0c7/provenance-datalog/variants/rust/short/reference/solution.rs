pub fn solve(line: &str) -> String {
    let mut v39: Vec<String> = Vec::new();
    let v68: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v14: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v19: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v31: i64 = 0;
    let mut v32: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v35: i64 = 0;
    let mut v36: i64 = 0;
    let mut v40: i64 = 0;
    let mut v41: i64 = 0;
    let mut v44: i64 = 0;
    let mut v45: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v50: i64 = 0;
    let mut v54: i64 = 0;
    let mut v56: i64 = 0;
    let mut v57: i64 = 0;
    let mut v58: i64 = 0;
    let mut v59: i64 = 0;
    let mut v60: i64 = 0;
    let mut v61: i64 = 0;
    let mut v62: i64 = 0;
    let mut v63: i64 = 0;
    let mut v64: i64 = 0;
    let mut v65: i64 = 0;
    let mut v67: i64 = 0;
    let mut v22: Vec<i64> = vec![0; 14];
    let mut v0: Vec<i64> = vec![0; 14];
    let mut v69: Vec<i64> = vec![0; 36];
    let mut v52: Vec<i64> = vec![0; 216];
    let mut v53: Vec<i64> = vec![0; 216];
    let mut v51: Vec<i64> = vec![0; 216];
    let mut v55: Vec<i64> = vec![0; 216];
    let mut v70: Vec<i64> = vec![0; 3];
    let mut v66: Vec<i64> = vec![0; 9];
    let mut v42: Vec<i64> = vec![0; 36];
    let mut v43: Vec<i64> = vec![0; 123552];
    let mut v13: Vec<i64> = vec![0; 3432];
    let mut v37: Vec<i64> = vec![0; 3432];
    let mut v38: Vec<i64> = vec![0; 16384];
    v14 = v68[(0) as usize];
    v41 = v68[(1) as usize];
    v62 = v68[(2) as usize];
    v50 = v68[(3) as usize];
    v8 = v68[(4) as usize];
    v2 = ((v41 * v14) * v14);
    v9 = 5;
    for v61 in 0..v62 {
        v40 = v68[(v9) as usize];
        v34 = v68[((v9 + 1)) as usize];
        v48 = v68[((v9 + 2)) as usize];
        v9 += 3;
        if (v40 >= 0) {
            v0[(v61) as usize] = 1;
            v22[(v61) as usize] = ((((v40 * v14) + v34) * v14) + v48);
        }
    }
    v28 = 0;
    for v49 in 0..v50 {
        v30 = v68[(v9) as usize];
        v29 = v68[((v9 + 1)) as usize];
        v31 = v68[((v9 + 2)) as usize];
        v4 = v68[((v9 + 3)) as usize];
        v9 += 4;
        for v54 in 0..(v4 * 3) {
            v66[(v54) as usize] = v68[((v9 + v54)) as usize];
        }
        v9 += (v4 * 3);
        for v26 in 0..v14 {
            v70[(0) as usize] = v26;
            for v60 in 0..v14 {
                v70[(1) as usize] = v60;
                for v67 in 0..v14 {
                    v70[(2) as usize] = v67;
                    v34 = v29;
                    v48 = v31;
                    if (v34 < 0) {
                        v34 = v70[(((-v34) - 1)) as usize];
                    }
                    if (v48 < 0) {
                        v48 = v70[(((-v48) - 1)) as usize];
                    }
                    v52[(v28) as usize] = ((((v30 * v14) + v34) * v14) + v48);
                    v53[(v28) as usize] = v4;
                    for v54 in 0..v4 {
                        v40 = v66[((v54 * 3)) as usize];
                        v34 = v66[(((v54 * 3) + 1)) as usize];
                        v48 = v66[(((v54 * 3) + 2)) as usize];
                        if (v34 < 0) {
                            v34 = v70[(((-v34) - 1)) as usize];
                        }
                        if (v48 < 0) {
                            v48 = v70[(((-v48) - 1)) as usize];
                        }
                        v3 = ((((v40 * v14) + v34) * v14) + v48);
                        if (v54 == 0) {
                            v51[(v28) as usize] = v3;
                        }
                        else {
                            v55[(v28) as usize] = v3;
                        }
                    }
                    v15 = 0;
                    for v16 in 0..v28 {
                        v19 = 1;
                        if (v52[(v16) as usize] != v52[(v28) as usize]) {
                            v19 = 0;
                        }
                        if (v53[(v16) as usize] != v53[(v28) as usize]) {
                            v19 = 0;
                        }
                        if ((v4 >= 1) && (v51[(v16) as usize] != v51[(v28) as usize])) {
                            v19 = 0;
                        }
                        if ((v4 == 2) && (v55[(v16) as usize] != v55[(v28) as usize])) {
                            v19 = 0;
                        }
                        if (v19 != 0) {
                            v15 = 1;
                        }
                    }
                    if (v15 == 0) {
                        v28 += 1;
                    }
                }
            }
        }
    }
    for v7 in 0..v8 {
        v33 = v68[(v9) as usize];
        v9 += 1;
        if (v33 == 0) {
            v61 = v68[(v9) as usize];
            v40 = v68[((v9 + 1)) as usize];
            v34 = v68[((v9 + 2)) as usize];
            v48 = v68[((v9 + 3)) as usize];
            v9 += 4;
            v0[(v61) as usize] = 1;
            v22[(v61) as usize] = ((((v40 * v14) + v34) * v14) + v48);
            v39.push(("W").to_string());
            v39.push((v61).to_string());
        }
        else {
            if (v33 == 1) {
                v61 = v68[(v9) as usize];
                v9 += 1;
                v0[(v61) as usize] = 0;
                v39.push(("D").to_string());
                v39.push((v61).to_string());
            }
            else {
                for v1 in 0..v2 {
                    v69[(v1) as usize] = 0;
                }
                for v61 in 0..v62 {
                    if (v0[(v61) as usize] != 0) {
                        v69[(v22[(v61) as usize]) as usize] = 1;
                    }
                }
                v6 = 1;
                while (v6 != 0) {
                    v6 = 0;
                    for v49 in 0..v28 {
                        v56 = 1;
                        if ((v53[(v49) as usize] >= 1) && (v69[(v51[(v49) as usize]) as usize] == 0)) {
                            v56 = 0;
                        }
                        if ((v53[(v49) as usize] == 2) && (v69[(v55[(v49) as usize]) as usize] == 0)) {
                            v56 = 0;
                        }
                        if ((v56 != 0) && (v69[(v52[(v49) as usize]) as usize] == 0)) {
                            v69[(v52[(v49) as usize]) as usize] = 1;
                            v6 = 1;
                        }
                    }
                }
                if (v33 == 3) {
                    v39.push(("S").to_string());
                    v45 = 0;
                    for v1 in 0..v2 {
                        v45 += v69[(v1) as usize];
                    }
                    v39.push((v45).to_string());
                    for v1 in 0..v2 {
                        if (v69[(v1) as usize] != 0) {
                            v39.push((v1).to_string());
                        }
                    }
                }
                else {
                    v40 = v68[(v9) as usize];
                    v34 = v68[((v9 + 1)) as usize];
                    v48 = v68[((v9 + 2)) as usize];
                    v9 += 3;
                    v44 = ((((v40 * v14) + v34) * v14) + v48);
                    if (v33 == 2) {
                        v39.push(("A").to_string());
                        v39.push((v69[(v44) as usize]).to_string());
                    }
                    else {
                        for v1 in 0..v2 {
                            v42[(v1) as usize] = 0;
                        }
                        for v61 in 0..v62 {
                            if (v0[(v61) as usize] != 0) {
                                v65 = v22[(v61) as usize];
                                v5 = (1 << v61);
                                v27 = 0;
                                for v20 in 0..v42[(v65) as usize] {
                                    v21 = v43[(((v65 * 3432) + v20)) as usize];
                                    if ((v21 & v5) == v21) {
                                        v27 = 1;
                                    }
                                }
                                if (v27 == 0) {
                                    v32 = 0;
                                    for v20 in 0..v42[(v65) as usize] {
                                        v21 = v43[(((v65 * 3432) + v20)) as usize];
                                        if ((v21 & v5) != v5) {
                                            v43[(((v65 * 3432) + v32)) as usize] = v21;
                                            v32 += 1;
                                        }
                                    }
                                    v43[(((v65 * 3432) + v32)) as usize] = v5;
                                    v42[(v65) as usize] = (v32 + 1);
                                    v6 = 1;
                                }
                            }
                        }
                        v6 = 1;
                        while (v6 != 0) {
                            v6 = 0;
                            for v49 in 0..v28 {
                                v65 = v52[(v49) as usize];
                                if (v53[(v49) as usize] == 0) {
                                    v5 = 0;
                                    v27 = 0;
                                    for v20 in 0..v42[(v65) as usize] {
                                        v21 = v43[(((v65 * 3432) + v20)) as usize];
                                        if ((v21 & v5) == v21) {
                                            v27 = 1;
                                        }
                                    }
                                    if (v27 == 0) {
                                        v32 = 0;
                                        for v20 in 0..v42[(v65) as usize] {
                                            v21 = v43[(((v65 * 3432) + v20)) as usize];
                                            if ((v21 & v5) != v5) {
                                                v43[(((v65 * 3432) + v32)) as usize] = v21;
                                                v32 += 1;
                                            }
                                        }
                                        v43[(((v65 * 3432) + v32)) as usize] = v5;
                                        v42[(v65) as usize] = (v32 + 1);
                                        v6 = 1;
                                    }
                                }
                                else {
                                    if (v53[(v49) as usize] == 1) {
                                        v23 = v51[(v49) as usize];
                                        v24 = v42[(v23) as usize];
                                        for v25 in 0..v24 {
                                            v5 = v43[(((v23 * 3432) + v25)) as usize];
                                            v27 = 0;
                                            for v20 in 0..v42[(v65) as usize] {
                                                v21 = v43[(((v65 * 3432) + v20)) as usize];
                                                if ((v21 & v5) == v21) {
                                                    v27 = 1;
                                                }
                                            }
                                            if (v27 == 0) {
                                                v32 = 0;
                                                for v20 in 0..v42[(v65) as usize] {
                                                    v21 = v43[(((v65 * 3432) + v20)) as usize];
                                                    if ((v21 & v5) != v5) {
                                                        v43[(((v65 * 3432) + v32)) as usize] = v21;
                                                        v32 += 1;
                                                    }
                                                }
                                                v43[(((v65 * 3432) + v32)) as usize] = v5;
                                                v42[(v65) as usize] = (v32 + 1);
                                                v6 = 1;
                                            }
                                        }
                                    }
                                    else {
                                        v23 = v51[(v49) as usize];
                                        v57 = v55[(v49) as usize];
                                        v24 = v42[(v23) as usize];
                                        v58 = v42[(v57) as usize];
                                        for v25 in 0..v24 {
                                            for v59 in 0..v58 {
                                                v5 = (v43[(((v23 * 3432) + v25)) as usize] | v43[(((v57 * 3432) + v59)) as usize]);
                                                v27 = 0;
                                                for v20 in 0..v42[(v65) as usize] {
                                                    v21 = v43[(((v65 * 3432) + v20)) as usize];
                                                    if ((v21 & v5) == v21) {
                                                        v27 = 1;
                                                    }
                                                }
                                                if (v27 == 0) {
                                                    v32 = 0;
                                                    for v20 in 0..v42[(v65) as usize] {
                                                        v21 = v43[(((v65 * 3432) + v20)) as usize];
                                                        if ((v21 & v5) != v5) {
                                                            v43[(((v65 * 3432) + v32)) as usize] = v21;
                                                            v32 += 1;
                                                        }
                                                    }
                                                    v43[(((v65 * 3432) + v32)) as usize] = v5;
                                                    v42[(v65) as usize] = (v32 + 1);
                                                    v6 = 1;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        if (v33 == 4) {
                            v46 = v42[(v44) as usize];
                            for v47 in 0..v46 {
                                v13[(v47) as usize] = v43[(((v44 * 3432) + v47)) as usize];
                            }
                            v39.push(("E").to_string());
                        }
                        else {
                            v10 = 1;
                            v13[(0) as usize] = 0;
                            for v63 in 0..v42[(v44) as usize] {
                                v64 = v43[(((v44 * 3432) + v63)) as usize];
                                v36 = 0;
                                for v11 in 0..v10 {
                                    v12 = v13[(v11) as usize];
                                    if ((v12 & v64) != 0) {
                                        v5 = v12;
                                        v27 = 0;
                                        for v20 in 0..v36 {
                                            v21 = v37[((0 + v20)) as usize];
                                            if ((v21 & v5) == v21) {
                                                v27 = 1;
                                            }
                                        }
                                        if (v27 == 0) {
                                            v32 = 0;
                                            for v20 in 0..v36 {
                                                v21 = v37[((0 + v20)) as usize];
                                                if ((v21 & v5) != v5) {
                                                    v37[((0 + v32)) as usize] = v21;
                                                    v32 += 1;
                                                }
                                            }
                                            v37[((0 + v32)) as usize] = v5;
                                            v36 = (v32 + 1);
                                        }
                                    }
                                    else {
                                        for v61 in 0..v62 {
                                            if ((v64 & (1 << v61)) != 0) {
                                                v5 = (v12 | (1 << v61));
                                                v27 = 0;
                                                for v20 in 0..v36 {
                                                    v21 = v37[((0 + v20)) as usize];
                                                    if ((v21 & v5) == v21) {
                                                        v27 = 1;
                                                    }
                                                }
                                                if (v27 == 0) {
                                                    v32 = 0;
                                                    for v20 in 0..v36 {
                                                        v21 = v37[((0 + v20)) as usize];
                                                        if ((v21 & v5) != v5) {
                                                            v37[((0 + v32)) as usize] = v21;
                                                            v32 += 1;
                                                        }
                                                    }
                                                    v37[((0 + v32)) as usize] = v5;
                                                    v36 = (v32 + 1);
                                                }
                                            }
                                        }
                                    }
                                }
                                v10 = v36;
                                for v11 in 0..v10 {
                                    v13[(v11) as usize] = v37[(v11) as usize];
                                }
                            }
                            v46 = v10;
                            v39.push(("B").to_string());
                        }
                        v39.push((v44).to_string());
                        v39.push((v46).to_string());
                        for v35 in 0..(1 << v62) {
                            v38[(v35) as usize] = 0;
                        }
                        for v47 in 0..v46 {
                            v38[(v13[(v47) as usize]) as usize] = 1;
                        }
                        for v35 in 0..(1 << v62) {
                            if (v38[(v35) as usize] != 0) {
                                v39.push((v35).to_string());
                            }
                        }
                    }
                }
            }
        }
    }
    for v1 in 0..v2 {
        v69[(v1) as usize] = 0;
    }
    for v61 in 0..v62 {
        if (v0[(v61) as usize] != 0) {
            v69[(v22[(v61) as usize]) as usize] = 1;
        }
    }
    v6 = 1;
    while (v6 != 0) {
        v6 = 0;
        for v49 in 0..v28 {
            v56 = 1;
            if ((v53[(v49) as usize] >= 1) && (v69[(v51[(v49) as usize]) as usize] == 0)) {
                v56 = 0;
            }
            if ((v53[(v49) as usize] == 2) && (v69[(v55[(v49) as usize]) as usize] == 0)) {
                v56 = 0;
            }
            if ((v56 != 0) && (v69[(v52[(v49) as usize]) as usize] == 0)) {
                v69[(v52[(v49) as usize]) as usize] = 1;
                v6 = 1;
            }
        }
    }
    v39.push(("F").to_string());
    v45 = 0;
    for v1 in 0..v2 {
        v45 += v69[(v1) as usize];
    }
    v39.push((v45).to_string());
    for v1 in 0..v2 {
        if (v69[(v1) as usize] != 0) {
            v39.push((v1).to_string());
        }
    }
    v39.join(" ")
}
