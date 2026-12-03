pub fn solve(line: &str) -> String {
    let tokens: Vec<usize> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let node_count = tokens[0];
    let edge_count = tokens[1];
    let mut edges = vec![vec![false; node_count]; node_count];
    for edge_index in 0..edge_count {
        let before = tokens[2 + edge_index * 2];
        let after = tokens[3 + edge_index * 2];
        edges[before][after] = true;
    }
    let mut completed = vec![false; node_count];
    let mut ordering = Vec::new();
    for _step in 0..node_count {
        let mut selected = None;
        for candidate in 0..node_count {
            if completed[candidate] { continue; }
            let mut available = true;
            for predecessor in 0..node_count {
                if edges[predecessor][candidate] && !completed[predecessor] { available = false; }
            }
            if available { selected = Some(candidate); break; }
        }
        let selected = match selected { Some(node) => node, None => return "CYCLE".to_string() };
        completed[selected] = true;
        ordering.push(selected.to_string());
    }
    if ordering.is_empty() { "EMPTY".to_string() } else { ordering.join(" ") }
}
