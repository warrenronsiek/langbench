mod solution;
use std::io::{self, Read};

struct Reader { values: Vec<i32>, position: usize }
impl Reader {
    fn take(&mut self, low: i32, high: i32) -> Option<i32> {
        let value = *self.values.get(self.position)?;
        self.position += 1;
        if value < low || value > high { None } else { Some(value) }
    }
    fn literal(&mut self, n: i32) -> Option<i32> {
        let value = self.take(-n, n)?;
        if value == 0 { None } else { Some(value) }
    }
}

fn states(mask: u32, n: usize) -> Vec<i32> {
    (0..n).filter(|s| mask & (1 << s) != 0).map(|s| s as i32).collect()
}

fn run(line: &[u8]) -> Option<String> {
    if line.len() > 16384 { return None; }
    let mut values = Vec::new();
    for token in line.split(|&b| b == b' ' || b == b'\t' || b == b'\r').filter(|t| !t.is_empty()) {
        if token.len() > 7 { return None; }
        let negative = token[0] == b'-';
        let digits = if negative { &token[1..] } else { token };
        if digits.is_empty() { return None; }
        let mut value = 0i32;
        for &digit in digits {
            if !digit.is_ascii_digit() { return None; }
            value = value * 10 + i32::from(digit - b'0');
        }
        if value > 65535 { return None; }
        values.push(if negative { -value } else { value });
    }
    let mut input = Reader { values, position: 0 };
    let mode = input.take(1, 8)?;
    let n = input.take(0, if mode == 4 { 20 } else { 16 })? as usize;
    let limit = (1i32 << n) - 1;
    let mut output = Vec::new();
    match mode {
        1 => {
            let initial = input.take(0, limit)? as u32;
            let mut rows = Vec::new();
            for _ in 0..n { rows.push(input.take(0, limit)? as u32); }
            let found = states(solution::reachable(&rows, initial), n);
            output.push(found.len() as i32);
            output.extend(found);
        }
        2 => {
            let mut rows = Vec::new();
            for _ in 0..n { rows.push(input.take(0, limit)? as u32); }
            let groups = solution::strong_components(&rows);
            output.push(groups.len() as i32);
            for group in groups {
                output.push(group.len() as i32);
                output.extend(group.into_iter().map(|s| s as i32));
            }
        }
        3 => {
            let initial = input.take(0, limit)? as u32;
            let unsafe_states = input.take(0, limit)? as u32;
            let mut actions = Vec::new();
            for _ in 0..n { actions.push([input.take(0, limit)? as u32, input.take(0, limit)? as u32]); }
            let mut policy = Vec::new();
            for _ in 0..n { policy.push(input.take(0, 1)? as usize); }
            let result = solution::check_policy(&actions, &policy, initial, unsafe_states);
            let found = states(result.reached, n);
            output.extend([i32::from(result.safe), found.len() as i32]);
            output.extend(found);
            output.push(result.path.len() as i32);
            output.extend(result.path.into_iter().map(|s| s as i32));
        }
        4 => {
            let count = input.take(0, 96)?;
            let assumption_count = input.take(0, 20)?;
            let mut assumptions = Vec::new();
            for _ in 0..assumption_count { assumptions.push(input.literal(n as i32)?); }
            let mut clauses = Vec::new();
            let mut total = 0;
            for _ in 0..count {
                let length = input.take(0, 20)?;
                total += length;
                if total > 256 { return None; }
                let mut clause = Vec::new();
                for _ in 0..length { clause.push(input.literal(n as i32)?); }
                clauses.push(clause);
            }
            match solution::solve_cnf(n, &clauses, &assumptions) {
                Some(assignment) => {
                    output.extend([1, n as i32]);
                    output.extend(assignment.into_iter().map(i32::from));
                }
                None => output.push(0),
            }
        }
        5 | 6 => {
            let o = input.take(1, 5)? as usize;
            let initial = input.take(0, limit)? as u32;
            let bound = if mode == 5 { input.take(1, 2)? as usize } else { 0 };
            let mut game = solution::Game { observation_count: o, observations: Vec::new(), priorities: Vec::new(), actions: Vec::new() };
            for _ in 0..n {
                game.observations.push(input.take(0, o as i32 - 1)? as usize);
                game.priorities.push(input.take(0, 5)? as u8);
                game.actions.push([input.take(0, limit)? as u32, input.take(0, limit)? as u32]);
            }
            if mode == 5 {
                if let Some(controller) = solution::synthesize(&game, initial, bound) {
                    output.extend([1, controller.memory_count as i32]);
                    output.extend(controller.action.into_iter().flatten().map(i32::from));
                    output.extend(controller.update.into_iter().flatten().map(|v| v as i32));
                } else { output.push(0); }
            } else {
                let k = input.take(1, 2)? as usize;
                let mut action = Vec::new();
                let mut update = Vec::new();
                for _ in 0..k {
                    let mut row = Vec::new();
                    for _ in 0..o { row.push(input.take(0, 1)? as u8); }
                    action.push(row);
                }
                for _ in 0..k {
                    let mut row = Vec::new();
                    for _ in 0..o { row.push(input.take(0, k as i32 - 1)? as usize); }
                    update.push(row);
                }
                let controller = solution::Controller { memory_count: k, action, update };
                match solution::check(&game, initial, &controller) {
                    solution::CheckResult::Winning => output.push(1),
                    solution::CheckResult::IllegalPath { path } => {
                        output.extend([0, path.len() as i32]);
                        for q in path { output.extend([q.state as i32, q.memory as i32]); }
                    }
                    solution::CheckResult::OddLasso { prefix, cycle } => {
                        output.extend([2, prefix.len() as i32]);
                        for q in prefix { output.extend([q.state as i32, q.memory as i32]); }
                        output.push(cycle.len() as i32);
                        for q in cycle { output.extend([q.state as i32, q.memory as i32]); }
                    }
                }
            }
        }
        7 | 8 => {
            let o = input.take(1, 4)? as usize;
            let initial = input.take(0, limit)? as u32;
            let bound = if mode == 7 { input.take(1, 2)? as usize } else { 0 };
            let f = input.take(0, 2)? as usize;
            let mut game = solution::Game { observation_count: o, observations: Vec::new(), priorities: Vec::new(), actions: Vec::new() };
            for _ in 0..n {
                game.observations.push(input.take(0, o as i32 - 1)? as usize);
                game.priorities.push(input.take(0, 5)? as u8);
                game.actions.push([input.take(0, limit)? as u32, input.take(0, limit)? as u32]);
            }
            let mut assumptions = Vec::new();
            for _ in 0..f {
                assumptions.push(solution::FairnessAssumption { request: input.take(0, limit)? as u32, grant: input.take(0, limit)? as u32 });
            }
            if mode == 7 {
                if let Some(controller) = solution::synthesize_fair(&game, initial, &assumptions, bound) {
                    output.extend([1, controller.memory_count as i32]);
                    output.extend(controller.action.into_iter().flatten().map(i32::from));
                    output.extend(controller.update.into_iter().flatten().map(|v| v as i32));
                } else { output.push(0); }
            } else {
                let k = input.take(1, 2)? as usize;
                let mut action = Vec::new();
                let mut update = Vec::new();
                for _ in 0..k {
                    let mut row = Vec::new();
                    for _ in 0..o { row.push(input.take(0, 1)? as u8); }
                    action.push(row);
                }
                for _ in 0..k {
                    let mut row = Vec::new();
                    for _ in 0..o { row.push(input.take(0, k as i32 - 1)? as usize); }
                    update.push(row);
                }
                let controller = solution::Controller { memory_count: k, action, update };
                match solution::check_fair(&game, initial, &assumptions, &controller) {
                    solution::FairCheck::Winning => output.push(1),
                    solution::FairCheck::IllegalPath { path } => {
                        output.extend([0, path.len() as i32]);
                        for q in path { output.extend([q.state as i32, q.memory as i32]); }
                    }
                    solution::FairCheck::FairOddLasso { prefix, walk } => {
                        output.extend([2, prefix.len() as i32]);
                        for q in prefix { output.extend([q.state as i32, q.memory as i32]); }
                        output.push(walk.len() as i32);
                        for q in walk { output.extend([q.state as i32, q.memory as i32]); }
                    }
                }
            }
        }
        _ => return None,
    }
    if input.position != input.values.len() { return None; }
    Some(output.iter().map(i32::to_string).collect::<Vec<_>>().join(" "))
}

fn main() {
    let mut bytes = Vec::new();
    io::stdin().read_to_end(&mut bytes).unwrap();
    let lines: Vec<&[u8]> = bytes.split(|&b| b == b'\n').collect();
    let count = lines.len() - usize::from(bytes.is_empty() || bytes.ends_with(b"\n"));
    for line in &lines[..count] {
        println!("{}", run(line).unwrap_or_else(|| "ERROR".to_owned()));
    }
}
