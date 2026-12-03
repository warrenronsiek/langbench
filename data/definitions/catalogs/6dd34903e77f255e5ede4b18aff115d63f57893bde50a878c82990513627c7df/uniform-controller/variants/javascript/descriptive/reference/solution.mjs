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

export function check(game, initial, controller) {
  const k = controller.memoryCount, n = game.actions.length, count = n * k;
  const rows = Array(count).fill(0), disabled = Array(count).fill(false);
  for (let q = 0; q < count; q++) {
    const state = Math.floor(q / k), memory = q % k;
    const action = controller.action[memory][game.observations[state]];
    const successors = game.actions[state][action];
    disabled[q] = successors === 0;
    for (let target = 0; target < n; target++) if (successors & (1 << target)) {
      const after = controller.update[memory][game.observations[target]];
      rows[q] |= 1 << (target * k + after);
    }
  }
  const queue = [], parent = Array(count).fill(-2);
  for (let state = 0; state < n; state++) if (initial & (1 << state)) {
    queue.push(state * k);
    parent[state * k] = -1;
  }
  let illegal = -1;
  for (let at = 0; at < queue.length; at++) {
    const q = queue[at];
    if (illegal < 0 && disabled[q]) illegal = q;
    for (let target = 0; target < count; target++) if ((rows[q] & (1 << target)) && parent[target] === -2) {
      parent[target] = q;
      queue.push(target);
    }
  }
  const product = q => ({state: Math.floor(q / k), memory: q % k});
  function prefix(q) {
    const result = [];
    while (q >= 0) { result.push(product(q)); q = parent[q]; }
    return result.reverse();
  }
  if (illegal >= 0) return {kind: 'illegal', path: prefix(illegal)};
  for (const priority of [1, 3, 5]) {
    const eligible = parent.map((value, q) => value !== -2 && game.priorities[Math.floor(q / k)] <= priority);
    for (let anchor = 0; anchor < count; anchor++) {
      if (!eligible[anchor] || game.priorities[Math.floor(anchor / k)] !== priority) continue;
      const distance = Array(count).fill(-1), reverseQueue = [anchor];
      distance[anchor] = 0;
      for (let at = 0; at < reverseQueue.length; at++) {
        const target = reverseQueue[at];
        for (let source = 0; source < count; source++) if (eligible[source] && distance[source] < 0 && (rows[source] & (1 << target))) {
          distance[source] = distance[target] + 1;
          reverseQueue.push(source);
        }
      }
      let target = -1;
      for (let q = 0; q < count; q++) if (eligible[q] && (rows[anchor] & (1 << q)) && distance[q] >= 0) {
        if (target < 0 || distance[q] < distance[target]) target = q;
      }
      if (target < 0) continue;
      const cycle = [product(anchor)];
      while (target !== anchor) {
        cycle.push(product(target));
        for (let q = 0; q < count; q++) if (eligible[q] && (rows[target] & (1 << q)) && distance[q] === distance[target] - 1) {
          target = q;
          break;
        }
      }
      return {kind: 'lasso', prefix: prefix(anchor), cycle};
    }
  }
  return {kind: 'winning'};
}

function controllerAssignment(n, clauses) {
  function search(values) {
    let changed = true;
    while (changed) {
      changed = false;
      for (const clause of clauses) {
        let satisfied = false, remaining = 0, unit = 0;
        for (const literal of clause) {
          const value = values[Math.abs(literal) - 1];
          if (value === Number(literal > 0)) { satisfied = true; break; }
          if (value < 0) { remaining++; unit = literal; }
        }
        if (satisfied) continue;
        if (remaining === 0) return null;
        if (remaining === 1) {
          values[Math.abs(unit) - 1] = Number(unit > 0);
          changed = true;
        }
      }
    }
    const variable = values.indexOf(-1);
    if (variable < 0) return values;
    for (const value of [0, 1]) {
      const branch = values.slice();
      branch[variable] = value;
      const answer = search(branch);
      if (answer !== null) return answer;
    }
    return null;
  }
  return search(Array(n).fill(-1));
}

export function synthesize(game, initial, memoryBound) {
  const o = game.observationCount;
  for (let k = 1; k <= memoryBound; k++) {
    const width = k * o, variables = width * (k === 2 ? 2 : 1), clauses = [];
    while (true) {
      const values = controllerAssignment(variables, clauses);
      if (values === null) break;
      const controller = {memoryCount: k,
        action: Array.from({length: k}, (_, m) => values.slice(m * o, (m + 1) * o)),
        update: Array.from({length: k}, (_, m) => k === 1 ? Array(o).fill(0) : values.slice(width + m * o, width + (m + 1) * o))};
      const result = check(game, initial, controller);
      if (result.kind === 'winning') return controller;
      const used = new Set();
      const action = q => used.add(q.memory * o + game.observations[q.state]);
      function edge(source, target) {
        action(source);
        if (k === 2) used.add(width + source.memory * o + game.observations[target.state]);
      }
      if (result.kind === 'illegal') {
        for (let i = 1; i < result.path.length; i++) edge(result.path[i - 1], result.path[i]);
        action(result.path[result.path.length - 1]);
      } else {
        for (let i = 1; i < result.prefix.length; i++) edge(result.prefix[i - 1], result.prefix[i]);
        for (let i = 0; i < result.cycle.length; i++) edge(result.cycle[i], result.cycle[(i + 1) % result.cycle.length]);
      }
      clauses.push([...used].sort((a, b) => a - b).map(i => values[i] ? -(i + 1) : i + 1));
    }
  }
  return null;
}


export function checkFair(game, initial, assumptions, controller) {
  const k = controller.memoryCount, n = game.actions.length, count = n * k, f = assumptions.length;
  const adjacent = Array.from({length: count}, () => []), events = Array(count).fill(0), disabled = Array(count).fill(false);
  for (let q = 0; q < count; q++) {
    const v = Math.floor(q / k), m = q % k;
    const successors = game.actions[v][controller.action[m][game.observations[v]]];
    disabled[q] = successors === 0;
    for (let t = 0; t < n; t++) if (successors & (1 << t)) adjacent[q].push(t * k + controller.update[m][game.observations[t]]);
    for (let i = 0; i < f; i++) {
      if (assumptions[i].request & (1 << v)) events[q] |= 1 << i;
      if (assumptions[i].grant & (1 << v)) events[q] |= 1 << (f + i);
    }
  }
  const parent = Array(count).fill(-2), queue = [];
  for (let v = 0; v < n; v++) if (initial & (1 << v)) { queue.push(v * k); parent[v * k] = -1; }
  let illegal = -1;
  for (let at = 0; at < queue.length; at++) {
    const q = queue[at];
    if (illegal < 0 && disabled[q]) illegal = q;
    for (const t of adjacent[q]) if (parent[t] === -2) { parent[t] = q; queue.push(t); }
  }
  const product = q => ({state: Math.floor(q / k), memory: q % k});
  function prefix(q) {
    const path = [];
    while (q >= 0) { path.push(product(q)); q = parent[q]; }
    return path.reverse();
  }
  if (illegal >= 0) return {kind: 'illegal', path: prefix(illegal)};
  const masks = 1 << (2 * f), requests = (1 << f) - 1;
  for (const p of [1, 3, 5]) {
    const allowed = adjacent.map(row => row.filter(t => game.priorities[Math.floor(t / k)] <= p));
    for (let anchor = 0; anchor < count; anchor++) {
      if (parent[anchor] === -2 || game.priorities[Math.floor(anchor / k)] !== p) continue;
      const start = anchor * masks + events[anchor], previous = Array(count * masks).fill(-2), pending = [start];
      previous[start] = -1;
      for (let at = 0; at < pending.length; at++) {
        const node = pending[at], q = Math.floor(node / masks), seen = node % masks;
        for (const target of allowed[q]) {
          const after = seen | events[target];
          if (target === anchor && !((after & requests) & ~(after >> f))) {
            const walk = [product(anchor)];
            for (let code = node; code >= 0; code = previous[code]) walk.push(product(Math.floor(code / masks)));
            walk.reverse();
            return {kind: 'fair_lasso', prefix: prefix(anchor), walk};
          }
          const next = target * masks + after;
          if (previous[next] === -2) { previous[next] = node; pending.push(next); }
        }
      }
    }
  }
  return {kind: 'winning'};
}

function fairAssignment(n, clauses, floor) {
  const encoded = [];
  for (const clause of clauses) {
    let positive = 0, negative = 0;
    for (const literal of clause) {
      if (literal > 0) positive |= 1 << (literal - 1);
      else negative |= 1 << (-literal - 1);
    }
    if (!(positive & negative)) encoded.push([positive, negative, positive | negative]);
  }
  const full = (1 << n) - 1;
  function aboveFloor(zeros) {
    const maximum = full & ~zeros, different = maximum ^ floor, first = different & -different;
    return Boolean(first && (maximum & first));
  }
  function search(zeros, ones) {
    if (floor >= 0 && !aboveFloor(zeros)) return null;
    let changed = true;
    while (changed) {
      changed = false;
      for (const [positive, negative, variables] of encoded) {
        if ((positive & ones) || (negative & zeros)) continue;
        const remaining = variables & ~(zeros | ones);
        if (!remaining) return null;
        if (!(remaining & (remaining - 1))) {
          if (positive & remaining) ones |= remaining;
          else zeros |= remaining;
          changed = true;
        }
      }
    }
    if (floor >= 0 && !aboveFloor(zeros)) return null;
    const remaining = full & ~(zeros | ones);
    if (!remaining) return ones;
    const variable = remaining & -remaining;
    const answer = search(zeros | variable, ones);
    return answer === null ? search(zeros, ones | variable) : answer;
  }
  const answer = search(0, 0);
  return answer === null ? null : Array.from({length: n}, (_, i) => (answer >> i) & 1);
}

export function synthesizeFair(game, initial, assumptions, memoryBound) {
  const o = game.observationCount;
  for (let k = 1; k <= memoryBound; k++) {
    const width = k * o, variables = width * (k === 2 ? 2 : 1), clauses = [];
    let floor = -1;
    while (true) {
      const values = fairAssignment(variables, clauses, floor);
      if (values === null) break;
      const controller = {memoryCount: k,
        action: Array.from({length: k}, (_, m) => values.slice(m * o, (m + 1) * o)),
        update: Array.from({length: k}, (_, m) => k === 1 ? Array(o).fill(0) : values.slice(width + m * o, width + (m + 1) * o))};
      const result = checkFair(game, initial, assumptions, controller);
      if (result.kind === 'winning') return controller;
      const used = new Set();
      const action = q => used.add(q.memory * o + game.observations[q.state]);
      function edge(source, target) {
        action(source);
        if (k === 2) used.add(width + source.memory * o + game.observations[target.state]);
      }
      const path = result.kind === 'illegal' ? result.path : result.prefix;
      for (let i = 1; i < path.length; i++) edge(path[i - 1], path[i]);
      if (result.kind === 'illegal') action(path[path.length - 1]);
      else for (let i = 1; i < result.walk.length; i++) edge(result.walk[i - 1], result.walk[i]);
      clauses.push([...used].sort((a, b) => a - b).map(i => values[i] ? -(i + 1) : i + 1));
      floor = values.reduce((mask, value, i) => mask | (value << i), 0);
    }
  }
  return null;
}
