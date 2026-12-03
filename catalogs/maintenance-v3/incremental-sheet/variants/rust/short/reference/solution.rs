pub fn solve(line: &str) -> String {
    let mut v32: Vec<String> = Vec::new();
    let v53: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v31: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v35: i64 = 0;
    let mut v36: i64 = 0;
    let mut v37: i64 = 0;
    let mut v38: i64 = 0;
    let mut v39: i64 = 0;
    let mut v40: i64 = 0;
    let mut v41: i64 = 0;
    let mut v42: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v51: i64 = 0;
    let mut v52: i64 = 0;
    let mut v54: i64 = 0;
    let mut v55: i64 = 0;
    let mut v56: i64 = 0;
    let mut v57: i64 = 0;
    let mut v58: i64 = 0;
    let mut v9: Vec<i64> = vec![0; 6];
    let mut v25: Vec<i64> = vec![0; 6];
    let mut v19: Vec<i64> = vec![0; 6];
    let mut v20: Vec<i64> = vec![0; 96];
    let mut v21: Vec<i64> = vec![0; 6];
    let mut v5: Vec<i64> = vec![0; 6];
    let mut v6: Vec<i64> = vec![0; 6];
    let mut v4: Vec<i64> = vec![0; 6];
    let mut v12: Vec<i64> = vec![0; 6];
    let mut v16: Vec<i64> = vec![0; 6];
    let mut v15: Vec<i64> = vec![0; 6];
    let mut v50: Vec<i64> = vec![0; 32];
    let mut v49: Vec<i64> = vec![0; 32];
    let mut v45: Vec<i64> = vec![0; 6];
    let mut v46: Vec<i64> = vec![0; 6];
    let mut v44: Vec<i64> = vec![0; 6];
    let mut v43: Vec<i64> = vec![0; 96];
    v8 = v53[(0) as usize];
    v30 = v53[(1) as usize];
    for v7 in 0..v8 {
        v25[(v7) as usize] = v53[((2 + v7)) as usize];
    }
    v11 = (2 + v8);
    for v31 in 0..v30 {
        v41 = v53[(v11) as usize];
        v36 = v53[((v11 + 1)) as usize];
        v37 = (v11 + 2);
        v11 = (v37 + v36);
        v10 = 0;
        if (v41 == 0) {
            v7 = v53[(v37) as usize];
            v9[(v7) as usize] = 0;
            v25[(v7) as usize] = v53[((v37 + 1)) as usize];
            v19[(v7) as usize] = 0;
            v21[(v7) as usize] += 1;
            v10 = (1 << v7);
            v32.push(("W").to_string());
            v32.push((v7).to_string());
            v32.push((v21[(v7) as usize]).to_string());
        }
        else {
            if (v41 == 1) {
                v7 = v53[(v37) as usize];
                v9[(v7) as usize] = 1;
                v19[(v7) as usize] = v53[((v37 + 1)) as usize];
                for v52 in 0..v19[(v7) as usize] {
                    v20[(((v7 * 16) + v52)) as usize] = v53[(((v37 + 2) + v52)) as usize];
                }
                v21[(v7) as usize] += 1;
                v10 = (1 << v7);
                v32.push(("W").to_string());
                v32.push((v7).to_string());
                v32.push((v21[(v7) as usize]).to_string());
            }
            else {
                if (v41 == 2) {
                    v39 = v53[(v37) as usize];
                }
                else {
                    if ((v41 == 3) || (v41 == 5)) {
                        v10 = 0;
                    }
                    else {
                        if (v41 == 4) {
                            v7 = v53[(v37) as usize];
                            v32.push(("C").to_string());
                            if (v21[(v7) as usize] == v53[((v37 + 1)) as usize]) {
                                v9[(v7) as usize] = 0;
                                v25[(v7) as usize] = v53[((v37 + 2)) as usize];
                                v19[(v7) as usize] = 0;
                                v21[(v7) as usize] += 1;
                                v10 = (1 << v7);
                                v32.push((1).to_string());
                            }
                            else {
                                v32.push((0).to_string());
                            }
                            v32.push((v21[(v7) as usize]).to_string());
                        }
                        else {
                            if (v41 == 8) {
                                v35 = 0;
                                v22 = (-1);
                                for v7 in 0..v8 {
                                    v45[(v7) as usize] = v9[(v7) as usize];
                                    v46[(v7) as usize] = v25[(v7) as usize];
                                    v44[(v7) as usize] = v19[(v7) as usize];
                                }
                                for v47 in 0..96 {
                                    v43[(v47) as usize] = v20[(v47) as usize];
                                }
                                v33 = v53[(v37) as usize];
                                v34 = (v37 + 1);
                                for v54 in 0..v33 {
                                    v55 = v53[(v34) as usize];
                                    v7 = v53[((v34 + 1)) as usize];
                                    v18 = v53[((v34 + 2)) as usize];
                                    v56 = v53[((v34 + 3)) as usize];
                                    if ((v18 != (-1)) && (v18 != v21[(v7) as usize])) {
                                        if (v22 == (-1)) {
                                            v22 = v54;
                                        }
                                    }
                                    v9[(v7) as usize] = v55;
                                    if (v55 == 0) {
                                        v25[(v7) as usize] = v53[((v34 + 4)) as usize];
                                        v19[(v7) as usize] = 0;
                                    }
                                    else {
                                        v19[(v7) as usize] = v56;
                                        for v52 in 0..v56 {
                                            v20[(((v7 * 16) + v52)) as usize] = v53[(((v34 + 4) + v52)) as usize];
                                        }
                                    }
                                    v10 |= (1 << v7);
                                    v34 += (4 + v56);
                                }
                            }
                            else {
                                v32.push(("U").to_string());
                                v32.push((v41).to_string());
                            }
                        }
                    }
                }
            }
        }
        for v7 in 0..v8 {
            v12[(v7) as usize] = (1 << v7);
            if (v9[(v7) as usize] == 1) {
                for v52 in 0..v19[(v7) as usize] {
                    v51 = v20[(((v7 * 16) + v52)) as usize];
                    if ((v51 >= 100) && (v51 < (100 + v8))) {
                        v12[(v7) as usize] |= (1 << (v51 - 100));
                    }
                }
            }
        }
        for v38 in 0..v8 {
            for v7 in 0..v8 {
                if ((v12[(v7) as usize] & (1 << v38)) != 0) {
                    v12[(v7) as usize] |= v12[(v38) as usize];
                }
            }
        }
        if ((v41 == 2) || (v41 == 8)) {
            for v7 in 0..v8 {
                v15[(v7) as usize] = 0;
                v16[(v7) as usize] = 0;
                if (v9[(v7) as usize] == 0) {
                    v15[(v7) as usize] = 1;
                    v16[(v7) as usize] = v25[(v7) as usize];
                }
            }
            for v17 in 0..v8 {
                for v7 in 0..v8 {
                    if (v15[(v7) as usize] != 0) {
                        continue;
                    }
                    v40 = 1;
                    for v52 in 0..v19[(v7) as usize] {
                        v51 = v20[(((v7 * 16) + v52)) as usize];
                        if ((v51 >= 100) && (v51 < (100 + v8))) {
                            if (v15[((v51 - 100)) as usize] == 0) {
                                v40 = 0;
                            }
                        }
                    }
                    if (v40 == 0) {
                        continue;
                    }
                    v48 = 0;
                    v27 = 0;
                    for v52 in 0..v19[(v7) as usize] {
                        v51 = v20[(((v7 * 16) + v52)) as usize];
                        if (v27 != 0) {
                            continue;
                        }
                        if (v51 < 100) {
                            v50[(v48) as usize] = v51;
                            v49[(v48) as usize] = 1;
                            v48 += 1;
                        }
                        else {
                            if (v51 < 200) {
                                v50[(v48) as usize] = v16[((v51 - 100)) as usize];
                                v49[(v48) as usize] = v15[((v51 - 100)) as usize];
                                v48 += 1;
                            }
                            else {
                                v2 = 2;
                                if ((v51 == 206) || (v51 == 210)) {
                                    v2 = 3;
                                }
                                if (v51 == 209) {
                                    v2 = 1;
                                }
                                if (v48 < v2) {
                                    v27 = 1;
                                    continue;
                                }
                                v24 = (v48 - v2);
                                v23 = v50[(v24) as usize];
                                v42 = v50[(((v24 + v2) - 1)) as usize];
                                v0 = 1;
                                for v29 in 0..v2 {
                                    if ((v0 == 1) && (v49[((v24 + v29)) as usize] != 1)) {
                                        v0 = v49[((v24 + v29)) as usize];
                                    }
                                }
                                v1 = 0;
                                if (v0 == 1) {
                                    if (v51 == 200) {
                                        v1 = (v23 + v42);
                                    }
                                    else {
                                        if (v51 == 201) {
                                            v1 = (v23 - v42);
                                        }
                                        else {
                                            if (v51 == 202) {
                                                v1 = (v23 * v42);
                                            }
                                            else {
                                                if (v51 == 203) {
                                                    if (v42 == 0) {
                                                        v0 = 2;
                                                    }
                                                    else {
                                                        v1 = (v23 / v42);
                                                    }
                                                }
                                                else {
                                                    if (v51 == 204) {
                                                        v1 = (v23).min(v42);
                                                    }
                                                    else {
                                                        if (v51 == 205) {
                                                            v1 = (v23).max(v42);
                                                        }
                                                        else {
                                                            if (v51 == 206) {
                                                                if (v23 != 0) {
                                                                    v1 = v50[((v24 + 1)) as usize];
                                                                }
                                                                else {
                                                                    v1 = v42;
                                                                }
                                                            }
                                                            else {
                                                                if (v51 == 207) {
                                                                    if (v23 == v42) {
                                                                        v1 = 1;
                                                                    }
                                                                }
                                                                else {
                                                                    if (v51 == 208) {
                                                                        if (v23 < v42) {
                                                                            v1 = 1;
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (v51 == 209) {
                                                                            v1 = v23;
                                                                            if (v23 < 0) {
                                                                                v1 = (-v23);
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (v51 == 210) {
                                                                                v26 = (v50[((v24 + 1)) as usize]).min(v42);
                                                                                v57 = (v50[((v24 + 1)) as usize]).max(v42);
                                                                                v1 = (v26).max((v57).min(v23));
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
                                    v1 = ((-1000)).max((1000).min(v1));
                                }
                                v48 = (v24 + 1);
                                v50[(v24) as usize] = v1;
                                v49[(v24) as usize] = v0;
                            }
                        }
                    }
                    if ((v27 != 0) || (v48 != 1)) {
                        v15[(v7) as usize] = 3;
                    }
                    else {
                        v15[(v7) as usize] = v49[(0) as usize];
                        v16[(v7) as usize] = v50[(0) as usize];
                    }
                }
            }
            for v7 in 0..v8 {
                if (v15[(v7) as usize] == 0) {
                    v15[(v7) as usize] = 4;
                }
            }
        }
        if (v41 == 8) {
            v3 = (-1);
            for v7 in 0..v8 {
                if (((v10 & (1 << v7)) != 0) && (v15[(v7) as usize] != 1)) {
                    if (v3 == (-1)) {
                        v3 = v7;
                    }
                }
            }
            v32.push(("P").to_string());
            if (v22 != (-1)) {
                v35 = 1;
                v32.push((0).to_string());
                v32.push((1).to_string());
                v32.push((v22).to_string());
                v32.push((0).to_string());
            }
            else {
                if (v3 != (-1)) {
                    v35 = 1;
                    v32.push((0).to_string());
                    v32.push((2).to_string());
                    v32.push((v3).to_string());
                    v32.push((v15[(v3) as usize]).to_string());
                }
                else {
                    v32.push((1).to_string());
                    v32.push((0).to_string());
                    v32.push((v10).to_string());
                    v32.push((0).to_string());
                    for v7 in 0..v8 {
                        if ((v10 & (1 << v7)) != 0) {
                            v21[(v7) as usize] += 1;
                        }
                    }
                }
            }
            if (v35 == 1) {
                for v7 in 0..v8 {
                    v9[(v7) as usize] = v45[(v7) as usize];
                    v25[(v7) as usize] = v46[(v7) as usize];
                    v19[(v7) as usize] = v44[(v7) as usize];
                }
                for v47 in 0..96 {
                    v20[(v47) as usize] = v43[(v47) as usize];
                }
                v10 = 0;
            }
        }
        for v7 in 0..v8 {
            v12[(v7) as usize] = (1 << v7);
            if (v9[(v7) as usize] == 1) {
                for v52 in 0..v19[(v7) as usize] {
                    v51 = v20[(((v7 * 16) + v52)) as usize];
                    if ((v51 >= 100) && (v51 < (100 + v8))) {
                        v12[(v7) as usize] |= (1 << (v51 - 100));
                    }
                }
            }
        }
        for v38 in 0..v8 {
            for v7 in 0..v8 {
                if ((v12[(v7) as usize] & (1 << v38)) != 0) {
                    v12[(v7) as usize] |= v12[(v38) as usize];
                }
            }
        }
        for v7 in 0..v8 {
            if ((v12[(v7) as usize] & v10) != 0) {
                v5[(v7) as usize] = 0;
            }
        }
        if (v41 == 2) {
            v58 = v5[(v39) as usize];
            v28 = 0;
            if (v58 == 0) {
                for v7 in 0..v8 {
                    if ((v12[(v39) as usize] & (1 << v7)) != 0) {
                        if (v5[(v7) as usize] == 0) {
                            v28 += 1;
                            v5[(v7) as usize] = 1;
                            v4[(v7) as usize] = v15[(v7) as usize];
                            v6[(v7) as usize] = v16[(v7) as usize];
                        }
                    }
                }
            }
            v32.push(("E").to_string());
            v32.push((v39).to_string());
            v32.push((v4[(v39) as usize]).to_string());
            v32.push((v6[(v39) as usize]).to_string());
            v32.push((v58).to_string());
            v32.push((v28).to_string());
        }
        else {
            if (v41 == 3) {
                v32.push(("S").to_string());
                v32.push((v8).to_string());
                for v7 in 0..v8 {
                    v32.push((v21[(v7) as usize]).to_string());
                    v32.push((v5[(v7) as usize]).to_string());
                    if (v5[(v7) as usize] != 0) {
                        v32.push((v4[(v7) as usize]).to_string());
                        v32.push((v6[(v7) as usize]).to_string());
                    }
                    else {
                        v32.push((0).to_string());
                        v32.push((0).to_string());
                    }
                }
            }
            else {
                if (v41 == 5) {
                    v32.push(("A").to_string());
                    v32.push((v8).to_string());
                    for v7 in 0..v8 {
                        v32.push((v12[(v7) as usize]).to_string());
                    }
                }
            }
        }
    }
    v32.push(("F").to_string());
    v32.push((v8).to_string());
    for v7 in 0..v8 {
        v32.push((v9[(v7) as usize]).to_string());
        v32.push((v19[(v7) as usize]).to_string());
        v32.push((v21[(v7) as usize]).to_string());
        v32.push((v5[(v7) as usize]).to_string());
        if (v5[(v7) as usize] != 0) {
            v32.push((v4[(v7) as usize]).to_string());
            v32.push((v6[(v7) as usize]).to_string());
        }
        else {
            v32.push((0).to_string());
            v32.push((0).to_string());
        }
        if (v9[(v7) as usize] == 0) {
            v32.push((v25[(v7) as usize]).to_string());
        }
        else {
            for v52 in 0..v19[(v7) as usize] {
                v32.push((v20[(((v7 * 16) + v52)) as usize]).to_string());
            }
        }
    }
    v32.join(" ")
}
