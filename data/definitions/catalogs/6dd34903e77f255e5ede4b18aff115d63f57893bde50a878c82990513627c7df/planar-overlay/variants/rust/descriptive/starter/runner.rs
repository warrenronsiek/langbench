mod solution;
use solution::*;
use std::io::{self, BufRead, Write};
fn point(v: &[i64], i: usize) -> Point { Point { x: v[i], y: v[i + 1], w: v[i + 2] } }
fn packed(p: Point) -> String { format!("{} {} {}", p.x, p.y, p.w) }
fn run(values: &[i64]) -> String {
    let v = &values[1..];
    match values[0] {
        0 => packed(normalize_point(v[0], v[1], v[2])),
        1 => { let l = support_line(v[0], v[1], v[2], v[3]); format!("{} {} {}", l.a, l.b, l.c) }
        2 => compare_points(point(v, 0), point(v, 3)).to_string(),
        3 => orientation(point(v, 0), point(v, 3), point(v, 6)).to_string(),
        4 => line_side(Line { a: v[0], b: v[1], c: v[2] }, point(v, 3)).to_string(),
        5 => {
            let ps: Vec<Point> = (0..8).step_by(2).map(|i| Point { x: v[i], y: v[i + 1], w: 1 }).collect();
            let found = segment_intersection(ps[0], ps[1], ps[2], ps[3]);
            let mut output = found.len().to_string();
            for p in found { output.push(' '); output.push_str(&packed(p)); }
            output
        }
        6 => compare_directions(v[0], v[1], v[2], v[3]).to_string(),
        7 => packed(midpoint(point(v, 0), point(v, 3))),
        8 => {
            let n = v[0] as usize;
            let ring: Vec<Point> = (1..1 + 2 * n).step_by(2).map(|i| Point { x: v[i], y: v[i + 1], w: 1 }).collect();
            locate_in_ring(&ring, point(v, 1 + 2 * n)).to_string()
        }
        9 => gcd(v[0], v[1]).to_string(),
        14 => mesh_run(values),
        _ => feature_run(values),
    }
}
fn main() {
    let input = io::stdin();
    let mut output = io::BufWriter::new(io::stdout());
    for line in input.lock().lines() {
        let values: Vec<i64> = line.unwrap().split_whitespace().map(|s| s.parse().unwrap()).collect();
        writeln!(output, "{}", run(&values)).unwrap();
    }
}
struct Reader<'a>{values:&'a[i64],position:usize}
impl<'a> Reader<'a>{
    fn take(&mut self)->i64{let value=self.values[self.position];self.position+=1;value}
    fn layer(&mut self)->Layer{let count=self.take();let mut rings=Vec::new();for _ in 0..count{let n=self.take();let mut ring=Vec::new();for _ in 0..n{ring.push(Point{x:self.take(),y:self.take(),w:1});}rings.push(ring);}rings}
    fn layers(&mut self)->Vec<Layer>{let n=self.take();(0..n).map(|_|self.layer()).collect()}
    fn formula(&mut self)->Vec<i64>{let n=self.take();(0..n).map(|_|self.take()).collect()}
    fn boundary(&mut self)->Boundary{let start=self.position;self.take();self.take();self.take();let n=self.take()as usize;self.position+=4*n;let n=self.take()as usize;self.position+=3*n;let n=self.take()as usize;self.position+=6*n;decode_boundary(&self.values[start..self.position])}
    fn queries(&mut self)->(Vec<Point>,Vec<ContainsQuery>){let n=self.take();let points=(0..n).map(|_|Point{x:self.take(),y:self.take(),w:self.take()}).collect();let n=self.take();let contains=(0..n).map(|_|ContainsQuery{a:self.take()as usize,b:self.take()as usize}).collect();(points,contains)}
}
fn topology_tokens(t:&Topology)->Vec<i64>{
    let mut r=vec![200,1,t.halfedges.len()as i64];for h in &t.halfedges{r.extend([h.next as i64,h.left_face as i64]);}
    r.push(t.faces.len()as i64);for f in &t.faces{r.extend([f.mask,f.selected,f.component,f.complement,f.walk_starts.len()as i64]);r.extend(f.walk_starts.iter().map(|&h|h as i64));}
    r.push(t.local_holes.len()as i64);r.extend(t.local_holes.iter().map(|&n|n as i64));r.extend([t.complement_count as i64,t.walks.len()as i64]);
    for w in &t.walks{r.extend([w.component as i64,w.halfedges.len()as i64]);r.extend(w.halfedges.iter().map(|&h|h as i64));}
    r.push(t.incidences.len()as i64);for i in &t.incidences{r.extend([i.component as i64,i.complement as i64]);}
    r.push(t.locations.len()as i64);for q in &t.locations{r.extend([q.classification,q.faces.len()as i64]);r.extend(q.faces.iter().map(|&f|f as i64));r.push(q.components.len()as i64);r.extend(q.components.iter().map(|&c|c as i64));r.push(q.complements.len()as i64);r.extend(q.complements.iter().map(|&g|g as i64));}
    r.push(t.contains.len()as i64);for q in &t.contains{r.extend([q.a as i64,q.b as i64,q.contained]);}r
}
fn feature_run(values:&[i64])->String{
    let mode=values[0];let mut reader=Reader{values:&values[1..],position:0};let mut prefix=Vec::new();
    let mut boundary=if mode==10||mode==13{let layers=reader.layers();let formula=reader.formula();overlay(&layers,&formula)}else{reader.boundary()};
    if boundary.source_count==0{return "-999".to_string();}
    if mode==13{prefix=encode_boundary(&boundary);boundary=decode_boundary(&prefix);}
    if mode==12||mode==13{let layer=reader.layer();let op=reader.take();boundary=compose(&boundary,&layer,op);}
    let(queries,contains)=reader.queries();let encoded=encode_boundary(&boundary);if mode==13{boundary=decode_boundary(&encoded);}
    let topology=analyze(&boundary,&queries,&contains);prefix.extend(encoded);prefix.extend(topology_tokens(&topology));prefix.iter().map(ToString::to_string).collect::<Vec<_>>().join(" ")
}

fn mesh_run(values:&[i64])->String{
    let mut reader=Reader{values:&values[1..],position:0};let kind=reader.take();let mut prefix=Vec::new();
    let mut boundary=if kind==0||kind==2{reader.boundary()}else{let layers=reader.layers();let formula=reader.formula();overlay(&layers,&formula)};
    if kind==3{prefix=encode_boundary(&boundary);boundary=decode_boundary(&prefix);}
    if kind==2||kind==3{let layer=reader.layer();let op=reader.take();boundary=compose(&boundary,&layer,op);}
    let encoded=encode_boundary(&boundary);boundary=decode_boundary(&encoded);let mesh=triangulate(&boundary);
    prefix.extend(encoded);prefix.extend([300,1,mesh.component_count as i64,mesh.triangles.len()as i64]);
    for t in mesh.triangles{prefix.extend([t.component as i64,t.a as i64,t.b as i64,t.c as i64]);}
    prefix.iter().map(ToString::to_string).collect::<Vec<_>>().join(" ")
}

