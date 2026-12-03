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
use std::collections::{BTreeMap, BTreeSet};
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

#[derive(Clone, Copy)]
struct Probe { p: Point, dx: i64, dy: i64 }
fn direction(a: Point, b: Point) -> (i64, i64) { (b.x*a.w-a.x*b.w,b.y*a.w-a.y*b.w) }
fn probe_orientation(a: Point, b: Point, probe: Probe) -> i64 {
    let constant = orientation(a,b,probe.p);
    if constant != 0 { return constant; }
    let (ex,ey) = direction(a,b); (ex*probe.dy-ey*probe.dx).signum()
}
fn probe_y(a: Point, probe: Probe) -> i64 {
    let constant = (a.y*probe.p.w-probe.p.y*a.w).signum();
    if constant != 0 { constant } else { -probe.dy.signum() }
}
fn winding(edges: &[(Point,Point)], probe: Probe) -> i64 {
    let mut count=0;
    for &(a,b) in edges {
        let (ay,by)=(probe_y(a,probe),probe_y(b,probe));
        if ay<=0 && by>0 && probe_orientation(a,b,probe)>0 { count+=1; }
        else if by<=0 && ay>0 && probe_orientation(a,b,probe)<0 { count-=1; }
    }
    count
}
fn ring_edges(ring: &[Point]) -> Vec<(Point,Point)> {
    (0..ring.len()).map(|i|(ring[i],ring[(i+1)%ring.len()])).collect()
}
fn layer_contains(layer: &Layer, probe: Probe) -> i64 {
    layer.iter().fold(0,|parity,ring|parity ^ i64::from(winding(&ring_edges(ring),probe)!=0))
}
fn boolean(a: bool,b: bool,op: i64) -> bool {
    match op { 3=>a||b,4=>a&&b,5=>a&&!b,6=>a!=b,_=>unreachable!() }
}
fn formula_value(tokens: &[i64],mask: i64) -> i64 {
    let mut stack=Vec::new();
    for &token in tokens {
        if token<3 { stack.push(mask & (1<<token)!=0); }
        else { let b=stack.pop().unwrap();let a=stack.pop().unwrap();stack.push(boolean(a,b,token)); }
    }
    i64::from(stack[0])
}
fn source_segments(layers: &[Layer]) -> Vec<SourceSegment> {
    layers.iter().flat_map(|layer|layer.iter().flat_map(|ring|ring_edges(ring).into_iter().map(|(a,b)|SourceSegment{a,b}))).collect()
}
fn geometry(segments: &[SourceSegment]) -> (Vec<Point>,Vec<BoundaryEdge>) {
    let mut vertices: Vec<Point>=segments.iter().flat_map(|s|[s.a,s.b]).collect();
    for (i,s) in segments.iter().enumerate() { for t in &segments[..i] { vertices.extend(segment_intersection(s.a,s.b,t.a,t.b)); } }
    vertices.sort_by(|a,b|compare_points(*a,*b).cmp(&0));vertices.dedup();
    let mut pieces=BTreeSet::new();
    for s in segments {
        let (a,b)=if compare_points(s.a,s.b)>0 {(s.b,s.a)}else{(s.a,s.b)};
        let line=support_line(a.x,a.y,b.x,b.y);
        let cut: Vec<usize>=vertices.iter().enumerate().filter(|(_,p)|line_side(line,**p)==0&&compare_points(a,**p)<=0&&compare_points(**p,b)<=0).map(|(i,_)|i).collect();
        for pair in cut.windows(2) { pieces.insert((pair[0],pair[1])); }
    }
    (vertices,pieces.into_iter().map(|(u,v)|BoundaryEdge{u,v,left_mask:0,right_mask:0,left_selected:0,right_selected:0}).collect())
}
fn cycles(successor: &[usize],domain: &[usize]) -> Vec<Vec<usize>> {
    let mut unseen=vec![false;successor.len()];for &h in domain {unseen[h]=true;}
    let mut result=Vec::new();
    for start in 0..successor.len() { if unseen[start] {
        let mut h=start;let mut cycle=Vec::new();
        while unseen[h] { unseen[h]=false;cycle.push(h);h=successor[h]; }
        result.push(cycle);
    }}
    result
}
struct Embedding {
    vertices: Vec<Point>,edges: Vec<BoundaryEdge>,out: Vec<Vec<usize>>,target: Vec<usize>,position: Vec<usize>,next: Vec<usize>,
    face: Vec<usize>,walk_edges: Vec<Vec<(Point,Point)>>,face_walks: Vec<Vec<usize>>,face_probes: Vec<Option<Probe>>,signature_face: BTreeMap<Vec<i64>,usize>,
}
impl Embedding {
    fn new(vertices: &[Point],edges: &[BoundaryEdge]) -> Self {
        let mut out=vec![Vec::new();vertices.len()];let mut origin=Vec::new();let mut target=Vec::new();
        for (i,e) in edges.iter().enumerate() { origin.extend([e.u,e.v]);target.extend([e.v,e.u]);out[e.u].push(2*i);out[e.v].push(2*i+1); }
        let directions: Vec<(i64,i64)>=origin.iter().enumerate().map(|(h,&a)|direction(vertices[a],vertices[target[h]])).collect();
        let mut position=vec![0;origin.len()];
        for outgoing in &mut out {
            outgoing.sort_by(|&a,&b|compare_directions(directions[a].0,directions[a].1,directions[b].0,directions[b].1).cmp(&0));
            for (i,&h) in outgoing.iter().enumerate(){position[h]=i;}
        }
        let next: Vec<usize>=target.iter().enumerate().map(|(h,&b)|{let os=&out[b];os[(position[h^1]+os.len()-1)%os.len()]}).collect();
        let walks=cycles(&next,&(0..next.len()).collect::<Vec<_>>());
        let walk_edges: Vec<Vec<(Point,Point)>>=walks.iter().map(|walk|walk.iter().map(|&h|(vertices[origin[h]],vertices[target[h]])).collect()).collect();
        let probes: Vec<Probe>=walks.iter().map(|walk|{let h=walk[0];Probe{p:midpoint(vertices[origin[h]],vertices[target[h]]),dx:-directions[h].1,dy:directions[h].0}}).collect();
        let signatures: Vec<Vec<i64>>=probes.iter().map(|&probe|walk_edges.iter().map(|es|winding(es,probe)).collect()).collect();
        let zero=vec![0;walks.len()];let mut groups: BTreeMap<Vec<i64>,Vec<usize>>=BTreeMap::new();
        for (i,s) in signatures.iter().enumerate(){groups.entry(s.clone()).or_default().push(i);}
        if groups.is_empty(){groups.insert(zero.clone(),Vec::new());}
        let mut ordered: Vec<Vec<i64>>=groups.keys().cloned().collect();
        ordered.sort_by_key(|s|(s!=&zero,groups[s].first().map(|&w|walks[w][0]).unwrap_or(0)));
        let signature_face: BTreeMap<Vec<i64>,usize>=ordered.iter().enumerate().map(|(i,s)|(s.clone(),i)).collect();
        let face_walks=ordered.iter().map(|s|groups[s].iter().map(|&w|walks[w][0]).collect()).collect();
        let face_probes=ordered.iter().map(|s|groups[s].first().map(|&w|probes[w])).collect();
        let mut face=vec![0;next.len()];for (w,walk) in walks.iter().enumerate(){for &h in walk{face[h]=signature_face[&signatures[w]];}}
        Self{vertices:vertices.to_vec(),edges:edges.to_vec(),out,target,position,next,face,walk_edges,face_walks,face_probes,signature_face}
    }
    fn signature(&self,probe: Probe) -> Vec<i64> {self.walk_edges.iter().map(|es|winding(es,probe)).collect()}
    fn incident_faces(&self,p: Point) -> Vec<usize> {
        for (v,&q) in self.vertices.iter().enumerate(){if equal_points(p,q){return self.out[v].iter().map(|&h|self.face[h]).collect::<BTreeSet<_>>().into_iter().collect();}}
        for (e,edge) in self.edges.iter().enumerate(){let(a,b)=(self.vertices[edge.u],self.vertices[edge.v]);if orientation(a,b,p)==0&&compare_points(a,p)<=0&&compare_points(p,b)<=0{return [self.face[2*e],self.face[2*e+1]].into_iter().collect::<BTreeSet<_>>().into_iter().collect();}}
        vec![self.signature_face[&self.signature(Probe{p,dx:0,dy:0})]]
    }
}
fn materialize<F:Fn(Probe)->(i64,i64)>(segments: Vec<SourceSegment>,source_count: usize,label_face: F) -> Boundary {
    let(vertices,mut edges)=geometry(&segments);let graph=Embedding::new(&vertices,&edges);
    let mut labels=vec![(0,0)];labels.extend(graph.face_probes.iter().skip(1).map(|probe|label_face(probe.unwrap())));
    for(e,edge)in edges.iter_mut().enumerate(){(edge.left_mask,edge.left_selected)=labels[graph.face[2*e]];(edge.right_mask,edge.right_selected)=labels[graph.face[2*e+1]];}
    Boundary{source_count,segments,vertices,edges}
}
pub fn overlay(layers: &[Layer],formula: &[i64]) -> Boundary {
    materialize(source_segments(layers),layers.len(),|probe|{let mask=layers.iter().enumerate().fold(0,|mask,(i,layer)|mask+(layer_contains(layer,probe)<<i));(mask,formula_value(formula,mask))})
}
pub fn compose(boundary: &Boundary,layer: &Layer,op: i64) -> Boundary {
    let active: Vec<(Point,Point)>=boundary.edges.iter().filter(|e|e.left_selected!=e.right_selected).map(|e|{let(a,b)=(boundary.vertices[e.u],boundary.vertices[e.v]);if e.left_selected!=0{(a,b)}else{(b,a)}}).collect();
    let mut segments=boundary.segments.clone();segments.extend(source_segments(std::slice::from_ref(layer)));
    materialize(segments,2,|probe|{let a=i64::from(winding(&active,probe)!=0);let b=layer_contains(layer,probe);(a+2*b,i64::from(boolean(a!=0,b!=0,op)))})
}
struct UnionFind {parent: Vec<usize>}
impl UnionFind {
    fn new(count: usize)->Self{Self{parent:(0..count).collect()}}
    fn find(&mut self,mut a: usize)->usize{while self.parent[a]!=a{self.parent[a]=self.parent[self.parent[a]];a=self.parent[a];}a}
    fn join(&mut self,a: usize,b: usize){let(a,b)=(self.find(a),self.find(b));self.parent[b]=a;}
}
pub fn analyze(boundary: &Boundary,queries: &[Point],contains_queries: &[ContainsQuery]) -> Topology {
    let graph=Embedding::new(&boundary.vertices,&boundary.edges);let count=graph.face_walks.len();
    let(mut masks,mut selected)=(vec![0;count],vec![0;count]);
    for(h,&f)in graph.face.iter().enumerate(){let e=&boundary.edges[h/2];masks[f]=if h%2==0{e.left_mask}else{e.right_mask};selected[f]=if h%2==0{e.left_selected}else{e.right_selected};}
    let mut union=UnionFind::new(count);
    for e in 0..boundary.edges.len(){let(a,b)=(graph.face[2*e],graph.face[2*e+1]);if selected[a]==selected[b]{union.join(a,b);}}
    let(mut selected_groups,mut free_groups):(BTreeMap<usize,Vec<usize>>,BTreeMap<usize,Vec<usize>>)=(BTreeMap::new(),BTreeMap::new());
    for f in 0..count{let groups=if selected[f]!=0{&mut selected_groups}else{&mut free_groups};groups.entry(union.find(f)).or_default().push(f);}
    let mut components:Vec<Vec<usize>>=selected_groups.into_values().collect();components.sort_by_key(|fs|fs[0]);
    let mut complements:Vec<Vec<usize>>=free_groups.into_values().collect();complements.sort_by_key(|fs|fs[0]);
    let(mut component_of,mut complement_of)=(vec![-1;count],vec![-1;count]);
    for(c,faces)in components.iter().enumerate(){for &f in faces{component_of[f]=c as i64;}}
    for(c,faces)in complements.iter().enumerate(){for &f in faces{complement_of[f]=c as i64;}}
    let(mut local_holes,mut enclosure)=(Vec::new(),Vec::new());
    for c in 0..components.len(){
        let mut free=UnionFind::new(count);
        for e in 0..boundary.edges.len(){let(a,b)=(graph.face[2*e],graph.face[2*e+1]);if component_of[a]!=c as i64&&component_of[b]!=c as i64{free.join(a,b);}}
        let roots:BTreeSet<usize>=(0..count).filter(|&f|component_of[f]!=c as i64).map(|f|free.find(f)).collect();local_holes.push(roots.len()-1);
        let outer=free.find(0);enclosure.push(components.iter().enumerate().map(|(d,fs)|i64::from(d!=c&&free.find(fs[0])!=outer)).collect::<Vec<_>>());
    }
    let mut active=Vec::new();let mut active_flags=vec![false;graph.next.len()];let mut incidence=BTreeSet::new();
    for(e,edge)in boundary.edges.iter().enumerate(){if edge.left_selected!=edge.right_selected{let h=if edge.left_selected!=0{2*e}else{2*e+1};active.push(h);active_flags[h]=true;incidence.insert((component_of[graph.face[h]] as usize,complement_of[graph.face[h^1]] as usize));}}
    let mut boundary_next=vec![0;graph.next.len()];
    for &h in &active{let os=&graph.out[graph.target[h]];let position=graph.position[h^1];for offset in 1..=os.len(){let candidate=os[(position+os.len()-offset)%os.len()];if active_flags[candidate]{boundary_next[h]=candidate;break;}}}
    let walks=cycles(&boundary_next,&active).into_iter().map(|halfedges|BoundaryWalk{component:component_of[graph.face[halfedges[0]]] as usize,halfedges}).collect();
    let locations=queries.iter().map(|&p|{
        let faces=graph.incident_faces(p);
        let components:Vec<usize>=faces.iter().filter(|&&f|selected[f]!=0).map(|&f|component_of[f] as usize).collect::<BTreeSet<_>>().into_iter().collect();
        let complements:Vec<usize>=faces.iter().filter(|&&f|selected[f]==0).map(|&f|complement_of[f] as usize).collect::<BTreeSet<_>>().into_iter().collect();
        let classification=if !components.is_empty()&&!complements.is_empty(){0}else if !components.is_empty(){1}else{-1};
        Location{classification,faces,components,complements}
    }).collect();
    Topology{halfedges:graph.next.iter().zip(&graph.face).map(|(&next,&left_face)|Halfedge{next,left_face}).collect(),
        faces:(0..count).map(|f|Face{mask:masks[f],selected:selected[f],component:component_of[f],complement:complement_of[f],walk_starts:graph.face_walks[f].clone()}).collect(),
        local_holes,complement_count:complements.len(),walks,incidences:incidence.into_iter().map(|(component,complement)|Incidence{component,complement}).collect(),locations,
        contains:contains_queries.iter().map(|q|ContainsAnswer{a:q.a,b:q.b,contained:enclosure[q.a][q.b]}).collect()}
}
pub fn encode_boundary(boundary: &Boundary) -> Vec<i64> {
    let mut values=vec![100,1,boundary.source_count as i64,boundary.segments.len() as i64];
    for s in &boundary.segments{values.extend([s.a.x,s.a.y,s.b.x,s.b.y]);}
    values.push(boundary.vertices.len() as i64);for p in &boundary.vertices{values.extend([p.x,p.y,p.w]);}
    values.push(boundary.edges.len() as i64);for e in &boundary.edges{values.extend([e.u as i64,e.v as i64,e.left_mask,e.right_mask,e.left_selected,e.right_selected]);}values
}
pub fn decode_boundary(values: &[i64]) -> Boundary {
    fn take(values:&[i64],position:&mut usize)->i64{let value=values[*position];*position+=1;value}
    let mut p=2;let source_count=take(values,&mut p) as usize;let m=take(values,&mut p) as usize;let mut segments=Vec::new();
    for _ in 0..m{let a=Point{x:take(values,&mut p),y:take(values,&mut p),w:1};let b=Point{x:take(values,&mut p),y:take(values,&mut p),w:1};segments.push(SourceSegment{a,b});}
    let n=take(values,&mut p) as usize;let mut vertices=Vec::new();for _ in 0..n{vertices.push(Point{x:take(values,&mut p),y:take(values,&mut p),w:take(values,&mut p)});}
    let n=take(values,&mut p) as usize;let mut edges=Vec::new();for _ in 0..n{edges.push(BoundaryEdge{u:take(values,&mut p) as usize,v:take(values,&mut p) as usize,left_mask:take(values,&mut p),right_mask:take(values,&mut p),left_selected:take(values,&mut p),right_selected:take(values,&mut p)});}
    Boundary{source_count,segments,vertices,edges}
}

// Constrained mesh extension; all preceding baseline code is preserved.
pub struct Triangle {
    pub component: usize,
    pub a: usize,
    pub b: usize,
    pub c: usize,
}
pub struct Mesh {
    pub component_count: usize,
    pub triangles: Vec<Triangle>,
}

pub fn triangulate(boundary: &Boundary) -> Mesh {
    use std::collections::{BTreeMap, BTreeSet};
    let vertices=&boundary.vertices;
    let n=vertices.len();
    let topology=analyze(boundary,&[],&[]);
    let mut rim=Vec::new();
    let mut edges=BTreeSet::new();
    let mut active=BTreeSet::new();
    let mut constraints=BTreeMap::new();
    for (i,e) in boundary.edges.iter().enumerate(){
        constraints.insert((e.u,e.v),i);
        if e.left_selected!=0||e.right_selected!=0{
            edges.insert((e.u,e.v));active.insert(e.u);active.insert(e.v);
        }
        if e.left_selected!=e.right_selected{
            let(a,b)=(vertices[e.u],vertices[e.v]);
            rim.push(if e.left_selected!=0{(a,b)}else{(b,a)});
        }
    }
    for &u in &active{for &v in &active{
        if u>=v||edges.contains(&(u,v)){continue;}
        let(a,b)=(vertices[u],vertices[v]);
        if(u+1..v).any(|w|orientation(a,b,vertices[w])==0){continue;}
        let crossing=edges.iter().any(|&(x,y)|{
            if x==u||x==v||y==u||y==v{return false;}
            let(c,d)=(vertices[x],vertices[y]);
            orientation(a,b,c)*orientation(a,b,d)<0&&orientation(c,d,a)*orientation(c,d,b)<0
        });
        if !crossing&&winding(&rim,Probe{p:midpoint(a,b),dx:0,dy:0})!=0{edges.insert((u,v));}
    }}
    let mut outgoing=vec![Vec::new();n];
    for &(u,v)in &edges{outgoing[u].push(v);outgoing[v].push(u);}
    let mut position=BTreeMap::new();
    for &u in &active{
        outgoing[u].sort_by(|&v,&w|{
            let(a,b)=direction(vertices[u],vertices[v]);let(c,d)=direction(vertices[u],vertices[w]);
            compare_directions(a,b,c,d).cmp(&0)
        });
        for(i,&v)in outgoing[u].iter().enumerate(){position.insert((u,v),i);}
    }
    let mut seen=BTreeSet::new();let mut faces=Vec::<[usize;3]>::new();
    for u in 0..n{for &v in &outgoing[u]{
        if seen.contains(&(u,v)){continue;}
        let mut walk=Vec::new();let(mut a,mut b)=(u,v);
        while !seen.contains(&(a,b)){
            seen.insert((a,b));walk.push(a);
            let next=outgoing[b][(position[&(b,a)]+outgoing[b].len()-1)%outgoing[b].len()];
            a=b;b=next;
        }
        if walk.len()!=3{continue;}
        let(p,q,r)=(vertices[walk[0]],vertices[walk[1]],vertices[walk[2]]);
        if orientation(p,q,r)<=0{continue;}
        let(dx,dy)=direction(p,q);
        if winding(&rim,Probe{p:midpoint(p,q),dx:-dy,dy:dx})!=0{faces.push([walk[0],walk[1],walk[2]]);}
    }}
    fn mesh_find(parent:&mut[usize],mut i:usize)->usize{
        while parent[i]!=i{parent[i]=parent[parent[i]];i=parent[i];}i
    }
    let mut parent:Vec<_>=(0..faces.len()).collect();
    let mut incidence=BTreeMap::new();let mut seeds=Vec::new();
    for(t,face)in faces.iter().enumerate(){for i in 0..3{
        let(u,v)=(face[i],face[(i+1)%3]);let key=(u.min(v),u.max(v));
        if let Some(&other)=incidence.get(&key){
            let a=mesh_find(&mut parent,t);let b=mesh_find(&mut parent,other);parent[a]=b;
        }else{incidence.insert(key,t);}
        if let Some(&index)=constraints.get(&key){
            let h=2*index+usize::from(u>v);
            let component=topology.faces[topology.halfedges[h].left_face].component;
            assert!(component>=0);seeds.push((t,component as usize));
        }
    }}
    let mut owners=BTreeMap::new();
    for(t,c)in seeds{let root=mesh_find(&mut parent,t);if let Some(&old)=owners.get(&root){assert_eq!(old,c);}owners.insert(root,c);}
    let triangles=faces.iter().enumerate().map(|(t,face)|Triangle{
        component:owners[&mesh_find(&mut parent,t)],a:face[0],b:face[1],c:face[2]
    }).collect();
    Mesh{component_count:topology.local_holes.len(),triangles}
}
