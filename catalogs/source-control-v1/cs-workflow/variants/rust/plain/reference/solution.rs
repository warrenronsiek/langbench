pub fn solve(line: &str) -> String {
    let tokens: Vec<usize> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let job_count = tokens[0];
    let max_attempts = tokens[1];
    let event_count = tokens[2];
    let mut states = vec!["pending"; job_count];
    let mut attempts = vec![0; job_count];
    for event_index in 0..event_count {
        let kind = tokens[3 + event_index * 2];
        let job = tokens[4 + event_index * 2];
        if kind == 0 && states[job] == "pending" {
            states[job] = "running";
            attempts[job] += 1;
        } else if kind == 1 && states[job] == "running" { states[job] = "succeeded"; }
        else if kind == 2 && states[job] == "running" {
            states[job] = if attempts[job] < max_attempts { "pending" } else { "failed" };
        } else if kind == 3 && (states[job] == "pending" || states[job] == "running") {
            states[job] = "cancelled";
        }
    }
    (0..job_count).map(|job| format!("{}:{}", states[job], attempts[job])).collect::<Vec<_>>().join(" ")
}
