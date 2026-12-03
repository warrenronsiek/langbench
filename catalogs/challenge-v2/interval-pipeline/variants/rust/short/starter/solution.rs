pub fn solve(line: &str) -> String {
    let v67: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: Vec<i64> = Vec::new();
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v5: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v15: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v32: i64 = 0;
    let mut v55: i64 = 0;
    let mut v56: i64 = 0;
    let mut v61: i64 = 0;
    let mut v66: i64 = 0;
    let mut v60 = [0i64; 8];
    let mut v58 = [0i64; 8];
    let mut v47 = [0i64; 6];
    let mut v45 = [0i64; 6];
    let mut v48 = [0i64; 6];
    let mut v65 = [0i64; 5];
    let mut v63 = [0i64; 5];
    let mut v4 = [0i64; 14];
    let mut v39 = [0i64; 2048];
    let mut v37 = [0i64; 2048];
    let mut v36 = [0i64; 2];
    let mut v17 = [0i64; 1024];
    let mut v16 = [0i64; 1024];
    v11 = v67[(0) as usize];
    v61 = v67[(1) as usize];
    v32 = v67[(2) as usize];
    v8 = 3;
    v60.fill(0);
    v58.fill(0);
    v47.fill(0);
    v45.fill(0);
    v48.fill(0);
    v65.fill(0);
    v63.fill(0);
    v4.fill(0);
    v39.fill(0);
    v37.fill(0);
    v36.fill(0);
    v17.fill(0);
    v16.fill(0);
    for v59 in (0)..(v11) {
        v60[(v59) as usize] = v67[(v8) as usize];
        v58[(v59) as usize] = v67[((v8 + 1)) as usize];
        v8 += 2;
    }
    v9 = 0;
    for v62 in (0)..(v61) {
        v7 = v67[(v8) as usize];
        v8 += 1;
        if (v62 == 0) {
            v9 = v7;
        }
        for v46 in (0)..(v7) {
            if (v62 == 0) {
                v47[(v46) as usize] = v67[(v8) as usize];
                v45[(v46) as usize] = v67[((v8 + 1)) as usize];
                v48[(v46) as usize] = v67[((v8 + 2)) as usize];
            }
            v8 += 3;
        }
    }
    for v64 in (0)..(v32) {
        v65[(v64) as usize] = v67[(v8) as usize];
        v63[(v64) as usize] = v67[((v8 + 1)) as usize];
        v8 += 2;
    }
    for v59 in (0)..(v11) {
        v13 = v60[(v59) as usize];
        v10 = v58[(v59) as usize];
        v5 = 2;
        v4[(0) as usize] = v13;
        v4[(1) as usize] = v10;
        for v46 in (0)..(v9) {
            if ((v13 < v47[(v46) as usize]) && (v47[(v46) as usize] < v10)) {
                v4[(v5) as usize] = v47[(v46) as usize];
                v5 += 1;
            }
            if ((v13 < v45[(v46) as usize]) && (v45[(v46) as usize] < v10)) {
                v4[(v5) as usize] = v45[(v46) as usize];
                v5 += 1;
            }
        }
        for v57 in (0)..(v5) {
            for v6 in (0)..((v5 - 1)) {
                if (v4[(v6) as usize] > v4[((v6 + 1)) as usize]) {
                    v66 = v4[(v6) as usize];
                    v4[(v6) as usize] = v4[((v6 + 1)) as usize];
                    v4[((v6 + 1)) as usize] = v66;
                }
            }
        }
        for v6 in (0)..((v5 - 1)) {
            v2 = v4[(v6) as usize];
            v1 = v4[((v6 + 1)) as usize];
            if (v2 < v1) {
                v55 = 0;
                v14 = 0;
                for v46 in (0)..(v9) {
                    if (!(v14 != 0) && (v47[(v46) as usize] <= v2) && (v2 < v45[(v46) as usize])) {
                        v55 = v48[(v46) as usize];
                        v14 = 1;
                    }
                }
                v56 = v36[(0) as usize];
                v39[(v56) as usize] = (v2 + v55);
                v37[(v56) as usize] = (v1 + v55);
                v36[(0) as usize] += 1;
                for v64 in (0)..(v32) {
                    v24 = (v2).max((v65[(v64) as usize] - v55));
                    v23 = (v1).min((v63[(v64) as usize] - v55));
                    if (v24 < v23) {
                        v56 = (1024 + v36[(1) as usize]);
                        v39[(v56) as usize] = v24;
                        v37[(v56) as usize] = v23;
                        v36[(1) as usize] += 1;
                    }
                }
            }
        }
    }
    for v31 in (0)..(2) {
        v3 = (v31 * 1024);
        v7 = v36[(v31) as usize];
        for v57 in (0)..(v7) {
            for v38 in (0)..((v7 - 1)) {
                v56 = (v3 + v38);
                if ((v39[(v56) as usize] > v39[((v56 + 1)) as usize]) || ((v39[(v56) as usize] == v39[((v56 + 1)) as usize]) && (v37[(v56) as usize] > v37[((v56 + 1)) as usize]))) {
                    v66 = v39[(v56) as usize];
                    v39[(v56) as usize] = v39[((v56 + 1)) as usize];
                    v39[((v56 + 1)) as usize] = v66;
                    v66 = v37[(v56) as usize];
                    v37[(v56) as usize] = v37[((v56 + 1)) as usize];
                    v37[((v56 + 1)) as usize] = v66;
                }
            }
        }
        v15 = 0;
        if (v7 > 0) {
            v13 = v39[(v3) as usize];
            v10 = v37[(v3) as usize];
            for v38 in (1)..(v7) {
                v56 = (v3 + v38);
                if (v39[(v56) as usize] <= v10) {
                    v10 = (v10).max(v37[(v56) as usize]);
                }
                else {
                    v17[(v15) as usize] = v13;
                    v16[(v15) as usize] = v10;
                    v15 += 1;
                    v13 = v39[(v56) as usize];
                    v10 = v37[(v56) as usize];
                }
            }
            v17[(v15) as usize] = v13;
            v16[(v15) as usize] = v10;
            v15 += 1;
        }
        v0.push(v15);
        for v38 in (0)..(v15) {
            v0.push(v17[(v38) as usize]);
            v0.push(v16[(v38) as usize]);
        }
    }
    v0.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
