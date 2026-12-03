"""Accept every conforming mesh; retain canonical-boundary and spelling diagnostics."""
from functools import lru_cache
from pathlib import Path
import hashlib,importlib.util,json,sys
spec=importlib.util.spec_from_file_location('v10_mesh_observation_oracle',Path(__file__).with_name('oracle.py'));oracle=importlib.util.module_from_spec(spec);sys.modules[spec.name]=oracle;spec.loader.exec_module(oracle)
geo,old,Invalid=oracle.geo,oracle.old,oracle.Invalid

@lru_cache(maxsize=256)
def expected_objects(stdin):
    initial,b=oracle.request(stdin)
    return ([initial] if initial is not None else [])+[b]

@lru_cache(maxsize=1)
def eligibility():return json.loads(Path(__file__).with_name('eligibility.json').read_text())['by_stdin_sha256']

def observe(stdin,expected,actual):
    if int(stdin.split()[0])<14:
        result=old.observe(stdin,expected,actual);result['nontrivial_feature_success']=False;return result
    result={'exact_success':False,'behavioral_success':False,'strict_semantic_failure':False,'complete_semantic_output':False,'nontrivial_feature_success':False,'classification':'malformed_or_incomplete_output','issues':[]}
    if actual is None:return {**result,'classification':'missing_output'}
    try:
        truth=expected_objects(stdin);r=old.BoundedReader(actual);boundaries=[r.boundary() for _ in truth];boundary_tokens=r.a[:r.i]
        if [r.take(),r.take()]!=[300,1]:raise Invalid('missing M1')
        count=r.count(1128);n=r.count(648);triangles=[tuple(r.take() for _ in range(4)) for _ in range(n)];r.end()
        strict=[];labels=[]
        for wanted,got in zip(truth,boundaries):
            wc,wt,_=old.canonical_boundary(wanted);gc,gt,_=old.canonical_boundary(got)
            comparison=old.object_compare({'boundary':wc,'topology':wt},{'boundary':gc,'topology':gt})
            strict.extend(comparison['strict']);labels.extend(comparison['label'])
        strict.extend(oracle.validate_mesh(boundaries[-1],count,triangles))
        good=not strict and not labels
        exact=good and boundary_tokens==[v for b in truth for v in geo.encode_b(b)] and actual.strip()==' '.join(map(str,r.a))
        nontrivial=eligibility()[hashlib.sha256(stdin.encode()).hexdigest()]['eligible']
        return {**result,'exact_success':bool(exact),'behavioral_success':bool(good),'strict_semantic_failure':bool(strict),'complete_semantic_output':True,'nontrivial_feature_success':bool(good and nontrivial),'classification':'correct_mesh' if exact else 'equivalent_mesh_representation' if good else 'wrong_complete_mesh_semantics','issues':sorted(set(strict+labels))}
    except (Invalid,old.Invalid,IndexError,KeyError,StopIteration,ZeroDivisionError) as error:
        return {**result,'issues':[str(error)]}
