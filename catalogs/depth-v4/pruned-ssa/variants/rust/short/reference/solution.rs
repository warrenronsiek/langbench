pub fn solve(line: &str) -> String {
    let mut v43: Vec<String> = Vec::new();
    let v62: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v7: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v18: i64 = 0;
    let mut v21: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v27: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v31: i64 = 0;
    let mut v36: i64 = 0;
    let mut v37: i64 = 0;
    let mut v38: i64 = 0;
    let mut v39: i64 = 0;
    let mut v40: i64 = 0;
    let mut v41: i64 = 0;
    let mut v42: i64 = 0;
    let mut v44: i64 = 0;
    let mut v46: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v51: i64 = 0;
    let mut v52: i64 = 0;
    let mut v54: i64 = 0;
    let mut v56: i64 = 0;
    let mut v57: i64 = 0;
    let mut v60: i64 = 0;
    let mut v61: i64 = 0;
    let mut v63: i64 = 0;
    let mut v64: i64 = 0;
    let mut v66: i64 = 0;
    let mut v67: i64 = 0;
    let mut v68: i64 = 0;
    let mut v69: i64 = 0;
    let mut v58: Vec<i64> = vec![0; 8];
    let mut v59: Vec<i64> = vec![0; 16];
    let mut v25: Vec<i64> = vec![0; 8];
    let mut v13: Vec<i64> = vec![0; 24];
    let mut v65: Vec<i64> = vec![0; 24];
    let mut v50: Vec<i64> = vec![0; 8];
    let mut v14: Vec<i64> = vec![0; 8];
    let mut v19: Vec<i64> = vec![0; 8];
    let mut v20: Vec<i64> = vec![0; 8];
    let mut v35: Vec<i64> = vec![0; 8];
    let mut v34: Vec<i64> = vec![0; 8];
    let mut v32: Vec<i64> = vec![0; 8];
    let mut v33: Vec<i64> = vec![0; 8];
    let mut v47: Vec<i64> = vec![0; 32];
    let mut v45: Vec<i64> = vec![0; 32];
    let mut v17: Vec<i64> = vec![0; 32];
    let mut v8: Vec<i64> = vec![0; 4];
    let mut v26: Vec<i64> = vec![0; 24];
    let mut v53: Vec<i64> = vec![0; 96];
    let mut v70: Vec<i64> = vec![0; 8];
    let mut v55: Vec<i64> = vec![0; 512];
    let mut v28: Vec<i64> = vec![0; 512];
    let mut v6: Vec<i64> = vec![0; 1024];
    v38 = v62[(0) as usize];
    v2 = v62[(1) as usize];
    v68 = v62[(2) as usize];
    v9 = 3;
    for v1 in 0..v2 {
        v58[(v1) as usize] = v62[(v9) as usize];
        v9 += 1;
        for v57 in 0..v58[(v1) as usize] {
            v59[(((v1 * 2) + v57)) as usize] = v62[(v9) as usize];
            v9 += 1;
        }
        v25[(v1) as usize] = v62[(v9) as usize];
        v9 += 1;
        for v22 in 0..v25[(v1) as usize] {
            v11 = v62[(v9) as usize];
            v64 = v62[((v9 + 1)) as usize];
            v9 += 2;
            v13[(((v1 * 3) + v22)) as usize] = v11;
            v65[(((v1 * 3) + v22)) as usize] = v64;
            v35[(v1) as usize] = (v35[(v1) as usize] | (v64 & (!v34[(v1) as usize])));
            if (v11 >= 0) {
                v34[(v1) as usize] = (v34[(v1) as usize] | (1 << v11));
            }
        }
    }
    v50[(0) as usize] = 1;
    for v29 in 0..v2 {
        for v1 in 0..v2 {
            if (v50[(v1) as usize] == 1) {
                for v57 in 0..v58[(v1) as usize] {
                    v50[(v59[(((v1 * 2) + v57)) as usize]) as usize] = 1;
                }
            }
        }
    }
    v51 = 0;
    for v1 in 0..v2 {
        if (v50[(v1) as usize] == 1) {
            v51 = (v51 | (1 << v1));
        }
    }
    for v1 in 0..v2 {
        v14[(v1) as usize] = v51;
        if (v50[(v1) as usize] == 0) {
            v14[(v1) as usize] = 0;
        }
    }
    v14[(0) as usize] = 1;
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for v1 in 1..v2 {
            if (v50[(v1) as usize] == 1) {
                v27 = v51;
                for v48 in 0..v2 {
                    if (v50[(v48) as usize] == 1) {
                        for v57 in 0..v58[(v48) as usize] {
                            if (v59[(((v48 * 2) + v57)) as usize] == v1) {
                                v27 = (v27 & v14[(v48) as usize]);
                            }
                        }
                    }
                }
                v63 = (v27 | (1 << v1));
                if (v63 != v14[(v1) as usize]) {
                    v14[(v1) as usize] = v63;
                    v4 = 1;
                }
            }
        }
    }
    for v1 in 0..v2 {
        v20[(v1) as usize] = (-2);
        if (v50[(v1) as usize] == 1) {
            v20[(v1) as usize] = (-1);
            for v3 in 0..v2 {
                if ((v3 != v1) && ((v14[(v1) as usize] & (1 << v3)) != 0)) {
                    v10 = 1;
                    for v40 in 0..v2 {
                        if ((v40 != v1) && (v40 != v3) && ((v14[(v1) as usize] & (1 << v40)) != 0) && ((v14[(v40) as usize] & (1 << v3)) != 0)) {
                            v10 = 0;
                        }
                    }
                    if (v10 == 1) {
                        v20[(v1) as usize] = v3;
                    }
                }
            }
            for v61 in 0..v2 {
                if ((v50[(v61) as usize] == 1) && ((v61 == v1) || ((v14[(v61) as usize] & (1 << v1)) == 0))) {
                    for v48 in 0..v2 {
                        if ((v50[(v48) as usize] == 1) && ((v14[(v48) as usize] & (1 << v1)) != 0)) {
                            for v57 in 0..v58[(v48) as usize] {
                                if (v59[(((v48 * 2) + v57)) as usize] == v61) {
                                    v19[(v1) as usize] = (v19[(v1) as usize] | (1 << v61));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for v1 in 0..v2 {
            if (v50[(v1) as usize] == 1) {
                v42 = 0;
                for v57 in 0..v58[(v1) as usize] {
                    v42 = (v42 | v32[(v59[(((v1 * 2) + v57)) as usize]) as usize]);
                }
                v21 = (v35[(v1) as usize] | (v42 & (!v34[(v1) as usize])));
                if ((v21 != v32[(v1) as usize]) || (v42 != v33[(v1) as usize])) {
                    v4 = 1;
                    v32[(v1) as usize] = v21;
                    v33[(v1) as usize] = v42;
                }
            }
        }
    }
    v43.push((v2).to_string());
    v43.push((v51).to_string());
    for v1 in 0..v2 {
        v43.push((v1).to_string());
        v43.push((v20[(v1) as usize]).to_string());
        v43.push((v14[(v1) as usize]).to_string());
        v43.push((v19[(v1) as usize]).to_string());
        v43.push((v32[(v1) as usize]).to_string());
        v43.push((v33[(v1) as usize]).to_string());
    }
    if (v38 == 0) {
        return v43.join(" ");
    }
    for v54 in 0..512 {
        v55[(v54) as usize] = v54;
    }
    for v67 in 0..v68 {
        v12 = 1;
        for v1 in 0..v2 {
            if ((v50[(v1) as usize] == 1) && ((v34[(v1) as usize] & (1 << v67)) != 0)) {
                v12 = (v12 | (1 << v1));
            }
        }
        v4 = 1;
        while (v4 == 1) {
            v4 = 0;
            for v1 in 0..v2 {
                if ((v12 & (1 << v1)) != 0) {
                    for v61 in 0..v2 {
                        v0 = ((v61 * 4) + v67);
                        if (((v19[(v1) as usize] & (1 << v61)) != 0) && ((v32[(v61) as usize] & (1 << v67)) != 0) && (v47[(v0) as usize] == 0)) {
                            v47[(v0) as usize] = 1;
                            v12 = (v12 | (1 << v61));
                            v4 = 1;
                        }
                    }
                }
            }
        }
    }
    v1 = 0;
    while (v1 >= 0) {
        if (v70[(v1) as usize] == 0) {
            v70[(v1) as usize] = 1;
            for v67 in 0..v68 {
                v0 = ((v1 * 4) + v67);
                v66 = (v67 * 128);
                if (v20[(v1) as usize] >= 0) {
                    v66 = v17[(((v20[(v1) as usize] * 4) + v67)) as usize];
                }
                if (v47[(v0) as usize] == 1) {
                    v8[(v67) as usize] += 1;
                    v66 = ((v67 * 128) + v8[(v67) as usize]);
                    v45[(v0) as usize] = v66;
                    v28[(v66) as usize] = 1;
                }
                v17[(v0) as usize] = v66;
            }
            for v22 in 0..v25[(v1) as usize] {
                v24 = ((v1 * 3) + v22);
                for v67 in 0..v68 {
                    v53[(((v24 * 4) + v67)) as usize] = v17[(((v1 * 4) + v67)) as usize];
                }
                v11 = v13[(v24) as usize];
                v26[(v24) as usize] = (-1);
                if (v11 >= 0) {
                    v8[(v11) as usize] += 1;
                    v66 = ((v11 * 128) + v8[(v11) as usize]);
                    v26[(v24) as usize] = v66;
                    v17[(((v1 * 4) + v11)) as usize] = v66;
                }
            }
        }
        v5 = (-1);
        for v3 in 0..v2 {
            if ((v20[(v3) as usize] == v1) && (v70[(v3) as usize] == 0) && (v5 == (-1))) {
                v5 = v3;
            }
        }
        if (v5 >= 0) {
            v1 = v5;
        }
        else {
            v1 = v20[(v1) as usize];
        }
    }
    v7 = 0;
    for v1 in 0..v2 {
        if (v50[(v1) as usize] == 1) {
            for v22 in 0..v25[(v1) as usize] {
                v24 = ((v1 * 3) + v22);
                v11 = v13[(v24) as usize];
                if (v11 >= 0) {
                    if (v65[(v24) as usize] == (1 << v11)) {
                        v7 += 1;
                        v55[(v26[(v24) as usize]) as usize] = v53[(((v24 * 4) + v11)) as usize];
                    }
                }
            }
        }
    }
    for v29 in 0..32 {
        for v54 in 0..512 {
            v55[(v54) as usize] = v55[(v55[(v54) as usize]) as usize];
        }
    }
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for v0 in 0..1024 {
            v6[(v0) as usize] = 0;
        }
        for v1 in 0..v2 {
            for v67 in 0..v68 {
                v0 = ((v1 * 4) + v67);
                v69 = v45[(v0) as usize];
                if ((v47[(v0) as usize] == 1) && (v55[(v69) as usize] == v69)) {
                    v6[(((v0 * 32) + v0)) as usize] = 1;
                    for v48 in 0..v2 {
                        if (v50[(v48) as usize] == 1) {
                            for v57 in 0..v58[(v48) as usize] {
                                if (v59[(((v48 * 2) + v57)) as usize] == v1) {
                                    v66 = v17[(((v48 * 4) + v67)) as usize];
                                    v66 = v55[(v66) as usize];
                                    for v40 in 0..v2 {
                                        v41 = ((v40 * 4) + v67);
                                        if ((v47[(v41) as usize] == 1) && (v45[(v41) as usize] == v66) && (v55[(v66) as usize] == v66)) {
                                            v6[(((v0 * 32) + v41)) as usize] = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        for v46 in 0..32 {
            for v31 in 0..32 {
                if (v6[(((v31 * 32) + v46)) as usize] == 1) {
                    for v56 in 0..32 {
                        if (v6[(((v46 * 32) + v56)) as usize] == 1) {
                            v6[(((v31 * 32) + v56)) as usize] = 1;
                        }
                    }
                }
            }
        }
        for v1 in 0..v2 {
            for v67 in 0..v68 {
                v0 = ((v1 * 4) + v67);
                v69 = v45[(v0) as usize];
                if ((v47[(v0) as usize] == 1) && (v55[(v69) as usize] == v69)) {
                    v18 = (-1);
                    v39 = 0;
                    for v36 in 0..v2 {
                        v37 = ((v36 * 4) + v67);
                        if ((v6[(((v0 * 32) + v37)) as usize] == 1) && (v6[(((v37 * 32) + v0)) as usize] == 1)) {
                            for v48 in 0..v2 {
                                if (v50[(v48) as usize] == 1) {
                                    for v57 in 0..v58[(v48) as usize] {
                                        if (v59[(((v48 * 2) + v57)) as usize] == v36) {
                                            v66 = v55[(v17[(((v48 * 4) + v67)) as usize]) as usize];
                                            v23 = 0;
                                            for v40 in 0..v2 {
                                                v41 = ((v40 * 4) + v67);
                                                if ((v47[(v41) as usize] == 1) && (v45[(v41) as usize] == v66) && (v6[(((v0 * 32) + v41)) as usize] == 1) && (v6[(((v41 * 32) + v0)) as usize] == 1)) {
                                                    v23 = 1;
                                                }
                                            }
                                            if (v23 == 0) {
                                                if (v18 == (-1)) {
                                                    v18 = v66;
                                                }
                                                else {
                                                    if (v18 != v66) {
                                                        v39 = 1;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((v18 >= 0) && (v39 == 0)) {
                        for v36 in 0..v2 {
                            v37 = ((v36 * 4) + v67);
                            if ((v6[(((v0 * 32) + v37)) as usize] == 1) && (v6[(((v37 * 32) + v0)) as usize] == 1)) {
                                v55[(v45[(v37) as usize]) as usize] = v18;
                            }
                        }
                        v4 = 1;
                    }
                }
            }
        }
        for v29 in 0..32 {
            for v54 in 0..512 {
                v55[(v54) as usize] = v55[(v55[(v54) as usize]) as usize];
            }
        }
    }
    v44 = 0;
    v60 = 0;
    for v0 in 0..32 {
        if (v47[(v0) as usize] == 1) {
            v44 += 1;
            if (v55[(v45[(v0) as usize]) as usize] == v45[(v0) as usize]) {
                v60 += 1;
            }
        }
    }
    v43.push((777).to_string());
    v43.push((v44).to_string());
    for v1 in 0..v2 {
        for v67 in 0..v68 {
            v0 = ((v1 * 4) + v67);
            if (v47[(v0) as usize] == 1) {
                v43.push((v1).to_string());
                v43.push((v67).to_string());
                v43.push((v45[(v0) as usize]).to_string());
                v43.push((v55[(v45[(v0) as usize]) as usize]).to_string());
            }
        }
    }
    v43.push((v7).to_string());
    for v1 in 0..v2 {
        if (v50[(v1) as usize] == 1) {
            for v22 in 0..v25[(v1) as usize] {
                v24 = ((v1 * 3) + v22);
                v11 = v13[(v24) as usize];
                if (v11 >= 0) {
                    if (v65[(v24) as usize] == (1 << v11)) {
                        v43.push((v1).to_string());
                        v43.push((v22).to_string());
                        v43.push((v26[(v24) as usize]).to_string());
                        v43.push((v55[(v26[(v24) as usize]) as usize]).to_string());
                    }
                }
            }
        }
    }
    v43.push((v60).to_string());
    for v1 in 0..v2 {
        for v67 in 0..v68 {
            v0 = ((v1 * 4) + v67);
            v69 = v45[(v0) as usize];
            if ((v47[(v0) as usize] == 1) && (v55[(v69) as usize] == v69)) {
                v49 = 0;
                for v48 in 0..v2 {
                    if (v50[(v48) as usize] == 1) {
                        for v57 in 0..v58[(v48) as usize] {
                            if (v59[(((v48 * 2) + v57)) as usize] == v1) {
                                v49 += 1;
                            }
                        }
                    }
                }
                v43.push((v1).to_string());
                v43.push((v67).to_string());
                v43.push((v69).to_string());
                v43.push((v49).to_string());
                for v48 in 0..v2 {
                    if (v50[(v48) as usize] == 1) {
                        for v57 in 0..v58[(v48) as usize] {
                            if (v59[(((v48 * 2) + v57)) as usize] == v1) {
                                v43.push((v48).to_string());
                                v43.push((v57).to_string());
                                v43.push((v55[(v17[(((v48 * 4) + v67)) as usize]) as usize]).to_string());
                            }
                        }
                    }
                }
            }
        }
    }
    v30 = 0;
    for v1 in 0..v2 {
        if (v50[(v1) as usize] == 1) {
            v30 += v25[(v1) as usize];
        }
    }
    v43.push((v30).to_string());
    for v1 in 0..v2 {
        if (v50[(v1) as usize] == 1) {
            for v22 in 0..v25[(v1) as usize] {
                v24 = ((v1 * 3) + v22);
                v52 = 0;
                for v67 in 0..v68 {
                    if ((v65[(v24) as usize] & (1 << v67)) != 0) {
                        v52 += 1;
                    }
                }
                v43.push((v1).to_string());
                v43.push((v22).to_string());
                v43.push((v26[(v24) as usize]).to_string());
                v43.push((v52).to_string());
                for v67 in 0..v68 {
                    if ((v65[(v24) as usize] & (1 << v67)) != 0) {
                        v43.push((v67).to_string());
                        v43.push((v55[(v53[(((v24 * 4) + v67)) as usize]) as usize]).to_string());
                    }
                }
            }
        }
    }
    v43.push((888).to_string());
    for v67 in 0..v68 {
        v43.push((v8[(v67) as usize]).to_string());
    }
    v43.join(" ")
}
