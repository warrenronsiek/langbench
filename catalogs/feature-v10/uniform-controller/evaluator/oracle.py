"""Independent Streett/parity oracle from held public specification.

Full-table enumeration with bitset transitive-closure recurrent-region deletion;
canonical witnesses use a different color-augmented breadth-first walk search.
No native/gold implementation is read, imported or executed. Code prepared while
input-only writers run; population answers must wait for their immutable holds.
"""
from collections import deque
from itertools import product
import importlib.util
from pathlib import Path
import re,sys

def load(name,filename):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(filename))
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
old=load('v10_fair_independent_legacy','legacy_oracle.py')
Game,Controller,bits,graph,reachable,shortest_paths=old.Game,old.Controller,old.bits,old.graph,old.reachable,old.shortest_paths

def decode(line):
    if line.endswith('\n'):line=line[:-1]
    if len(line.encode())>16384 or re.fullmatch(r'[\x20\t\r\-0-9]*',line) is None:raise ValueError('grammar')
    tokens=re.findall(r'[^\x20\t\r]+',line)
    if not tokens or any(len(t)>7 or re.fullmatch(r'-?[0-9]+',t) is None for t in tokens):raise ValueError('token')
    values=list(map(int,tokens));i=0
    if any(not -65535<=v<=65535 for v in values):raise ValueError('tokenbound')
    def take(lo,hi):
        nonlocal i
        if i==len(values):raise ValueError('missing')
        v=values[i];i+=1
        if not lo<=v<=hi:raise ValueError('bound')
        return v
    mode=take(7,8);n=take(0,16);o=take(1,4);initial=take(0,(1<<n)-1)
    bound=take(1,2) if mode==7 else None
    f=take(0,2);obs=[];priorities=[];actions=[]
    for _ in range(n):
        obs.append(take(0,o-1));priorities.append(take(0,5));actions.append((take(0,(1<<n)-1),take(0,(1<<n)-1)))
    assumptions=tuple((take(0,(1<<n)-1),take(0,(1<<n)-1)) for _ in range(f))
    controller=None
    if mode==8:
        k=take(1,2);controller=Controller(k,tuple(take(0,1) for _ in range(k*o)),tuple(take(0,k-1) for _ in range(k*o)))
    if i!=len(values):raise ValueError('extra')
    return mode,Game(o,tuple(obs),tuple(priorities),tuple(actions),initial),assumptions,bound,controller

def product_masks(assumptions,k):
    return tuple((sum(((1<<k)-1)<<(v*k) for v in bits(r)),sum(((1<<k)-1)<<(v*k) for v in bits(g))) for r,g in assumptions)

def recurrent_region(adjacency,allowed,colors,priority=None,priorities=None):
    """A fair recurrent set exists iff a remaining cyclic SCC satisfies all pairs."""
    pending=[allowed]
    while pending:
        mask=pending.pop()
        if not mask:continue
        nodes=list(bits(mask));closure=[row&mask for row in adjacency]
        for pivot in nodes:
            flag=1<<pivot;row=closure[pivot]
            for v in nodes:
                if closure[v]&flag:closure[v]|=row
        remaining=mask
        while remaining:
            v=(remaining&-remaining).bit_length()-1
            component=sum(1<<w for w in bits(remaining) if w==v or (closure[v]&(1<<w) and closure[w]&(1<<v)))
            remaining&=~component
            if not closure[v]&(1<<v):continue
            if priority is not None and not any(priorities[w]==priority for w in bits(component)):continue
            bad=next((r for r,g in colors if component&r and not component&g),None)
            if bad is None:return True
            pending.append(component&~bad)
    return False

def winning(game,assumptions,controller):
    adjacency,priorities,starts=graph(game,controller);seen=reachable(adjacency,starts)
    if any(not adjacency[v] for v in bits(seen)):return False
    colors=product_masks(assumptions,controller.k)
    for priority in (1,3,5):
        allowed=sum(1<<v for v in bits(seen) if priorities[v]<=priority)
        if recurrent_region(adjacency,allowed,colors,priority,priorities):return False
    return True

def fair_walk(adjacency,priorities,anchor,p,assumptions,k):
    """BFS of vertex and exact request/grant occurrence bits, ordered successors."""
    def flags(v):
        concrete=v//k
        return sum((1<<(2*i)) if r>>concrete&1 else 0 for i,(r,g) in enumerate(assumptions))|sum((1<<(2*i+1)) if g>>concrete&1 else 0 for i,(r,g) in enumerate(assumptions))
    def fair(mask):return all(not mask&(1<<(2*i)) or mask&(1<<(2*i+1)) for i in range(len(assumptions)))
    first=(anchor,flags(anchor));paths={first:(anchor,)};queue=deque([first])
    while queue:
        v,mask=queue.popleft();path=paths[(v,mask)]
        for w in bits(adjacency[v]):
            if priorities[w]>p:continue
            newmask=mask|flags(w);key=(w,newmask)
            if w==anchor and fair(newmask):return path+(w,)
            if key not in paths:
                paths[key]=path+(w,);queue.append(key)
    return None

def certificate(game,assumptions,controller):
    adjacency,priorities,starts=graph(game,controller);paths=shortest_paths(adjacency,starts)
    illegal=[path for v,path in paths.items() if not adjacency[v]]
    if illegal:return (0,min(illegal,key=lambda xs:(len(xs),xs)))
    for p in (1,3,5):
        for anchor in sorted(paths):
            if priorities[anchor]!=p:continue
            walk=fair_walk(adjacency,priorities,anchor,p,assumptions,controller.k)
            if walk is not None:
                assert len(walk)<=1024
                return (2,paths[anchor],walk)
    return (1,)

def synthesize(game,assumptions,bound,statistics=None):
    tested=0
    for k in range(1,bound+1):
        width=k*game.o
        for action in product((0,1),repeat=width):
            for update in product(range(k),repeat=width):
                tested+=1;controller=Controller(k,action,update)
                if winning(game,assumptions,controller):
                    if statistics is not None:statistics.update(tables_tested=tested,found=True)
                    return controller
    if statistics is not None:statistics.update(tables_tested=tested,found=False)
    return None

def solve(line,statistics=None):
    try:mode,game,assumptions,bound,controller=decode(line)
    except ValueError:return 'ERROR'
    if mode==7:
        result=synthesize(game,assumptions,bound,statistics)
        return '0' if result is None else ' '.join(map(str,(1,result.k,*result.action,*result.update)))
    cert=certificate(game,assumptions,controller)
    assert (cert[0]==1)==winning(game,assumptions,controller)
    return old.format_certificate(cert,controller.k)
