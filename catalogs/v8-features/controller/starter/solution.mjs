/** Finite directed graphs, supplied-policy safety, and complete small CNF SAT. */
export function reachable(rows, initial) {
  let reached = initial, pending = initial;
  while (pending) {
    const bit = pending & -pending;
    pending ^= bit;
    const state = 31 - Math.clz32(bit);
    const added = rows[state] & ~reached;
    reached |= added;
    pending |= added;
  }
  return reached;
}

export function strongComponents(rows) {
  const n = rows.length, index = Array(n).fill(-1), low = Array(n).fill(0);
  const stack = [], active = Array(n).fill(false), groups = [];
  let counter = 0;
  function visit(state) {
    index[state] = low[state] = counter++;
    stack.push(state);
    active[state] = true;
    for (let target = 0; target < n; target++) {
      if (!(rows[state] & (1 << target))) continue;
      if (index[target] < 0) {
        visit(target);
        low[state] = Math.min(low[state], low[target]);
      } else if (active[target]) low[state] = Math.min(low[state], index[target]);
    }
    if (low[state] === index[state]) {
      const group = [];
      let target;
      do {
        target = stack.pop();
        active[target] = false;
        group.push(target);
      } while (target !== state);
      groups.push(group.sort((a, b) => a - b));
    }
  }
  for (let state = 0; state < n; state++) if (index[state] < 0) visit(state);
  groups.sort((a, b) => a[0] - b[0]);
  return groups;
}

export function checkPolicy(actions, policy, initial, unsafe) {
  const n = actions.length, queue = [], parent = Array(n).fill(-1);
  for (let state = 0; state < n; state++) if (initial & (1 << state)) queue.push(state);
  let reached = initial, failure = -1;
  for (let at = 0; at < queue.length; at++) {
    const state = queue[at], successors = actions[state][policy[state]];
    if (failure < 0 && ((unsafe & (1 << state)) || successors === 0)) failure = state;
    for (let target = 0; target < n; target++) {
      const bit = 1 << target;
      if ((successors & bit) && !(reached & bit)) {
        reached |= bit;
        parent[target] = state;
        queue.push(target);
      }
    }
  }
  const path = [];
  while (failure >= 0) {
    path.push(failure);
    failure = parent[failure];
  }
  path.reverse();
  return {safe: path.length === 0, reached, path};
}

export function solveCnf(n, clauses, assumptions) {
  const values = Array(n).fill(-1);
  for (const literal of assumptions) {
    const variable = Math.abs(literal) - 1, value = Number(literal > 0);
    if (values[variable] >= 0 && values[variable] !== value) return null;
    values[variable] = value;
  }
  function search(current) {
    let changed = true;
    while (changed) {
      changed = false;
      for (const clause of clauses) {
        const unresolved = new Set();
        let satisfied = false;
        for (const literal of clause) {
          const value = current[Math.abs(literal) - 1];
          if (value === Number(literal > 0)) { satisfied = true; break; }
          if (value < 0) unresolved.add(literal);
        }
        if (satisfied) continue;
        if (unresolved.size === 0) return null;
        if (unresolved.size === 1) {
          const literal = unresolved.values().next().value;
          current[Math.abs(literal) - 1] = Number(literal > 0);
          changed = true;
        }
      }
    }
    const variable = current.indexOf(-1);
    if (variable < 0) return current;
    for (const value of [0, 1]) {
      const branch = current.slice();
      branch[variable] = value;
      const answer = search(branch);
      if (answer !== null) return answer;
    }
    return null;
  }
  return search(values);
}

export function synthesize(game, initial, memoryBound) {
  throw Error('UNSUPPORTED: implement controller synthesis');
}
export function check(game, initial, controller) {
  throw Error('UNSUPPORTED: implement controller checking');
}
