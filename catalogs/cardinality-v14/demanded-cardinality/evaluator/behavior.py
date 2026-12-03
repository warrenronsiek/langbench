"""Complete saved mathematical result vectors: bags or demanded CARDINALITY."""
import hashlib
import json
from pathlib import Path

_ELIGIBLE=json.loads(Path(__file__).with_name('eligibility.json').read_text())


def _width(query):
    return _width(query['inputs'][0]) if query['op']=='union' else len(query['select'])


def _canonical(rows):
    return sorted(rows,key=lambda row:tuple((0,0) if x is None else (1,x) for x in row))


def observe(stdin,expected,actual):
    empty=dict(exact_success=False,behavioral_success=False,strict_semantic_failure=False,
               complete_semantic_output=False,nontrivial_feature_success=False)
    if actual is None:return empty
    request=json.loads(stdin);target=json.loads(expected)
    try:value=json.loads(actual)
    except (ValueError,TypeError,RecursionError):return empty
    if not isinstance(value,dict) or set(value)!={'results'}:return empty
    items=value['results'];width=_width(request['query'])
    if not isinstance(items,list) or len(items)!=len(request['databases']):return empty
    normalized=[]
    for result in items:
        if isinstance(result,dict):
            if result!={'error':'CARDINALITY'}:return empty
            normalized.append(result)
            continue
        if not isinstance(result,list):return empty
        for row in result:
            if not isinstance(row,list) or len(row)!=width:return empty
            if any(x is not None and (type(x)is not int or not -(1<<63)<=x<(1<<63)) for x in row):return empty
        normalized.append(_canonical(result))
    good=normalized==target['results']
    eligible=_ELIGIBLE['eligible_stdin_sha256'].get(hashlib.sha256(stdin.encode()).hexdigest(),False)
    return dict(exact_success=value==target,behavioral_success=good,strict_semantic_failure=not good,
                complete_semantic_output=True,nontrivial_feature_success=bool(good and eligible))
