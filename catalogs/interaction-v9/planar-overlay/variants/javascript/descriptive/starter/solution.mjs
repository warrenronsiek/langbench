// Exact bounded planar primitives. All intermediates are exact Number integers.
export class Point {
  constructor(x, y, w) { this.x = x; this.y = y; this.w = w; }
}
export class Line {
  constructor(a, b, c) { this.a = a; this.b = b; this.c = c; }
}
export function gcd(a, b) {
  a = Math.abs(a); b = Math.abs(b);
  while (b !== 0) { const remainder = a % b; a = b; b = remainder; }
  return a;
}
const sign = value => value > 0 ? 1 : value < 0 ? -1 : 0;
export function normalizePoint(x, y, w) {
  let divisor = gcd(gcd(x, y), w);
  if (w < 0) divisor = -divisor;
  return new Point(x / divisor, y / divisor, w / divisor);
}
export function normalizeLine(a, b, c) {
  let divisor = gcd(gcd(a, b), c);
  if (a < 0 || (a === 0 && b < 0)) divisor = -divisor;
  return new Line(a / divisor, b / divisor, c / divisor);
}
export function supportLine(ax, ay, bx, by) {
  return normalizeLine(ay - by, bx - ax, ax * by - ay * bx);
}
export function comparePoints(p, q) {
  const order = sign(p.x * q.w - q.x * p.w);
  return order || sign(p.y * q.w - q.y * p.w);
}
export function equalPoints(p, q) {
  return p.x === q.x && p.y === q.y && p.w === q.w;
}
export function orientation(p, q, r) {
  return sign(p.x * (q.y * r.w - q.w * r.y)
    - p.y * (q.x * r.w - q.w * r.x)
    + p.w * (q.x * r.y - q.y * r.x));
}
export function lineSide(line, point) {
  return sign(line.a * point.x + line.b * point.y + line.c * point.w);
}
export function onSegment(a, b, p) {
  return orientation(a, b, p) === 0 &&
    Math.min(a.x, b.x) <= p.x && p.x <= Math.max(a.x, b.x) &&
    Math.min(a.y, b.y) <= p.y && p.y <= Math.max(a.y, b.y);
}
export function segmentIntersection(a, b, c, d) {
  const o1 = orientation(a, b, c), o2 = orientation(a, b, d);
  const o3 = orientation(c, d, a), o4 = orientation(c, d, b);
  if (o1 === 0 && o2 === 0 && o3 === 0 && o4 === 0) {
    const common = [];
    for (const p of [a, b, c, d]) {
      if (onSegment(a, b, p) && onSegment(c, d, p) &&
          !common.some(q => equalPoints(p, q))) common.push(p);
    }
    common.sort(comparePoints);
    return common.length < 3 ? common : [common[0], common[common.length - 1]];
  }
  if (o1 * o2 > 0 || o3 * o4 > 0) return [];
  const l = supportLine(a.x, a.y, b.x, b.y);
  const m = supportLine(c.x, c.y, d.x, d.y);
  return [normalizePoint(l.b * m.c - l.c * m.b,
    l.c * m.a - l.a * m.c, l.a * m.b - l.b * m.a)];
}
export function compareDirections(dx, dy, ex, ey) {
  const first = dy > 0 || (dy === 0 && dx > 0) ? 0 : 1;
  const second = ey > 0 || (ey === 0 && ex > 0) ? 0 : 1;
  return first !== second ? sign(first - second) : -sign(dx * ey - dy * ex);
}
export function midpoint(p, q) {
  return normalizePoint(p.x * q.w + q.x * p.w,
    p.y * q.w + q.y * p.w, 2 * p.w * q.w);
}
export function locateInRing(ring, p) {
  let inside = false;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length];
    const side = (b.x - a.x) * (p.y - a.y * p.w)
      - (b.y - a.y) * (p.x - a.x * p.w);
    if (side === 0 && Math.min(a.x, b.x) * p.w <= p.x &&
        p.x <= Math.max(a.x, b.x) * p.w && Math.min(a.y, b.y) * p.w <= p.y &&
        p.y <= Math.max(a.y, b.y) * p.w) return 0;
    if ((a.y * p.w <= p.y && p.y < b.y * p.w && side > 0) ||
        (b.y * p.w <= p.y && p.y < a.y * p.w && side < 0)) inside = !inside;
  }
  return inside ? 1 : -1;
}

// Materialized overlay extension; the frozen exact kernel precedes this code.
export class SourceSegment { constructor(a,b) { Object.assign(this,{a,b}); } }
export class BoundaryEdge { constructor(u,v,left_mask,right_mask,left_selected,right_selected) { Object.assign(this,{u,v,left_mask,right_mask,left_selected,right_selected}); } }
export class Boundary { constructor(source_count,segments,vertices,edges) { Object.assign(this,{source_count,segments,vertices,edges}); } }
export class Halfedge { constructor(next,left_face) { Object.assign(this,{next,left_face}); } }
export class Face { constructor(mask,selected,component,complement,walk_starts) { Object.assign(this,{mask,selected,component,complement,walk_starts}); } }
export class BoundaryWalk { constructor(component,halfedges) { Object.assign(this,{component,halfedges}); } }
export class Incidence { constructor(component,complement) { Object.assign(this,{component,complement}); } }
export class Location { constructor(classification,faces,components,complements) { Object.assign(this,{classification,faces,components,complements}); } }
export class ContainsQuery { constructor(a,b) { Object.assign(this,{a,b}); } }
export class ContainsAnswer { constructor(a,b,contained) { Object.assign(this,{a,b,contained}); } }
export class Topology { constructor(halfedges,faces,local_holes,complement_count,walks,incidences,locations,contains) { Object.assign(this,{halfedges,faces,local_holes,complement_count,walks,incidences,locations,contains}); } }

export function overlay(layers,formula) { return new Boundary(0,[],[],[]); }
export function analyze(boundary,queries,contains_queries) { return new Topology([],[],[],0,[],[],[],[]); }
export function compose(boundary,layer,op) { return new Boundary(0,[],[],[]); }
export function encodeBoundary(boundary) { return []; }
export function decodeBoundary(values) { return new Boundary(0,[],[],[]); }
