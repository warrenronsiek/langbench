"""Fixed checked-program boundary over the closed pure relational backend."""
import json
import values

class Cardinality(Exception):
    """The checked error relation is nonempty for this database."""


BINARY={'add','sub','mul','eq','ne','lt','le','gt','ge','and','or','is_not_distinct'}
UNARY={'not','is_null'}


def _require(condition,message):
    if not condition:raise ValueError(message)


def validate_plan(plan,schema):
    """Validate the complete checked program and both pure trees before data access."""
    encoded=json.dumps(plan,separators=(',',':'),allow_nan=False)
    _require(len(encoded.encode())<=33554432,'plan byte bound')
    stack=[(plan,'program',0,0)];nodes=0
    def width(node):
        _require(type(node)is dict and type(node.get('width'))is int and node['width']>=0,'plan width')
        return node['width']
    while stack:
        node,category,scope,depth=stack.pop();nodes+=1
        _require(nodes<=100000,'plan node bound');_require(depth<=256,'plan depth bound');_require(type(node)is dict,'plan record')
        def fields(names):_require(set(node)==set(names),'closed '+category+' fields')
        def expression(child,columns):stack.append((child,'expression',columns,depth+1))
        def child_plan(child):stack.append((child,'plan',0,depth+1))
        if category=='program':
            fields(('op','width','values','errors'))
            _require(node.get('op')=='checked' and width(node)>0,'checked program root')
            _require(width(node['values'])==node['width'],'checked values width')
            _require(width(node['errors'])==0,'checked errors width')
            child_plan(node['values']);child_plan(node['errors'])
            continue
        if category=='aggregate':
            fn=node.get('fn');_require(fn in('count_star','count','sum','min','max'),'aggregate function')
            fields(('fn',)if fn=='count_star'else('fn','arg'))
            if fn!='count_star':expression(node['arg'],scope)
            continue
        op=node.get('op')
        if category=='expression':
            if op=='lit':fields(('op','value'));v=node['value'];_require(v is None or type(v)is int and -(1<<63)<=v<(1<<63),'literal value')
            elif op=='col':fields(('op','index'));_require(type(node['index'])is int and 0<=node['index']<scope,'column range')
            elif op in BINARY:
                fields(('op','args'));_require(type(node['args'])is list and len(node['args'])==2,'binary arguments')
                for argument in node['args']:expression(argument,scope)
            elif op in UNARY:fields(('op','arg'));expression(node['arg'],scope)
            elif op=='case':
                fields(('op','when','then','else'))
                for key in('when','then','else'):expression(node[key],scope)
            else:raise ValueError('unsupported target expression')
            continue
        n=width(node)
        if op=='unit':fields(('op','width'));_require(n==0,'unit width')
        elif op=='table':fields(('op','width','name'));_require(node['name']in schema and n==len(schema[node['name']]),'table schema width')
        elif op=='union':
            fields(('op','width','inputs'));_require(type(node['inputs'])is list and len(node['inputs'])>=2,'union inputs')
            for child in node['inputs']:_require(width(child)==n,'union width');child_plan(child)
        elif op in('filter','map','distinct','group'):
            names={'filter':('op','width','input','predicate'),'map':('op','width','input','exprs'),
                'distinct':('op','width','input'),'group':('op','width','input','keys','aggs')}[op]
            fields(names);source=width(node['input']);child_plan(node['input'])
            if op in('filter','distinct'):_require(n==source,'preserved width')
            if op=='filter':expression(node['predicate'],source)
            if op=='map':
                _require(type(node['exprs'])is list and n==len(node['exprs']),'map width')
                for expr in node['exprs']:expression(expr,source)
            if op=='group':
                _require(type(node['keys'])is list and type(node['aggs'])is list and n==len(node['keys'])+len(node['aggs']),'group width')
                for expr in node['keys']:expression(expr,source)
                for aggregate in node['aggs']:stack.append((aggregate,'aggregate',source,depth+1))
        elif op=='join':
            fields(('op','width','kind','left','right','on'));_require(node['kind']in('inner','left'),'join kind')
            _require(n==width(node['left'])+width(node['right']),'join width');child_plan(node['left']);child_plan(node['right']);expression(node['on'],n)
        else:raise ValueError('unsupported target plan')


def evaluate(expr,row):
    op=expr['op']
    if op=='lit':return expr['value']
    if op=='col':return row[expr['index']]
    if op=='case':return evaluate(expr['then']if values.truth(evaluate(expr['when'],row))==1 else expr['else'],row)
    if op in UNARY:return values.unary(op,evaluate(expr['arg'],row))
    return values.binary(op,evaluate(expr['args'][0],row),evaluate(expr['args'][1],row))


def _aggregate(aggregate,rows):
    fn=aggregate['fn']
    if fn=='count_star':return len(rows)
    observed=[value for row in rows if(value:=evaluate(aggregate['arg'],row))is not None]
    if fn=='count':return len(observed)
    if not observed:return None
    if fn=='sum':return sum(observed)
    if fn=='min':return min(observed)
    return max(observed)


def execute(plan,database,schema):
    """Validate both trees; demand errors first, then values for a nonfaulting DB."""
    validate_plan(plan,schema)
    _require(set(database)==set(schema),'database schema names')
    for name,columns in schema.items():
        _require(type(database[name])is list,'table rows')
        for row in database[name]:_require(type(row)is list and len(row)==len(columns)and all(v is None or type(v)is int for v in row),'database row')
    if _execute_pure(plan['errors'],database):raise Cardinality('CARDINALITY')
    return _execute_pure(plan['values'],database)


def _execute_pure(plan,database):
    """Evaluate an already validated pure plan, with no checked child nodes."""
    stack=[(plan,False)];cache={}
    while stack:
        node,ready=stack.pop();identity=id(node)
        if identity in cache:continue
        op=node['op']
        children=node['inputs']if op=='union'else[node['left'],node['right']]if op=='join'else[node['input']]if op in('filter','map','distinct','group')else[]
        if not ready:
            stack.append((node,True));stack.extend((child,False)for child in reversed(children));continue
        sources=[cache[id(child)]for child in children]
        if op=='unit':rows=[()]
        elif op=='table':rows=[tuple(row)for row in database[node['name']]]
        elif op=='union':rows=[row for source in sources for row in source]
        elif op=='map':rows=[tuple(evaluate(expr,row)for expr in node['exprs'])for row in sources[0]]
        elif op=='filter':rows=[row for row in sources[0]if values.truth(evaluate(node['predicate'],row))==1]
        elif op=='distinct':rows=list(dict.fromkeys(sources[0]))
        elif op=='join':
            rows=[];padding=(None,)*node['right']['width']
            for left in sources[0]:
                matches=[left+right for right in sources[1]if values.truth(evaluate(node['on'],left+right))==1]
                rows.extend(matches if matches else[left+padding]if node['kind']=='left'else[])
        else:
            groups={}
            for row in sources[0]:groups.setdefault(tuple(evaluate(expr,row)for expr in node['keys']),[]).append(row)
            if not node['keys']and not groups:groups[()]=[]
            rows=[key+tuple(_aggregate(aggregate,group)for aggregate in node['aggs'])for key,group in groups.items()]
        cache[identity]=rows
    return [list(row)for row in cache[id(plan)]]
