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

fn product_state(q: usize, k: usize) -> ProductState {
    ProductState { state: q / k, memory: q % k }
}

fn product_prefix(parent: &[i32], mut q: usize, k: usize) -> Vec<ProductState> {
    let mut result = Vec::new();
    loop {
        result.push(product_state(q, k));
        if parent[q] < 0 { break; }
        q = parent[q] as usize;
    }
    result.reverse();
    result
}

pub fn check(game: &Game, initial: u32, controller: &Controller) -> CheckResult {
    let k = controller.memory_count;
    let n = game.actions.len();
    let count = n * k;
    let mut rows = vec![0u32; count];
    let mut disabled = vec![false; count];
    for q in 0..count {
        let (state, memory) = (q / k, q % k);
        let action = controller.action[memory][game.observations[state]] as usize;
        let successors = game.actions[state][action];
        disabled[q] = successors == 0;
        for target in 0..n {
            if successors & (1 << target) != 0 {
                let after = controller.update[memory][game.observations[target]];
                rows[q] |= 1u32 << (target * k + after);
            }
        }
    }
    let mut queue: Vec<usize> = (0..n).filter(|s| initial & (1 << s) != 0).map(|s| s * k).collect();
    let mut parent = vec![-2; count];
    for &q in &queue { parent[q] = -1; }
    let mut illegal = None;
    let mut at = 0;
    while at < queue.len() {
        let q = queue[at]; at += 1;
        if illegal.is_none() && disabled[q] { illegal = Some(q); }
        for target in 0..count {
            if rows[q] & (1u32 << target) != 0 && parent[target] == -2 {
                parent[target] = q as i32;
                queue.push(target);
            }
        }
    }
    if let Some(q) = illegal { return CheckResult::IllegalPath { path: product_prefix(&parent, q, k) }; }
    for priority in [1, 3, 5] {
        let eligible: Vec<bool> = (0..count).map(|q| parent[q] != -2 && game.priorities[q / k] <= priority).collect();
        for anchor in 0..count {
            if !eligible[anchor] || game.priorities[anchor / k] != priority { continue; }
            let mut distance = vec![-1; count];
            distance[anchor] = 0;
            let mut reverse_queue = vec![anchor];
            let mut at = 0;
            while at < reverse_queue.len() {
                let target = reverse_queue[at]; at += 1;
                for source in 0..count {
                    if eligible[source] && distance[source] < 0 && rows[source] & (1u32 << target) != 0 {
                        distance[source] = distance[target] + 1;
                        reverse_queue.push(source);
                    }
                }
            }
            let first = (0..count).filter(|&q| eligible[q] && rows[anchor] & (1u32 << q) != 0 && distance[q] >= 0).min_by_key(|&q| (distance[q], q));
            let Some(mut target) = first else { continue; };
            let mut cycle = vec![product_state(anchor, k)];
            while target != anchor {
                cycle.push(product_state(target, k));
                target = (0..count).find(|&q| eligible[q] && rows[target] & (1u32 << q) != 0 && distance[q] == distance[target] - 1).unwrap();
            }
            return CheckResult::OddLasso { prefix: product_prefix(&parent, anchor, k), cycle };
        }
    }
    CheckResult::Winning
}

fn controller_assignment(variables: usize, clauses: &[(u32, u32)]) -> Option<u32> {
    fn search(full: u32, clauses: &[(u32, u32)], mut assigned: u32, mut values: u32) -> Option<u32> {
        loop {
            let mut changed = false;
            for &(positive, negative) in clauses {
                if (positive & values) | (negative & assigned & !values) != 0 { continue; }
                let unresolved = (positive | negative) & !assigned;
                if unresolved == 0 { return None; }
                if unresolved & (unresolved - 1) == 0 {
                    assigned |= unresolved;
                    if positive & unresolved != 0 { values |= unresolved; } else { values &= !unresolved; }
                    changed = true;
                }
            }
            if !changed { break; }
        }
        let pending = full & !assigned;
        if pending == 0 { return Some(values); }
        let bit = pending & pending.wrapping_neg();
        search(full, clauses, assigned | bit, values & !bit)
            .or_else(|| search(full, clauses, assigned | bit, values | bit))
    }
    search((1u32 << variables) - 1, clauses, 0, 0)
}

fn use_action(game: &Game, q: &ProductState, used: &mut u32) {
    *used |= 1u32 << (q.memory * game.observation_count + game.observations[q.state]);
}

fn use_edge(game: &Game, k: usize, width: usize, source: &ProductState, target: &ProductState, used: &mut u32) {
    use_action(game, source, used);
    if k == 2 {
        *used |= 1u32 << (width + source.memory * game.observation_count + game.observations[target.state]);
    }
}

pub fn synthesize(game: &Game, initial: u32, memory_bound: usize) -> Option<Controller> {
    let o = game.observation_count;
    for k in 1..=memory_bound {
        let width = k * o;
        let variables = width * if k == 2 { 2 } else { 1 };
        let mut clauses = Vec::new();
        while let Some(values) = controller_assignment(variables, &clauses) {
            let controller = Controller { memory_count: k,
                action: (0..k).map(|m| (0..o).map(|b| ((values >> (m * o + b)) & 1) as u8).collect()).collect(),
                update: (0..k).map(|m| (0..o).map(|b| if k == 1 { 0 } else { ((values >> (width + m * o + b)) & 1) as usize }).collect()).collect() };
            let result = check(game, initial, &controller);
            let mut used = 0u32;
            match result {
                CheckResult::Winning => return Some(controller),
                CheckResult::IllegalPath { path } => {
                    for pair in path.windows(2) { use_edge(game, k, width, &pair[0], &pair[1], &mut used); }
                    use_action(game, path.last().unwrap(), &mut used);
                }
                CheckResult::OddLasso { prefix, cycle } => {
                    for pair in prefix.windows(2) { use_edge(game, k, width, &pair[0], &pair[1], &mut used); }
                    for i in 0..cycle.len() { use_edge(game, k, width, &cycle[i], &cycle[(i + 1) % cycle.len()], &mut used); }
                }
            }
            clauses.push((used & !values, used & values));
        }
    }
    None
}


#[derive(Clone, Debug, PartialEq, Eq)]
pub struct FairnessAssumption { pub request: u32, pub grant: u32 }

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum FairCheck {
    Winning,
    IllegalPath { path: Vec<ProductState> },
    FairOddLasso { prefix: Vec<ProductState>, walk: Vec<ProductState> },
}

pub fn check_fair(game: &Game, initial: u32, assumptions: &[FairnessAssumption], controller: &Controller) -> FairCheck {
    let (k, n, f) = (controller.memory_count, game.actions.len(), assumptions.len());
    let count = n * k;
    let mut adjacent = vec![Vec::new(); count];
    let mut events = vec![0usize; count];
    let mut disabled = vec![false; count];
    for q in 0..count {
        let (v, m) = (q / k, q % k);
        let successors = game.actions[v][controller.action[m][game.observations[v]] as usize];
        disabled[q] = successors == 0;
        for t in 0..n {
            if successors & (1 << t) != 0 {
                adjacent[q].push(t * k + controller.update[m][game.observations[t]]);
            }
        }
        for (i, pair) in assumptions.iter().enumerate() {
            if pair.request & (1 << v) != 0 { events[q] |= 1 << i; }
            if pair.grant & (1 << v) != 0 { events[q] |= 1 << (f + i); }
        }
    }
    let mut parent = vec![-2; count];
    let mut queue: Vec<usize> = (0..n).filter(|v| initial & (1 << v) != 0).map(|v| v * k).collect();
    for &q in &queue { parent[q] = -1; }
    let mut illegal = None;
    let mut at = 0;
    while at < queue.len() {
        let q = queue[at]; at += 1;
        if illegal.is_none() && disabled[q] { illegal = Some(q); }
        for &t in &adjacent[q] {
            if parent[t] == -2 { parent[t] = q as i32; queue.push(t); }
        }
    }
    if let Some(q) = illegal { return FairCheck::IllegalPath { path: product_prefix(&parent, q, k) }; }
    let masks = 1usize << (2 * f);
    let requests = (1usize << f) - 1;
    for p in [1u8, 3, 5] {
        let allowed: Vec<Vec<usize>> = adjacent.iter().map(|row| row.iter().copied().filter(|t| game.priorities[t / k] <= p).collect()).collect();
        for anchor in 0..count {
            if parent[anchor] == -2 || game.priorities[anchor / k] != p { continue; }
            let start = anchor * masks + events[anchor];
            let mut previous = vec![-2i32; count * masks];
            previous[start] = -1;
            let mut pending = vec![start];
            let mut at = 0;
            while at < pending.len() {
                let node = pending[at]; at += 1;
                let (q, seen) = (node / masks, node % masks);
                for &target in &allowed[q] {
                    let after = seen | events[target];
                    if target == anchor && (after & requests) & !(after >> f) == 0 {
                        let mut walk = vec![product_state(anchor, k)];
                        let mut code = node as i32;
                        while code >= 0 {
                            walk.push(product_state(code as usize / masks, k));
                            code = previous[code as usize];
                        }
                        walk.reverse();
                        return FairCheck::FairOddLasso { prefix: product_prefix(&parent, anchor, k), walk };
                    }
                    let next = target * masks + after;
                    if previous[next] == -2 { previous[next] = node as i32; pending.push(next); }
                }
            }
        }
    }
    FairCheck::Winning
}

pub fn synthesize_fair(game: &Game, initial: u32, assumptions: &[FairnessAssumption], memory_bound: usize) -> Option<Controller> {
    let o = game.observation_count;
    for k in 1..=memory_bound {
        let width = k * o;
        let variables = width * if k == 2 { 2 } else { 1 };
        let mut clauses = Vec::new();
        while let Some(values) = controller_assignment(variables, &clauses) {
            let controller = Controller { memory_count: k,
                action: (0..k).map(|m| (0..o).map(|b| ((values >> (m * o + b)) & 1) as u8).collect()).collect(),
                update: (0..k).map(|m| (0..o).map(|b| if k == 1 { 0 } else { ((values >> (width + m * o + b)) & 1) as usize }).collect()).collect() };
            let mut used = 0u32;
            match check_fair(game, initial, assumptions, &controller) {
                FairCheck::Winning => return Some(controller),
                FairCheck::IllegalPath { path } => {
                    for pair in path.windows(2) { use_edge(game, k, width, &pair[0], &pair[1], &mut used); }
                    use_action(game, path.last().unwrap(), &mut used);
                }
                FairCheck::FairOddLasso { prefix, walk } => {
                    for pair in prefix.windows(2) { use_edge(game, k, width, &pair[0], &pair[1], &mut used); }
                    for pair in walk.windows(2) { use_edge(game, k, width, &pair[0], &pair[1], &mut used); }
                }
            }
            clauses.push((used & !values, used & values));
        }
    }
    None
}
