"""Working uncorrelated relational compiler. Extend lexical subquery lowering."""
import json


def _literal(value):return {'op':'lit','value':value}
def _column(index):return {'op':'col','index':index}
def _binary(op,left,right):return {'op':op,'args':[left,right]}
def _unary(op,arg):return {'op':op,'arg':arg}
def _case(condition,yes,no):return {'op':'case','when':condition,'then':yes,'else':no}
def _columns(width,start=0):return [_column(i)for i in range(start,start+width)]
def _unit():return {'op':'unit','width':0}
def _map(source,exprs):return {'op':'map','width':len(exprs),'input':source,'exprs':exprs}
def _filter(source,predicate):return {'op':'filter','width':source['width'],'input':source,'predicate':predicate}
def _distinct(source):return {'op':'distinct','width':source['width'],'input':source}
def _join(left,right,on=None,kind='inner'):return {'op':'join','width':left['width']+right['width'],'kind':kind,'left':left,'right':right,'on':_literal(1)if on is None else on}
def _group(source,keys,aggs):return {'op':'group','width':len(keys)+len(aggs),'input':source,'keys':keys,'aggs':aggs}
def _union(inputs):return {'op':'union','width':inputs[0]['width'],'inputs':inputs}
def _key(expr):return json.dumps(expr,sort_keys=True,separators=(',',':'))
def _conjunction(expressions):
    result=_literal(1)
    for expression in expressions:result=_binary('and',result,expression)
    return result


def _frame(columns):
    return {'aliases':{alias for alias,_ in columns},'columns':{column:i for i,column in enumerate(columns)}}


def _resolve(reference,local,parents):
    alias=reference['alias'];key=(alias,reference['column'])
    for depth,frame in enumerate((local,*parents)):
        if alias in frame['aliases']:
            if key not in frame['columns']:raise ValueError('column unavailable in its nearest alias scope')
            if depth:
                # The existing compiler handles local and uncorrelated queries.
                # TODO: lower an enclosing-frame dependency into the closed backend.
                raise NotImplementedError('correlated subquery lowering')
            return _column(frame['columns'][key])
    raise ValueError('unknown source alias')


def _ordinary_children(expr):
    op=expr['op']
    if op in('scalar','exists','agg','lit','col'):return []
    if op=='in':return [expr['value']]
    if op=='case':return [expr['when'],expr['then'],expr['else']]
    return expr['args']if 'args'in expr else[expr['arg']]


def _has_subquery(expr):
    return expr['op']in('scalar','exists','in')or any(_has_subquery(child)for child in _ordinary_children(expr))


def _aggregate_expressions(expressions):
    found={}
    def visit(expr):
        if expr['op']=='agg':found.setdefault(_key(expr),expr)
        else:
            for child in _ordinary_children(expr):visit(child)
    for expression in expressions:
        if expression is not None:visit(expression)
    return list(found.values())


def _append_constant_relation(source,factor):
    width=source['width'];joined=_join(source,factor)
    return joined,_column(width)


def _uncorrelated_in(source,value,subquery):
    """Compute one truth value per left-value domain, then restore the input bag."""
    width=source['width'];domain=_distinct(_map(source,[value]))
    marked=_map(subquery,[_column(0),_literal(1)])
    pairs=_join(domain,marked,kind='left')
    present=_unary('not',_unary('is_null',_column(2)))
    equality=_binary('eq',_column(0),_column(1))
    matched=_case(_binary('and',present,equality),_literal(1),_literal(0))
    unknown=_case(_binary('and',present,_unary('is_null',equality)),_literal(1),_literal(0))
    summary=_group(pairs,[_column(0)],[{'fn':'sum','arg':matched},{'fn':'sum','arg':unknown}])
    truth=_case(_binary('gt',_column(1),_literal(0)),_literal(1),
        _case(_binary('gt',_column(2),_literal(0)),_literal(None),_literal(0)))
    factor=_map(summary,[_column(0),truth])
    joined=_join(source,factor,_binary('is_not_distinct',value,_column(width)))
    return _map(joined,[*_columns(width),_column(width+1)]),_column(width)


def _expression(expr,source,frame,parents,schema,aggregates=None):
    op=expr['op']
    if op=='lit':return source,_literal(expr['value'])
    if op=='col':return source,_resolve(expr,frame,parents)
    if op=='agg':
        if aggregates is None or _key(expr)not in aggregates:raise ValueError('aggregate outside its grouped level')
        return source,_column(aggregates[_key(expr)])
    if op in('scalar','exists','in'):
        if op=='in':source,value=_expression(expr['value'],source,frame,parents,schema,aggregates)
        subquery=_query(expr['query'],schema,(frame,*parents))
        if op=='in':return _uncorrelated_in(source,value,subquery)
        if op=='exists':
            count=_group(subquery,[],[{'fn':'count_star'}]);factor=_map(count,[_binary('gt',_column(0),_literal(0))])
        else:
            if subquery['width']!=1:raise ValueError('scalar subquery width')
            factor=_join(_unit(),subquery,kind='left')
        return _append_constant_relation(source,factor)
    if op=='case':
        source,condition=_expression(expr['when'],source,frame,parents,schema,aggregates)
        source,yes=_expression(expr['then'],source,frame,parents,schema,aggregates)
        source,no=_expression(expr['else'],source,frame,parents,schema,aggregates)
        return source,_case(condition,yes,no)
    if 'args'in expr:
        source,left=_expression(expr['args'][0],source,frame,parents,schema,aggregates)
        source,right=_expression(expr['args'][1],source,frame,parents,schema,aggregates)
        return source,_binary(op,left,right)
    source,arg=_expression(expr['arg'],source,frame,parents,schema,aggregates)
    return source,_unary(op,arg)


def _from(tree,schema,parents):
    op=tree['op']
    if op=='unit':return _unit(),[]
    if op=='table':
        name,alias=tree['table'],tree['alias'];columns=schema[name]
        return {'op':'table','width':len(columns),'name':name},[(alias,column)for column in columns]
    left,left_columns=_from(tree['left'],schema,parents);right,right_columns=_from(tree['right'],schema,parents)
    columns=left_columns+right_columns;frame=_frame(columns);pairs=_join(left,right)
    expanded,predicate=_expression(tree['on'],pairs,frame,parents,schema)
    if not _has_subquery(tree['on']):return _join(left,right,predicate,tree['kind']),columns
    matched=_map(_filter(expanded,predicate),_columns(len(columns)))
    if tree['kind']=='inner':return matched,columns
    # A NULL-padded unmatched row is added once per original left occurrence.
    # Distinct matching left values detect existence without multiplying bags.
    seen=_map(_distinct(_map(matched,_columns(left['width']))),[*_columns(left['width']),_literal(1)])
    equality=_conjunction(_binary('is_not_distinct',_column(i),_column(left['width']+i))for i in range(left['width']))
    candidates=_join(left,seen,equality,'left')
    unmatched=_filter(candidates,_unary('is_null',_column(2*left['width'])))
    padding=_map(unmatched,[*_columns(left['width']),*[_literal(None)for _ in range(right['width'])]])
    return _union([matched,padding]),columns


def _query(query,schema,parents=()):
    if query['op']=='union':return _union([_query(arm,schema,parents)for arm in query['inputs']])
    source,columns=_from(query['from'],schema,parents);frame=_frame(columns)
    if query['where']is not None:
        source,predicate=_expression(query['where'],source,frame,parents,schema);source=_filter(source,predicate)
    aggregate_columns=None
    if query['group_by']is not None:
        keys=[_resolve(key,frame,parents)for key in query['group_by']]
        originals=_aggregate_expressions([query['having'],*query['select']]);lowered=[]
        for aggregate in originals:
            if aggregate['fn']=='count_star':lowered.append({'fn':'count_star'})
            else:
                source,argument=_expression(aggregate['arg'],source,frame,parents,schema)
                lowered.append({'fn':aggregate['fn'],'arg':argument})
        source=_group(source,keys,lowered)
        frame={'aliases':frame['aliases'],'columns':{(key['alias'],key['column']):i for i,key in enumerate(query['group_by'])}}
        aggregate_columns={_key(aggregate):len(keys)+i for i,aggregate in enumerate(originals)}
        if query['having']is not None:
            source,predicate=_expression(query['having'],source,frame,parents,schema,aggregate_columns);source=_filter(source,predicate)
    elif query['having']is not None:raise ValueError('HAVING requires a grouped query')
    outputs=[]
    for expression in query['select']:
        source,value=_expression(expression,source,frame,parents,schema,aggregate_columns);outputs.append(value)
    source=_map(source,outputs)
    return _distinct(source)if query['distinct']else source


def compile_query(request):
    """Compile without database rows; returned plan data owns its complete tree."""
    return _query(request['query'],request['schema'])
