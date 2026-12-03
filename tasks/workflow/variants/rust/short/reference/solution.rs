pub fn solve(v102: &str) -> String {
    let v0: Vec<usize> = v102.split_whitespace().map(|v100| v100.parse().unwrap()).collect();
    let v62 = v0[0];
    let v63 = v0[1];
    let v64 = v0[2];
    let mut v65 = vec!["pending"; v62];
    let mut v66 = vec![0; v62];
    for v67 in 0..v64 {
        let v9 = v0[3 + v67 * 2];
        let v68 = v0[4 + v67 * 2];
        if v9 == 0 && v65[v68] == "pending" {
            v65[v68] = "running";
            v66[v68] += 1;
        } else if v9 == 1 && v65[v68] == "running" { v65[v68] = "succeeded"; }
        else if v9 == 2 && v65[v68] == "running" {
            v65[v68] = if v66[v68] < v63 { "pending" } else { "failed" };
        } else if v9 == 3 && (v65[v68] == "pending" || v65[v68] == "running") {
            v65[v68] = "cancelled";
        }
    }
    (0..v62).map(|v68| format!("{}:{}", v65[v68], v66[v68])).collect::<Vec<_>>().join(" ")
}
