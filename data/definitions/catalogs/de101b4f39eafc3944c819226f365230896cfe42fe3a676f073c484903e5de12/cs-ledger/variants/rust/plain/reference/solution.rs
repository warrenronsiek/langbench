use std::collections::{HashMap, HashSet};
pub fn solve(line: &str) -> i64 {
    let tokens: Vec<&str> = line.split_whitespace().collect();
    let mut balance = 0;
    let mut seen = HashSet::new();
    let mut additions = HashMap::new();
    let mut reversed_ids = HashSet::new();
    let count: usize = tokens[0].parse().unwrap();
    for offset in (1..1 + count * 3).step_by(3) {
        let (kind, event_id, value) = (tokens[offset], tokens[offset + 1], tokens[offset + 2]);
        if !seen.insert(event_id) { continue; }
        if kind == "A" {
            let amount: i64 = value.parse().unwrap();
            additions.insert(event_id, amount);
            balance += amount;
        } else if let Some(amount) = additions.get(value) {
            if reversed_ids.insert(value) { balance -= amount; }
        }
    }
    balance
}
