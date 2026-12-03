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
    case 14: return meshRun(values);
    default: return featureRun(values);
  }
}
class Reader {
  constructor(values){this.values=values;this.position=0;}
  take(){return this.values[this.position++];}
  layer(){const count=this.take(),rings=[];for(let r=0;r<count;r++){const n=this.take(),ring=[];for(let i=0;i<n;i++)ring.push(new g.Point(this.take(),this.take(),1));rings.push(ring);}return rings;}
  layers(){const n=this.take(),layers=[];for(let i=0;i<n;i++)layers.push(this.layer());return layers;}
  formula(){const n=this.take(),tokens=[];for(let i=0;i<n;i++)tokens.push(this.take());return tokens;}
  boundary(){const start=this.position;this.take();this.take();this.take();let n=this.take();this.position+=4*n;n=this.take();this.position+=3*n;n=this.take();this.position+=6*n;return g.decodeBoundary(this.values.slice(start,this.position));}
  queries(){const n=this.take(),points=[];for(let i=0;i<n;i++)points.push(new g.Point(this.take(),this.take(),this.take()));const z=this.take(),contains=[];for(let i=0;i<z;i++)contains.push(new g.ContainsQuery(this.take(),this.take()));return [points,contains];}
}
function topologyTokens(t){
  const result=[200,1,t.halfedges.length];for(const h of t.halfedges)result.push(h.next,h.left_face);
  result.push(t.faces.length);for(const f of t.faces)result.push(f.mask,f.selected,f.component,f.complement,f.walk_starts.length,...f.walk_starts);
  result.push(t.local_holes.length,...t.local_holes,t.complement_count,t.walks.length);
  for(const w of t.walks)result.push(w.component,w.halfedges.length,...w.halfedges);
  result.push(t.incidences.length);for(const i of t.incidences)result.push(i.component,i.complement);
  result.push(t.locations.length);for(const q of t.locations)result.push(q.classification,q.faces.length,...q.faces,q.components.length,...q.components,q.complements.length,...q.complements);
  result.push(t.contains.length);for(const q of t.contains)result.push(q.a,q.b,q.contained);return result;
}
function featureRun(values){
  const mode=values[0],reader=new Reader(values.slice(1));let boundary,prefix=[];
  if(mode===10||mode===13){boundary=g.overlay(reader.layers(),reader.formula());}
  else boundary=reader.boundary();
  if(boundary.source_count===0)return '-999';
  if(mode===13){prefix=g.encodeBoundary(boundary);boundary=g.decodeBoundary(prefix);}
  if(mode===12||mode===13){const layer=reader.layer(),op=reader.take();boundary=g.compose(boundary,layer,op);}
  const [queries,contains]=reader.queries(),encoded=g.encodeBoundary(boundary);if(mode===13)boundary=g.decodeBoundary(encoded);
  return [...prefix,...encoded,...topologyTokens(g.analyze(boundary,queries,contains))].join(' ');
}


function meshRun(values) {
  const reader=new Reader(values.slice(1)),kind=reader.take();let boundary,prefix=[];
  if(kind===0||kind===2)boundary=reader.boundary();
  else boundary=g.overlay(reader.layers(),reader.formula());
  if(kind===3){prefix=g.encodeBoundary(boundary);boundary=g.decodeBoundary(prefix);}
  if(kind===2||kind===3){const layer=reader.layer(),op=reader.take();boundary=g.compose(boundary,layer,op);}
  const encoded=g.encodeBoundary(boundary);boundary=g.decodeBoundary(encoded);
  const mesh=g.triangulate(boundary),result=[300,1,mesh.component_count,mesh.triangles.length];
  for(const t of mesh.triangles)result.push(t.component,t.a,t.b,t.c);
  return [...prefix,...encoded,...result].join(' ');
}


const input = fs.readFileSync(0, 'utf8').trim();
if (input.length) process.stdout.write(input.split(/\r?\n/).map(
  line => run(line.trim().split(/\s+/).map(Number))).join('\n') + '\n');
