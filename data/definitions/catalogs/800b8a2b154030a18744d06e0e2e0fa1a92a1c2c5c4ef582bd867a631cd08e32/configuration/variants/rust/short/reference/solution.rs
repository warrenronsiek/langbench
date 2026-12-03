pub fn solve(v102: &str) -> String {
    let v0: Vec<i64> = v102.split_whitespace().map(|v100| v100.parse().unwrap()).collect();
    let v1 = v0[0] as usize;
    let v2 = v0[1] as usize;
    let mut v3 = vec!["M".to_string(); v1];
    let mut v4 = 2;
    for v104 in 0..v2 {
        let v6 = v0[v4] as usize;
        v4 += 1;
        for v105 in 0..v6 {
            let v8 = v0[v4] as usize;
            let v9 = v0[v4 + 1];
            let v10 = v0[v4 + 2];
            v4 += 3;
            if v9 == 0 { v3[v8] = v10.to_string(); }
            else if v9 == 1 { v3[v8] = "N".to_string(); }
            else if v9 == 2 { v3[v8] = "M".to_string(); }
        }
    }
    v3.join(" ")
}
