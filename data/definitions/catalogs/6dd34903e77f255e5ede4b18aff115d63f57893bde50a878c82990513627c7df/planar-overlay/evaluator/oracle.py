"""Independent rational constrained mesh constructor and exhaustive cell validator.

Derived only from public held specifications and old independent Fraction oracle.
No new native/gold source or output is read. Population answers wait for input hold.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import cmp_to_key
from itertools import combinations
from pathlib import Path
import importlib.util,sys

def load(name,filename):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(filename));m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
geo=load('v10_mesh_independent_fraction','legacy_oracle.py')
old=load('v10_mesh_independent_old_behavior','legacy_behavior.py')
Invalid=geo.Invalid

def request(text):
    r=geo.Reader(text)
    if r.take()!=14:raise Invalid('new mode only')
    kind=r.take();initial=None
    if kind in (0,2):b=r.boundary()
    elif kind in (1,3):b=geo.overlay(r.layers(),r.formula())
    else:raise Invalid('source kind')
    if kind in (2,3):
        if kind==3:initial=b
        layer=r.layer();op=r.take();b=geo.compose(b,layer,op)
    r.end();return initial,b

def orientation(a,b,c):return geo.cross(geo.sub(b,a),geo.sub(c,a))
def inside(p,points):return all(orientation(a,b,p)>0 for a,b in zip(points,points[1:]+points[:1]))
def component_at(t,p):
    f=t['root_face'][t['atlas'].locate(p)]
    return t['faces'][f][2]

def triangulate(b):
    vs=b['vertices'];t=geo.topology(b)
    active={v for u,v,lm,rm,ls,rs in b['edges'] if ls or rs}|{u for u,v,lm,rm,ls,rs in b['edges'] if ls or rs}
    edges={tuple(sorted((u,v))) for u,v,lm,rm,ls,rs in b['edges'] if ls or rs}
    for u,v in combinations(sorted(active),2):
        if (u,v) in edges:continue
        a,c=vs[u],vs[v]
        if any(w not in (u,v) and geo.on(p,a,c) for w,p in enumerate(vs)):continue
        if any(any(p not in ({a,c}&{vs[x],vs[y]}) for p in geo.intersections(a,c,vs[x],vs[y])) for x,y in edges):continue
        midpoint=((a[0]+c[0])/2,(a[1]+c[1])/2)
        try:owner=component_at(t,midpoint)
        except Invalid:continue
        if owner>=0:edges.add((u,v))
    edges=sorted(edges);outgoing=defaultdict(list)
    for i,(u,v) in enumerate(edges):outgoing[u].append(2*i);outgoing[v].append(2*i+1)
    def origin(h):return edges[h//2][h%2]
    def target(h):return edges[h//2][1-h%2]
    for u,hs in outgoing.items():hs.sort(key=cmp_to_key(lambda a,c:geo.angle_compare(geo.sub(vs[target(a)],vs[u]),geo.sub(vs[target(c)],vs[u]))))
    nxt=[outgoing[target(h)][(outgoing[target(h)].index(h^1)-1)%len(outgoing[target(h)])] for h in range(2*len(edges))]
    triangles=[]
    for walk in geo.orbits(nxt):
        ids=[origin(h) for h in walk]
        if len(ids)!=3:continue
        points=[vs[v] for v in ids]
        if orientation(*points)<=0:continue
        centroid=tuple(sum(p[i] for p in points)/3 for i in (0,1))
        owner=component_at(t,centroid)
        if owner>=0:triangles.append((owner,*ids))
    return len(t['local_holes']),triangles

def validate_mesh(b,count,triangles):
    """Every open cell in the exact common refinement is covered zero or once."""
    vs=b['vertices'];t=geo.topology(b);issues=[];edges=defaultdict(list);used=set();seen=set()
    if count!=len(t['local_holes']):issues.append('selected component count differs')
    for ci,a,c,d in triangles:
        if not (0<=ci<count) or len({a,c,d})!=3 or any(not 0<=v<len(vs) for v in (a,c,d)):raise Invalid('mesh index/shape')
        points=[vs[a],vs[c],vs[d]]
        if orientation(*points)<=0:raise Invalid('mesh orientation representation')
        key=tuple(sorted((a,c,d)))
        if key in seen:raise Invalid('duplicate mesh triangle')
        seen.add(key);used.update((a,c,d))
        for u,v in ((a,c),(c,d),(d,a)):edges[tuple(sorted((u,v)))].append((ci,u,v))
        centroid=tuple(sum(p[i] for p in points)/3 for i in (0,1))
        try:owner=component_at(t,centroid)
        except Invalid:owner=-1
        if ci!=owner:issues.append('triangle selected component ownership differs')
    active={v for e in b['edges'] if e[4] or e[5] for v in e[:2]}
    if used!=active:issues.append('active vertex usage differs')
    for (u,v),inc in edges.items():
        if len(inc)>2:raise Invalid('mesh edge has >2 incidences')
        if any(w not in (u,v) and geo.on(p,vs[u],vs[v]) for w,p in enumerate(vs)):raise Invalid('mesh edge skips B1 vertex')
        if len(inc)==2 and (inc[0][1:]==inc[1][1:] or inc[0][0]!=inc[1][0]):issues.append('mesh side incidence or component differs')
    for (u,v),(x,y) in combinations(edges,2):
        common={vs[u],vs[v]}&{vs[x],vs[y]}
        if any(p not in common for p in geo.intersections(vs[u],vs[v],vs[x],vs[y])):raise Invalid('crossing or partly overlapping mesh edges')
    constraints={tuple(sorted(e[:2])):e for e in b['edges'] if e[4] or e[5]}
    for key,e in constraints.items():
        incidence=edges.get(key,[])
        if len(incidence)!=e[4]+e[5]:issues.append('atomic constraint incidence differs');continue
        for ci,u,v in incidence:
            if not e[4 if (u,v)==e[:2] else 5]:issues.append('atomic constraint selected side differs')
    for key,inc in edges.items():
        if key not in constraints and len(inc)!=2:issues.append('unconstrained diagonal incidence differs')
    segments=[(vs[u],vs[v]) for u,v in edges]+[(vs[e[0]],vs[e[1]]) for e in b['edges']]
    refined_v,refined_e=geo.split(segments);atlas=geo.Atlas(refined_v,refined_e)
    representatives={}
    for cell,p in atlas.samples.items():representatives.setdefault(atlas.dsu.find(cell),p)
    for p in representatives.values():
        wanted=component_at(t,p)>=0
        actual=sum(inside(p,[vs[a],vs[c],vs[d]]) for ci,a,c,d in triangles)
        if actual!=int(wanted):issues.append('selected open cell coverage/multiplicity differs');break
    return sorted(set(issues))

def encode_mesh(count,triangles):return [300,1,count,len(triangles),*(v for triangle in triangles for v in triangle)]
def answer(text):
    initial,b=request(text);count,triangles=triangulate(b)
    issues=validate_mesh(b,count,triangles)
    if issues:raise Invalid('independent construction failed: '+str(issues))
    return ' '.join(map(str,(geo.encode_b(initial) if initial is not None else [])+geo.encode_b(b)+encode_mesh(count,triangles)))
