import fs from 'node:fs';
import * as g from './solution.mjs';
function run(values) {
  const [mode, ...v] = values;
  const point = i => new g.Point(...v.slice(i, i + 3));
  const packed = p => `${p.x} ${p.y} ${p.w}`;
  switch (mode) {
    case 0: return packed(g.normalizePoint(...v));
    case 1: { const l = g.supportLine(...v); return `${l.a} ${l.b} ${l.c}`; }
    case 2: return String(g.comparePoints(point(0), point(3)));
    case 3: return String(g.orientation(point(0), point(3), point(6)));
    case 4: return String(g.lineSide(new g.Line(...v.slice(0, 3)), point(3)));
    case 5: {
      const ps = [0, 2, 4, 6].map(i => new g.Point(v[i], v[i + 1], 1));
      const found = g.segmentIntersection(...ps);
      return [found.length, ...found.map(packed)].join(' ');
    }
    case 6: return String(g.compareDirections(...v));
    case 7: return packed(g.midpoint(point(0), point(3)));
    case 8: {
      const n = v[0], ring = [];
      for (let i = 1; i <= 2 * n; i += 2) ring.push(new g.Point(v[i], v[i + 1], 1));
      return String(g.locateInRing(ring, point(1 + 2 * n)));
    }
    case 9: return String(g.gcd(...v));
    default: throw new Error('unknown mode');
  }
}
const input = fs.readFileSync(0, 'utf8').trim();
if (input.length) process.stdout.write(input.split(/\r?\n/).map(
  line => run(line.trim().split(/\s+/).map(Number))).join('\n') + '\n');
