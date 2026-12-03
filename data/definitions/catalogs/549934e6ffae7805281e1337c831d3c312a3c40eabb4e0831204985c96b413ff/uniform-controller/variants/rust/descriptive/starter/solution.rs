//! Finite directed graphs, supplied-policy safety, and complete small CNF SAT.

pub fn reachable(rows: &[u32], initial: u32) -> u32 {
    let mut reached = initial;
    let mut pending = initial;
    while pending != 0 {
        let state = pending.trailing_zeros() as usize;
        pending &= pending - 1;
        let added = rows[state] & !reached;
        reached |= added;
        pending |= added;
    }
    reached
}

pub fn strong_components(rows: &[u32]) -> Vec<Vec<usize>> {
    struct Tarjan<'a> {
        rows: &'a [u32],
        index: Vec<Option<usize>>,
        low: Vec<usize>,
        stack: Vec<usize>,
        active: Vec<bool>,
        counter: usize,
        groups: Vec<Vec<usize>>,
    }
    impl Tarjan<'_> {
        fn visit(&mut self, state: usize) {
            self.index[state] = Some(self.counter);
            self.low[state] = self.counter;
            self.counter += 1;
            self.stack.push(state);
            self.active[state] = true;
            for target in 0..self.rows.len() {
                if self.rows[state] & (1 << target) == 0 { continue; }
                if self.index[target].is_none() {
                    self.visit(target);
                    self.low[state] = self.low[state].min(self.low[target]);
                } else if self.active[target] {
                    self.low[state] = self.low[state].min(self.index[target].unwrap());
                }
            }
            if self.low[state] == self.index[state].unwrap() {
                let mut group = Vec::new();
                loop {
                    let target = self.stack.pop().unwrap();
                    self.active[target] = false;
                    group.push(target);
                    if target == state { break; }
                }
                group.sort_unstable();
                self.groups.push(group);
            }
        }
    }
    let n = rows.len();
    let mut walk = Tarjan { rows, index: vec![None; n], low: vec![0; n],
        stack: Vec::new(), active: vec![false; n], counter: 0, groups: Vec::new() };
    for state in 0..n {
        if walk.index[state].is_none() { walk.visit(state); }
    }
    walk.groups.sort();
    walk.groups
}

#[derive(Debug, PartialEq, Eq)]
pub struct PolicyResult {
    pub safe: bool,
    pub reached: u32,
    pub path: Vec<usize>,
}

pub fn check_policy(actions: &[[u32; 2]], policy: &[usize], initial: u32, unsafe_states: u32) -> PolicyResult {
    let n = actions.len();
    let mut queue: Vec<usize> = (0..n).filter(|s| initial & (1 << s) != 0).collect();
    let mut parent = vec![None; n];
    let mut reached = initial;
    let mut failure = None;
    let mut at = 0;
    while at < queue.len() {
        let state = queue[at];
        at += 1;
        let successors = actions[state][policy[state]];
        if failure.is_none() && (unsafe_states & (1 << state) != 0 || successors == 0) {
            failure = Some(state);
        }
        for target in 0..n {
            let bit = 1 << target;
            if successors & bit != 0 && reached & bit == 0 {
                reached |= bit;
                parent[target] = Some(state);
                queue.push(target);
            }
        }
    }
    let mut path = Vec::new();
    while let Some(state) = failure {
        path.push(state);
        failure = parent[state];
    }
    path.reverse();
    PolicyResult { safe: path.is_empty(), reached, path }
}

pub fn solve_cnf(n: usize, clauses: &[Vec<i32>], assumptions: &[i32]) -> Option<Vec<u8>> {
    fn search(mut current: Vec<i8>, clauses: &[Vec<i32>]) -> Option<Vec<u8>> {
        let mut changed = true;
        while changed {
            changed = false;
            for clause in clauses {
                let mut unresolved = Vec::new();
                let mut satisfied = false;
                for &literal in clause {
                    let value = current[literal.unsigned_abs() as usize - 1];
                    if value == i8::from(literal > 0) { satisfied = true; break; }
                    if value < 0 && !unresolved.contains(&literal) { unresolved.push(literal); }
                }
                if satisfied { continue; }
                if unresolved.is_empty() { return None; }
                if unresolved.len() == 1 {
                    let literal = unresolved[0];
                    current[literal.unsigned_abs() as usize - 1] = i8::from(literal > 0);
                    changed = true;
                }
            }
        }
        let Some(variable) = current.iter().position(|&value| value < 0) else {
            return Some(current.into_iter().map(|value| value as u8).collect());
        };
        for value in [0, 1] {
            let mut branch = current.clone();
            branch[variable] = value;
            if let Some(answer) = search(branch, clauses) { return Some(answer); }
        }
        None
    }
    let mut values = vec![-1; n];
    for &literal in assumptions {
        let variable = literal.unsigned_abs() as usize - 1;
        let value = i8::from(literal > 0);
        if values[variable] >= 0 && values[variable] != value { return None; }
        values[variable] = value;
    }
    search(values, clauses)
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Game {
    pub observation_count: usize,
    pub observations: Vec<usize>,
    pub priorities: Vec<u8>,
    pub actions: Vec<[u32; 2]>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Controller {
    pub memory_count: usize,
    pub action: Vec<Vec<u8>>,
    pub update: Vec<Vec<usize>>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ProductState { pub state: usize, pub memory: usize }

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum CheckResult {
    Winning,
    IllegalPath { path: Vec<ProductState> },
    OddLasso { prefix: Vec<ProductState>, cycle: Vec<ProductState> },
}

pub fn synthesize(_game: &Game, _initial: u32, _memory_bound: usize) -> Option<Controller> {
    None // TODO: implement synthesis
}
pub fn check(_game: &Game, _initial: u32, _controller: &Controller) -> CheckResult {
    CheckResult::IllegalPath { path: Vec::new() } // TODO: implement checking
}
