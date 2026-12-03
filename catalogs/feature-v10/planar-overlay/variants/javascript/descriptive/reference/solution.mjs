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

function _direction(a,b) { return [b.x*a.w-a.x*b.w,b.y*a.w-a.y*b.w]; }
function _probeOrientation(a,b,probe) {
  const [p,dx,dy]=probe, constant=orientation(a,b,p);
  if (constant) return constant;
  const [ex,ey]=_direction(a,b); return sign(ex*dy-ey*dx);
}
function _probeY(a,probe) {
  const [p,,dy]=probe, constant=sign(a.y*p.w-p.y*a.w);
  return constant || -sign(dy);
}
function _winding(edges,probe) {
  let count=0;
  for (const [a,b] of edges) {
    const ay=_probeY(a,probe), by=_probeY(b,probe);
    if (ay<=0 && by>0 && _probeOrientation(a,b,probe)>0) count++;
    else if (by<=0 && ay>0 && _probeOrientation(a,b,probe)<0) count--;
  }
  return count;
}
function _ringEdges(ring) { return ring.map((p,i)=>[p,ring[(i+1)%ring.length]]); }
function _layerContains(layer,probe) {
  let parity=0; for (const ring of layer) parity^=Number(_winding(_ringEdges(ring),probe)!==0); return parity;
}
function _boolean(a,b,op) {
  if (op===3) return Boolean(a||b);
  if (op===4) return Boolean(a&&b);
  if (op===5) return Boolean(a&&!b);
  return Boolean(a)!==Boolean(b);
}
function _formulaValue(tokens,mask) {
  const stack=[];
  for (const token of tokens) {
    if (token<3) stack.push(Boolean(mask & (1<<token)));
    else { const b=stack.pop(),a=stack.pop(); stack.push(_boolean(a,b,token)); }
  }
  return Number(stack[0]);
}
function _sourceSegments(layers) {
  return layers.flatMap(layer=>layer.flatMap(ring=>_ringEdges(ring).map(([a,b])=>new SourceSegment(a,b))));
}
function _geometry(segments) {
  const points=new Map(), key=p=>`${p.x},${p.y},${p.w}`;
  for (const segment of segments) for (const p of [segment.a,segment.b]) points.set(key(p),new Point(p.x,p.y,p.w));
  for (let i=0;i<segments.length;i++) for (let j=0;j<i;j++) {
    const s=segments[i],t=segments[j];
    for (const p of segmentIntersection(s.a,s.b,t.a,t.b)) points.set(key(p),p);
  }
  const vertices=[...points.values()].sort(comparePoints), pieces=new Map();
  for (const segment of segments) {
    let a=segment.a,b=segment.b;
    if (comparePoints(a,b)>0) [a,b]=[b,a];
    const line=supportLine(a.x,a.y,b.x,b.y),cut=[];
    vertices.forEach((p,i)=>{if (lineSide(line,p)===0&&comparePoints(a,p)<=0&&comparePoints(p,b)<=0) cut.push(i);});
    for (let i=1;i<cut.length;i++) {
      const u=cut[i-1],v=cut[i]; pieces.set(`${u},${v}`,new BoundaryEdge(u,v,0,0,0,0));
    }
  }
  return [vertices,[...pieces.values()].sort((a,b)=>a.u-b.u||a.v-b.v)];
}
function _cycles(successor,domain) {
  const unseen=new Set(domain),result=[];
  while (unseen.size) {
    let h=Math.min(...unseen); const cycle=[];
    while (unseen.has(h)) { unseen.delete(h);cycle.push(h);h=successor[h]; }
    result.push(cycle);
  }
  return result.sort((a,b)=>a[0]-b[0]);
}
class _Embedding {
  constructor(vertices,edges) {
    this.vertices=vertices;this.edges=edges;
    this.out=vertices.map(()=>[]);this.origin=[];this.target=[];
    edges.forEach((e,i)=>{this.origin.push(e.u,e.v);this.target.push(e.v,e.u);this.out[e.u].push(2*i);this.out[e.v].push(2*i+1);});
    const directions=this.origin.map((a,h)=>_direction(vertices[a],vertices[this.target[h]]));
    this.position=this.origin.map(()=>0);
    for (const outgoing of this.out) {
      outgoing.sort((a,b)=>compareDirections(...directions[a],...directions[b]));
      outgoing.forEach((h,i)=>this.position[h]=i);
    }
    this.next=this.target.map((b,h)=>{const outgoing=this.out[b];return outgoing[(this.position[h^1]+outgoing.length-1)%outgoing.length];});
    this.walks=_cycles(this.next,this.next.keys());
    this.walk_edges=this.walks.map(walk=>walk.map(h=>[vertices[this.origin[h]],vertices[this.target[h]]]));
    this.probes=this.walks.map(walk=>{
      const h=walk[0],a=vertices[this.origin[h]],b=vertices[this.target[h]],[dx,dy]=directions[h];
      return [midpoint(a,b),-dy,dx];
    });
    const signatures=this.probes.map(p=>this.signature(p)),zero=this.walks.map(()=>0).join(','),groups=new Map();
    signatures.forEach((s,i)=>{if (!groups.has(s)) groups.set(s,[]);groups.get(s).push(i);});
    if (!groups.size) groups.set(zero,[]);
    const minimum=s=>groups.get(s).length ? this.walks[groups.get(s)[0]][0] : -1;
    const ordered=[...groups.keys()].sort((a,b)=>Number(a!==zero)-Number(b!==zero)||minimum(a)-minimum(b));
    this.signature_face=new Map(ordered.map((s,i)=>[s,i]));
    this.face_walks=ordered.map(s=>groups.get(s).map(w=>this.walks[w][0]));
    this.face_probes=ordered.map(s=>groups.get(s).length?this.probes[groups.get(s)[0]]:null);
    this.face=this.next.map(()=>0);
    this.walks.forEach((walk,i)=>{for (const h of walk) this.face[h]=this.signature_face.get(signatures[i]);});
  }
  signature(probe) { return this.walk_edges.map(edges=>_winding(edges,probe)).join(','); }
  incidentFaces(point) {
    const unique=values=>[...new Set(values)].sort((a,b)=>a-b);
    for (let v=0;v<this.vertices.length;v++) if (equalPoints(this.vertices[v],point)) return unique(this.out[v].map(h=>this.face[h]));
    for (let e=0;e<this.edges.length;e++) {
      const edge=this.edges[e],a=this.vertices[edge.u],b=this.vertices[edge.v];
      if (orientation(a,b,point)===0&&comparePoints(a,point)<=0&&comparePoints(point,b)<=0) return unique([this.face[2*e],this.face[2*e+1]]);
    }
    return [this.signature_face.get(this.signature([point,0,0]))];
  }
}
function _materialize(segments,k,labelFace) {
  const [vertices,edges]=_geometry(segments),graph=new _Embedding(vertices,edges);
  const labels=[[0,0],...graph.face_probes.slice(1).map(labelFace)];
  edges.forEach((edge,e)=>{
    [edge.left_mask,edge.left_selected]=labels[graph.face[2*e]];
    [edge.right_mask,edge.right_selected]=labels[graph.face[2*e+1]];
  });
  const registry=segments.map(s=>new SourceSegment(new Point(s.a.x,s.a.y,1),new Point(s.b.x,s.b.y,1)));
  return new Boundary(k,registry,vertices,edges);
}
export function overlay(layers,formula) {
  return _materialize(_sourceSegments(layers),layers.length,probe=>{
    const mask=layers.reduce((mask,layer,i)=>mask+(_layerContains(layer,probe)<<i),0);
    return [mask,_formulaValue(formula,mask)];
  });
}
export function compose(boundary,layer,op) {
  const active=[];
  for (const edge of boundary.edges) if (edge.left_selected!==edge.right_selected) {
    const a=boundary.vertices[edge.u],b=boundary.vertices[edge.v];active.push(edge.left_selected?[a,b]:[b,a]);
  }
  return _materialize([...boundary.segments,..._sourceSegments([layer])],2,probe=>{
    const a=Number(_winding(active,probe)!==0),b=_layerContains(layer,probe);
    return [a+2*b,Number(_boolean(a,b,op))];
  });
}
class _UnionFind {
  constructor(count) {this.parent=Array.from({length:count},(_,i)=>i);}
  find(a) {while(this.parent[a]!==a){this.parent[a]=this.parent[this.parent[a]];a=this.parent[a];}return a;}
  join(a,b) {this.parent[this.find(b)]=this.find(a);}
}
export function analyze(boundary,queries,contains_queries) {
  const graph=new _Embedding(boundary.vertices,boundary.edges),count=graph.face_walks.length;
  const masks=Array(count).fill(0),selected=Array(count).fill(0);
  graph.face.forEach((f,h)=>{const e=boundary.edges[Math.floor(h/2)];masks[f]=h%2?e.right_mask:e.left_mask;selected[f]=h%2?e.right_selected:e.left_selected;});
  const union=new _UnionFind(count);
  boundary.edges.forEach((_,e)=>{const a=graph.face[2*e],b=graph.face[2*e+1];if(selected[a]===selected[b])union.join(a,b);});
  const selectedGroups=new Map(),freeGroups=new Map();
  for(let f=0;f<count;f++) {const groups=selected[f]?selectedGroups:freeGroups,root=union.find(f);if(!groups.has(root))groups.set(root,[]);groups.get(root).push(f);}
  const components=[...selectedGroups.values()].sort((a,b)=>a[0]-b[0]),complements=[...freeGroups.values()].sort((a,b)=>a[0]-b[0]);
  const componentOf=Array(count).fill(-1),complementOf=Array(count).fill(-1);
  components.forEach((faces,c)=>faces.forEach(f=>componentOf[f]=c));complements.forEach((faces,c)=>faces.forEach(f=>complementOf[f]=c));
  const local_holes=[],enclosure=[];
  for(let c=0;c<components.length;c++) {
    const free=new _UnionFind(count);
    boundary.edges.forEach((_,e)=>{const a=graph.face[2*e],b=graph.face[2*e+1];if(componentOf[a]!==c&&componentOf[b]!==c)free.join(a,b);});
    const roots=new Set();for(let f=0;f<count;f++)if(componentOf[f]!==c)roots.add(free.find(f));
    local_holes.push(roots.size-1);
    enclosure.push(components.map((faces,d)=>Number(d!==c&&free.find(faces[0])!==free.find(0))));
  }
  const active=new Set(),incidence=new Set();
  boundary.edges.forEach((edge,e)=>{if(edge.left_selected!==edge.right_selected){const h=edge.left_selected?2*e:2*e+1;active.add(h);incidence.add(`${componentOf[graph.face[h]]},${complementOf[graph.face[h^1]]}`);}});
  const boundaryNext=[];
  for(const h of active){const outgoing=graph.out[graph.target[h]],position=graph.position[h^1];for(let offset=1;offset<=outgoing.length;offset++){const candidate=outgoing[(position-offset+outgoing.length)%outgoing.length];if(active.has(candidate)){boundaryNext[h]=candidate;break;}}}
  const walks=_cycles(boundaryNext,active).map(cycle=>new BoundaryWalk(componentOf[graph.face[cycle[0]]],cycle));
  const unique=values=>[...new Set(values)].sort((a,b)=>a-b);
  const locations=queries.map(point=>{const faces=graph.incidentFaces(point),cs=unique(faces.filter(f=>selected[f]).map(f=>componentOf[f])),gs=unique(faces.filter(f=>!selected[f]).map(f=>complementOf[f]));return new Location(cs.length&&gs.length?0:cs.length?1:-1,faces,cs,gs);});
  const incidences=[...incidence].map(s=>s.split(',').map(Number)).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).map(([c,g])=>new Incidence(c,g));
  return new Topology(graph.next.map((n,h)=>new Halfedge(n,graph.face[h])),graph.face_walks.map((ws,f)=>new Face(masks[f],selected[f],componentOf[f],complementOf[f],ws)),local_holes,complements.length,walks,incidences,locations,contains_queries.map(q=>new ContainsAnswer(q.a,q.b,enclosure[q.a][q.b])));
}
export function encodeBoundary(boundary) {
  const result=[100,1,boundary.source_count,boundary.segments.length];
  for(const s of boundary.segments)result.push(s.a.x,s.a.y,s.b.x,s.b.y);
  result.push(boundary.vertices.length);for(const p of boundary.vertices)result.push(p.x,p.y,p.w);
  result.push(boundary.edges.length);for(const e of boundary.edges)result.push(e.u,e.v,e.left_mask,e.right_mask,e.left_selected,e.right_selected);
  return result;
}
export function decodeBoundary(values) {
  let i=0;const take=()=>values[i++];take();take();const k=take(),m=take(),segments=[];
  for(let j=0;j<m;j++)segments.push(new SourceSegment(new Point(take(),take(),1),new Point(take(),take(),1)));
  const n=take(),vertices=[];for(let j=0;j<n;j++)vertices.push(new Point(take(),take(),take()));
  const count=take(),edges=[];for(let j=0;j<count;j++)edges.push(new BoundaryEdge(take(),take(),take(),take(),take(),take()));
  return new Boundary(k,segments,vertices,edges);
}

// Constrained mesh extension; preceding public baseline functions are retained.
export class Triangle {
  constructor(component, a, b, c) { Object.assign(this, {component, a, b, c}); }
}
export class Mesh {
  constructor(component_count, triangles) { Object.assign(this, {component_count, triangles}); }
}
export function triangulate(boundary) {
  const vertices = boundary.vertices, n = vertices.length;
  const topology = analyze(boundary, [], []), rim = [], active = new Set();
  const edges = new Map(), constraints = new Map(), key = (u,v) => u*n+v;
  for (let i=0; i<boundary.edges.length; i++) {
    const e=boundary.edges[i]; constraints.set(key(e.u,e.v), i);
    if (e.left_selected || e.right_selected) {
      edges.set(key(e.u,e.v),[e.u,e.v]); active.add(e.u); active.add(e.v);
    }
    if (e.left_selected !== e.right_selected) {
      const a=vertices[e.u],b=vertices[e.v]; rim.push(e.left_selected?[a,b]:[b,a]);
    }
  }
  const ids=[...active].sort((a,b)=>a-b);
  for (const u of ids) for (const v of ids) {
    if (u>=v || edges.has(key(u,v))) continue;
    const a=vertices[u],b=vertices[v]; let blocked=false;
    for (let w=u+1;w<v;w++) if (orientation(a,b,vertices[w])===0) {blocked=true;break;}
    if (blocked) continue;
    for (const [x,y] of edges.values()) {
      if (x===u || x===v || y===u || y===v) continue;
      const c=vertices[x],d=vertices[y];
      if (orientation(a,b,c)*orientation(a,b,d)<0 && orientation(c,d,a)*orientation(c,d,b)<0) {blocked=true;break;}
    }
    if (!blocked && _winding(rim,[midpoint(a,b),0,0])!==0) edges.set(key(u,v),[u,v]);
  }
  const outgoing=Array.from({length:n},()=>[]), position=new Map();
  for (const [u,v] of edges.values()) {outgoing[u].push(v);outgoing[v].push(u);}
  for (const u of ids) {
    outgoing[u].sort((v,w)=>compareDirections(..._direction(vertices[u],vertices[v]),..._direction(vertices[u],vertices[w])));
    outgoing[u].forEach((v,i)=>position.set(key(u,v),i));
  }
  const seen=new Set(),faces=[];
  for (let u=0;u<n;u++) for (const v of outgoing[u]) {
    if (seen.has(key(u,v))) continue;
    const walk=[];let a=u,b=v;
    while (!seen.has(key(a,b))) {
      seen.add(key(a,b));walk.push(a);
      const next=outgoing[b][(position.get(key(b,a))+outgoing[b].length-1)%outgoing[b].length];
      a=b;b=next;
    }
    if (walk.length!==3) continue;
    const [p,q,r]=walk.map(i=>vertices[i]); if (orientation(p,q,r)<=0) continue;
    const [dx,dy]=_direction(p,q);
    if (_winding(rim,[midpoint(p,q),-dy,dx])!==0) faces.push(walk);
  }
  const parent=faces.map((_,i)=>i),find=i=>{
    while(parent[i]!==i){parent[i]=parent[parent[i]];i=parent[i];}return i;
  };
  const incidence=new Map(),seeds=[];
  faces.forEach((face,t)=>{
    for(let i=0;i<3;i++){
      const u=face[i],v=face[(i+1)%3],k=key(Math.min(u,v),Math.max(u,v));
      if(incidence.has(k))parent[find(t)]=find(incidence.get(k));else incidence.set(k,t);
      if(constraints.has(k)){
        const h=2*constraints.get(k)+(u>v?1:0),component=topology.faces[topology.halfedges[h].left_face].component;
        if(component<0)throw Error('selected triangle on an unselected constraint side');
        seeds.push([t,component]);
      }
    }
  });
  const components=new Map();
  for(const [t,c] of seeds){const r=find(t);if(components.has(r)&&components.get(r)!==c)throw Error('inconsistent owner');components.set(r,c);}
  return new Mesh(topology.local_holes.length,faces.map((face,t)=>{
    const root=find(t);if(!components.has(root))throw Error('unseeded selected component');
    return new Triangle(components.get(root),...face);
  }));
}
