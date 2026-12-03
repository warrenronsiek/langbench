import fs from 'node:fs';
import {reachable, strongComponents, checkPolicy, solveCnf, synthesize, check, synthesizeFair, checkFair} from './solution.mjs';

function run(line) {
  if (Buffer.byteLength(line) > 16384) throw Error();
  const pieces = line.split(/[ \t\r]+/).filter(x => x.length > 0);
  if (pieces.some(x => x.length > 7 || !/^-?[0-9]+$/.test(x))) throw Error();
  const values = pieces.map(Number);
  if (values.some(x => x < -65535 || x > 65535)) throw Error();
  let position = 0;
  function take(low, high) {
    if (position === values.length) throw Error();
    const value = values[position++];
    if (value < low || value > high) throw Error();
    return value;
  }
  const mode = take(1, 8), n = take(0, mode === 4 ? 20 : 16), limit = (1 << n) - 1;
  const readRows = () => Array.from({length: n}, () => take(0, limit));
  const states = mask => Array.from({length: n}, (_, s) => s).filter(s => mask & (1 << s));
  let output;
  if (mode === 1) {
    const initial = take(0, limit), found = states(reachable(readRows(), initial));
    output = [found.length, ...found];
  } else if (mode === 2) {
    const groups = strongComponents(readRows());
    output = [groups.length, ...groups.flatMap(group => [group.length, ...group])];
  } else if (mode === 3) {
    const initial = take(0, limit), unsafe = take(0, limit);
    const actions = Array.from({length: n}, () => [take(0, limit), take(0, limit)]);
    const policy = Array.from({length: n}, () => take(0, 1));
    const result = checkPolicy(actions, policy, initial, unsafe), found = states(result.reached);
    output = [Number(result.safe), found.length, ...found, result.path.length, ...result.path];
  } else if (mode === 4) {
    const count = take(0, 96), assumptionCount = take(0, 20);
    function literal() { const value = take(-n, n); if (value === 0) throw Error(); return value; }
    const assumptions = Array.from({length: assumptionCount}, literal);
    const clauses = Array.from({length: count}, () => Array.from({length: take(0, 20)}, literal));
    if (clauses.reduce((sum, clause) => sum + clause.length, 0) > 256) throw Error();
    const assignment = solveCnf(n, clauses, assumptions);
    output = assignment === null ? [0] : [1, n, ...assignment];
  } else if (mode >= 7) {
    const o = take(1, 4), initial = take(0, limit), bound = mode === 7 ? take(1, 2) : 0, f = take(0, 2);
    const observations = [], priorities = [], actions = [];
    for (let v = 0; v < n; v++) {
      observations.push(take(0, o - 1)); priorities.push(take(0, 5)); actions.push([take(0, limit), take(0, limit)]);
    }
    const assumptions = Array.from({length: f}, () => ({request: take(0, limit), grant: take(0, limit)}));
    const game = {observationCount: o, observations, priorities, actions};
    if (mode === 7) {
      const controller = synthesizeFair(game, initial, assumptions, bound);
      output = controller === null ? [0] : [1, controller.memoryCount, ...controller.action.flat(), ...controller.update.flat()];
    } else {
      const k = take(1, 2), action = Array.from({length: k}, () => Array.from({length: o}, () => take(0, 1)));
      const update = Array.from({length: k}, () => Array.from({length: o}, () => take(0, k - 1)));
      const result = checkFair(game, initial, assumptions, {memoryCount: k, action, update});
      const pairs = path => path.flatMap(q => [q.state, q.memory]);
      output = result.kind === 'winning' ? [1] : result.kind === 'illegal' ? [0, result.path.length, ...pairs(result.path)] : [2, result.prefix.length, ...pairs(result.prefix), result.walk.length, ...pairs(result.walk)];
    }
  } else {
    const o = take(1, 5), initial = take(0, limit), bound = mode === 5 ? take(1, 2) : 0;
    const observations = [], priorities = [], actions = [];
    for (let s = 0; s < n; s++) {
      observations.push(take(0, o - 1)); priorities.push(take(0, 5)); actions.push([take(0, limit), take(0, limit)]);
    }
    const game = {observationCount: o, observations, priorities, actions};
    if (mode === 5) {
      const controller = synthesize(game, initial, bound);
      output = controller === null ? [0] : [1, controller.memoryCount, ...controller.action.flat(), ...controller.update.flat()];
    } else {
      const k = take(1, 2), action = Array.from({length: k}, () => Array.from({length: o}, () => take(0, 1)));
      const update = Array.from({length: k}, () => Array.from({length: o}, () => take(0, k - 1)));
      const result = check(game, initial, {memoryCount: k, action, update});
      const pairs = path => path.flatMap(q => [q.state, q.memory]);
      output = result.kind === 'winning' ? [1] : result.kind === 'illegal' ? [0, result.path.length, ...pairs(result.path)] : [2, result.prefix.length, ...pairs(result.prefix), result.cycle.length, ...pairs(result.cycle)];
    }
  }
  if (position !== values.length) throw Error();
  return output.join(' ');
}

const lines = fs.readFileSync(0, 'utf8').split('\n');
if (lines[lines.length - 1] === '') lines.pop();
for (const line of lines) {
  try { console.log(run(line)); } catch { console.log('ERROR'); }
}
