// Exact bounded planar primitives. See CONTRACT.md for accepted domains.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Point { pub x: i64, pub y: i64, pub w: i64 }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Line { pub a: i64, pub b: i64, pub c: i64 }

pub fn gcd(a: i64, b: i64) -> i64 {
    let (mut a, mut b) = (a.abs(), b.abs());
    while b != 0 { let remainder = a % b; a = b; b = remainder; }
    a
}
pub fn normalize_point(x: i64, y: i64, w: i64) -> Point {
    let mut divisor = gcd(gcd(x, y), w);
    if w < 0 { divisor = -divisor; }
    Point { x: x / divisor, y: y / divisor, w: w / divisor }
}
pub fn normalize_line(a: i64, b: i64, c: i64) -> Line {
    let mut divisor = gcd(gcd(a, b), c);
    if a < 0 || (a == 0 && b < 0) { divisor = -divisor; }
    Line { a: a / divisor, b: b / divisor, c: c / divisor }
}
pub fn support_line(ax: i64, ay: i64, bx: i64, by: i64) -> Line {
    normalize_line(ay - by, bx - ax, ax * by - ay * bx)
}
pub fn compare_points(p: Point, q: Point) -> i64 {
    let order = (p.x * q.w - q.x * p.w).signum();
    if order != 0 { order } else { (p.y * q.w - q.y * p.w).signum() }
}
pub fn equal_points(p: Point, q: Point) -> bool { p == q }
pub fn orientation(p: Point, q: Point, r: Point) -> i64 {
    (p.x * (q.y * r.w - q.w * r.y)
        - p.y * (q.x * r.w - q.w * r.x)
        + p.w * (q.x * r.y - q.y * r.x)).signum()
}
pub fn line_side(line: Line, point: Point) -> i64 {
    (line.a * point.x + line.b * point.y + line.c * point.w).signum()
}
pub fn on_segment(a: Point, b: Point, p: Point) -> bool {
    orientation(a, b, p) == 0 && a.x.min(b.x) <= p.x && p.x <= a.x.max(b.x)
        && a.y.min(b.y) <= p.y && p.y <= a.y.max(b.y)
}
pub fn segment_intersection(a: Point, b: Point, c: Point, d: Point) -> Vec<Point> {
    let (o1, o2) = (orientation(a, b, c), orientation(a, b, d));
    let (o3, o4) = (orientation(c, d, a), orientation(c, d, b));
    if o1 == 0 && o2 == 0 && o3 == 0 && o4 == 0 {
        let mut common = Vec::new();
        for p in [a, b, c, d] {
            if on_segment(a, b, p) && on_segment(c, d, p) &&
                !common.iter().any(|q| equal_points(p, *q)) { common.push(p); }
        }
        common.sort_by(|p, q| compare_points(*p, *q).cmp(&0));
        return if common.len() < 3 { common } else { vec![common[0], common[common.len() - 1]] };
    }
    if o1 * o2 > 0 || o3 * o4 > 0 { return Vec::new(); }
    let l = support_line(a.x, a.y, b.x, b.y);
    let m = support_line(c.x, c.y, d.x, d.y);
    vec![normalize_point(l.b * m.c - l.c * m.b, l.c * m.a - l.a * m.c,
        l.a * m.b - l.b * m.a)]
}
pub fn compare_directions(dx: i64, dy: i64, ex: i64, ey: i64) -> i64 {
    let first: i64 = if dy > 0 || (dy == 0 && dx > 0) { 0 } else { 1 };
    let second: i64 = if ey > 0 || (ey == 0 && ex > 0) { 0 } else { 1 };
    if first != second { (first - second).signum() } else { -(dx * ey - dy * ex).signum() }
}
pub fn midpoint(p: Point, q: Point) -> Point {
    normalize_point(p.x * q.w + q.x * p.w, p.y * q.w + q.y * p.w, 2 * p.w * q.w)
}
pub fn locate_in_ring(ring: &[Point], p: Point) -> i64 {
    let mut inside = false;
    for (i, a) in ring.iter().enumerate() {
        let b = ring[(i + 1) % ring.len()];
        let side = (b.x - a.x) * (p.y - a.y * p.w) - (b.y - a.y) * (p.x - a.x * p.w);
        if side == 0 && a.x.min(b.x) * p.w <= p.x && p.x <= a.x.max(b.x) * p.w
            && a.y.min(b.y) * p.w <= p.y && p.y <= a.y.max(b.y) * p.w { return 0; }
        if (a.y * p.w <= p.y && p.y < b.y * p.w && side > 0)
            || (b.y * p.w <= p.y && p.y < a.y * p.w && side < 0) { inside = !inside; }
    }
    if inside { 1 } else { -1 }
}

// Materialized overlay extension; the frozen exact kernel precedes this code.
pub type Ring = Vec<Point>;
pub type Layer = Vec<Ring>;
#[derive(Clone, Debug)]
pub struct SourceSegment { pub a: Point, pub b: Point }
#[derive(Clone, Debug)]
pub struct BoundaryEdge { pub u: usize, pub v: usize, pub left_mask: i64, pub right_mask: i64, pub left_selected: i64, pub right_selected: i64 }
#[derive(Clone, Debug)]
pub struct Boundary { pub source_count: usize, pub segments: Vec<SourceSegment>, pub vertices: Vec<Point>, pub edges: Vec<BoundaryEdge> }
#[derive(Clone, Debug)]
pub struct Halfedge { pub next: usize, pub left_face: usize }
#[derive(Clone, Debug)]
pub struct Face { pub mask: i64, pub selected: i64, pub component: i64, pub complement: i64, pub walk_starts: Vec<usize> }
#[derive(Clone, Debug)]
pub struct BoundaryWalk { pub component: usize, pub halfedges: Vec<usize> }
#[derive(Clone, Debug)]
pub struct Incidence { pub component: usize, pub complement: usize }
#[derive(Clone, Debug)]
pub struct Location { pub classification: i64, pub faces: Vec<usize>, pub components: Vec<usize>, pub complements: Vec<usize> }
#[derive(Clone, Debug)]
pub struct ContainsQuery { pub a: usize, pub b: usize }
#[derive(Clone, Debug)]
pub struct ContainsAnswer { pub a: usize, pub b: usize, pub contained: i64 }
#[derive(Clone, Debug)]
pub struct Topology { pub halfedges: Vec<Halfedge>, pub faces: Vec<Face>, pub local_holes: Vec<usize>, pub complement_count: usize, pub walks: Vec<BoundaryWalk>, pub incidences: Vec<Incidence>, pub locations: Vec<Location>, pub contains: Vec<ContainsAnswer> }

pub fn overlay(_layers:&[Layer],_formula:&[i64])->Boundary { Boundary{source_count:0,segments:Vec::new(),vertices:Vec::new(),edges:Vec::new()} }
pub fn analyze(_boundary:&Boundary,_queries:&[Point],_contains_queries:&[ContainsQuery])->Topology { Topology{halfedges:Vec::new(),faces:Vec::new(),local_holes:Vec::new(),complement_count:0,walks:Vec::new(),incidences:Vec::new(),locations:Vec::new(),contains:Vec::new()} }
pub fn compose(_boundary:&Boundary,_layer:&Layer,_op:i64)->Boundary { Boundary{source_count:0,segments:Vec::new(),vertices:Vec::new(),edges:Vec::new()} }
pub fn encode_boundary(_boundary:&Boundary)->Vec<i64> { Vec::new() }
pub fn decode_boundary(_values:&[i64])->Boundary { Boundary{source_count:0,segments:Vec::new(),vertices:Vec::new(),edges:Vec::new()} }
