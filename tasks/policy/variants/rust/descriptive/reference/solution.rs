pub fn solve(line: &str) -> i64 {
    let tokens: Vec<&str> = line.split_whitespace().collect();
    let (action, resource) = (tokens[0], tokens[1]);
    let mut allowed = false;
    let count: usize = tokens[2].parse().unwrap();
    for offset in (3..3 + count * 3).step_by(3) {
        let (effect, rule_action, scope) = (tokens[offset], tokens[offset + 1], tokens[offset + 2]);
        let mut scope_matches = scope == "*" || scope == resource;
        if scope.ends_with("/*") { scope_matches = resource.starts_with(&scope[..scope.len() - 1]); }
        if (rule_action == "*" || rule_action == action) && scope_matches {
            if effect == "deny" { return 0; }
            allowed = true;
        }
    }
    if allowed { 1 } else { 0 }
}
