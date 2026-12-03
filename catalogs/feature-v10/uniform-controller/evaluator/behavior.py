"""Complete bounded semantic answers; independent fixed eligibility set."""
from pathlib import Path
import hashlib,importlib.util,json,sys

def load(name,filename):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(filename))
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
oracle=load('v10_fair_observer_oracle','oracle.py')
legacy=load('v10_fair_observer_legacy','legacy_behavior.py')
Fields=legacy.Fields

def eligible(stdin):
    path=Path(__file__).with_name('eligibility.json')
    values=json.loads(path.read_text())['by_stdin_sha256']
    return values[hashlib.sha256(stdin.encode()).hexdigest()]['eligible']

def certificate_claim(fields,game,assumptions,controller):
    kind=fields.take(0,2)
    if kind==1:
        fields.done();return oracle.winning(game,assumptions,controller)
    adjacency,priorities,starts=oracle.graph(game,controller);size=len(adjacency)
    def path(cap):
        length=fields.take(1,cap)
        return tuple(fields.take(0,len(game.actions)-1)*controller.k+fields.take(0,controller.k-1) for _ in range(length))
    prefix=path(size);walk=path(1024) if kind==2 else None;fields.done()
    if len(set(prefix))!=len(prefix):raise ValueError('repeated prefix representation')
    if kind==2 and (len(walk)<2 or walk[0]!=walk[-1] or prefix[-1]!=walk[0]):raise ValueError('nonclosed or disconnected walk representation')
    legal=bool(starts&(1<<prefix[0])) and all(adjacency[a]&(1<<b) for a,b in zip(prefix,prefix[1:]))
    if not legal:return False
    if kind==0:return not adjacency[prefix[-1]]
    if any(not adjacency[a]&(1<<b) for a,b in zip(walk,walk[1:])):return False
    # Use set union, not arithmetic multiplicity, across two memory states.
    concrete=0
    for v in walk:concrete|=1<<(v//controller.k)
    return max(priorities[v] for v in walk)%2==1 and all(not concrete&r or concrete&g for r,g in assumptions)

def observe(stdin,expected,actual):
    mode=int(stdin.split()[0])
    if mode<7:
        result=legacy.observe(stdin,expected,actual);result['nontrivial_feature_success']=False;return result
    result={'exact_success':False,'behavioral_success':False,'strict_semantic_failure':False,'complete_semantic_output':False,'nontrivial_feature_success':False,'classification':'malformed_or_incomplete_output'}
    if actual is None:return {**result,'classification':'missing_output'}
    try:
        mode,game,assumptions,bound,controller=oracle.decode(stdin)
    except ValueError:
        good=actual.strip()==expected.strip()=='ERROR'
        return {**result,'exact_success':good,'behavioral_success':good,'complete_semantic_output':good,'classification':'validation_correct' if good else 'validation_mismatch'}
    if actual.strip()=='ERROR':return {**result,'classification':'unsupported_endpoint_or_validation_error'}
    try:
        fields=Fields(actual)
        if mode==7:
            tag=fields.take(0,1)
            if tag==0:
                fields.done();good=expected.strip()=='0'
            else:
                k=fields.take(1,bound);controller=oracle.Controller(k,tuple(fields.take(0,1) for _ in range(k*game.o)),tuple(fields.take(0,k-1) for _ in range(k*game.o)));fields.done()
                good=oracle.winning(game,assumptions,controller)
        else:good=certificate_claim(fields,game,assumptions,controller)
        exact=good and actual.strip()==expected.strip()
        return {**result,'exact_success':exact,'behavioral_success':bool(good),'strict_semantic_failure':not good,'complete_semantic_output':True,'nontrivial_feature_success':bool(good and eligible(stdin)),'classification':'exact_correct' if exact else 'behaviorally_equivalent' if good else 'semantic_mismatch'}
    except (ValueError,IndexError,TypeError,OverflowError):return result
