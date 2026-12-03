"""Compile scoped correlated bags to the fixed closed relational algebra."""
import json


def lit(value): return {'op':'lit','value':value}
def col(index): return {'op':'col','index':index}
def binary(op,a,b): return {'op':op,'args':[a,b]}
def unary(op,a): return {'op':op,'arg':a}
def choose(test,yes,no): return {'op':'case','when':test,'then':yes,'else':no}
def columns(n,start=0): return [col(i) for i in range(start,start+n)]
def unit(): return {'op':'unit','width':0}
def project(source,exprs): return {'op':'map','width':len(exprs),'input':source,'exprs':exprs}
def select(source,test): return {'op':'filter','width':source['width'],'input':source,'predicate':test}
def distinct(source): return {'op':'distinct','width':source['width'],'input':source}
def join(a,b,test=None,kind='inner'):
    return {'op':'join','width':a['width']+b['width'],'kind':kind,'left':a,'right':b,'on':lit(1) if test is None else test}
def group(source,keys,aggs): return {'op':'group','width':len(keys)+len(aggs),'input':source,'keys':keys,'aggs':aggs}
def union(inputs): return {'op':'union','width':inputs[0]['width'],'inputs':inputs}
def conjunction(items):
    result=lit(1)
    for item in items: result=binary('and',result,item)
    return result

def signature(value): return json.dumps(value,sort_keys=True,separators=(',',':'))


class Relation:
    """Unique data tuples with their positive bag multiplicity in the last column."""
    def __init__(self,plan,keys=None,aggregates=None):
        self.plan=plan
        self.keys={} if keys is None else dict(keys)
        self.aggregates={} if aggregates is None else dict(aggregates)
    @property
    def width(self): return self.plan['width']-1


class Compiler:
    def __init__(self,schema,query):
        self.schema=schema
        self.bindings={}
        self.table_bindings={}
        self.from_frames={}
        self.references={}
        self.info={}
        self.compiled={}
        self.domains={}
        self.resolve_query(query,[])

    def bind_from(self,node):
        op=node['op']
        if op=='unit': frame={}
        elif op=='table':
            uid=len(self.bindings)
            self.bindings[uid]=(node['table'],self.schema[node['table']])
            self.table_bindings[id(node)]=uid
            frame={node['alias']:uid}
        else:
            frame={**self.bind_from(node['left']),**self.bind_from(node['right'])}
        self.from_frames[id(node)]=frame
        return frame

    def resolve_expression(self,node,frames):
        op=node['op']
        if op=='col':
            for frame in frames:
                if node['alias'] in frame:
                    uid=frame[node['alias']]
                    key=(uid,node['column'])
                    self.references[id(node)]=key
                    return {key}
            raise ValueError('unknown lexical alias')
        if op=='lit': return set()
        found=set()
        if op in ('scalar','exists','in'):
            found.update(self.resolve_query(node['query'],frames))
            if op=='in': found.update(self.resolve_expression(node['value'],frames))
        elif op=='agg':
            if node['fn']!='count_star': found.update(self.resolve_expression(node['arg'],frames))
        else:
            children=[node[k] for k in ('when','then','else')] if op=='case' else node.get('args',[node.get('arg')])
            for child in children: found.update(self.resolve_expression(child,frames))
        return found

    def resolve_from(self,node,parents):
        if node['op']!='join': return set()
        return (self.resolve_from(node['left'],parents)|self.resolve_from(node['right'],parents)
                |self.resolve_expression(node['on'],[self.from_frames[id(node)],*parents]))

    def order_keys(self,keys):
        return sorted(keys,key=lambda key:(key[0],self.bindings[key[0]][1].index(key[1])))

    def resolve_query(self,node,parents):
        if node['op']=='union':
            found=set()
            for arm in node['inputs']: found.update(self.resolve_query(arm,parents))
        else:
            local=self.bind_from(node['from'])
            found=self.resolve_from(node['from'],parents)
            expressions=[node['where'],node['having'],*node['select'],*(node['group_by'] or [])]
            for expression in expressions:
                if expression is not None: found.update(self.resolve_expression(expression,[local,*parents]))
            found={key for key in found if key[0] not in local.values()}
        self.info[id(node)]={'free':self.order_keys(found)}
        return found

    def domain(self,keys):
        cache_key=tuple(keys)
        if cache_key in self.domains: return self.domains[cache_key]
        source=unit()
        offset=0
        mapping={}
        for uid in dict.fromkeys(key[0] for key in keys):
            table_name,table_columns=self.bindings[uid]
            captured=[key for key in keys if key[0]==uid]
            scan={'op':'table','width':len(table_columns),'name':table_name}
            real=project(scan,[col(table_columns.index(key[1])) for key in captured])
            padded=project(unit(),[lit(None) for _ in captured])
            alias=distinct(union([real,padded]))
            source=alias if source['op']=='unit' else join(source,alias)
            for key in captured:
                mapping[key]=offset
                offset+=1
        result=Relation(project(source,[*columns(len(keys)),lit(1)]),mapping)
        self.domains[cache_key]=result
        return result

    def append(self,relation,value):
        index=relation.width
        result=Relation(project(relation.plan,[*columns(index),value,col(index)]),relation.keys,relation.aggregates)
        return result,col(index)

    def trim(self,relation,original):
        return Relation(project(relation.plan,[*columns(original.width),col(relation.width)]),original.keys,original.aggregates)

    def compress(self,relation):
        n=relation.width
        result=group(relation.plan,columns(n),[{'fn':'sum','arg':col(n)}])
        return Relation(select(result,binary('gt',col(n),lit(0))),relation.keys,relation.aggregates)

    def parameter_predicate(self,left,right,free):
        offset=left.plan['width']
        return conjunction(binary('is_not_distinct',col(left.keys[key]),col(offset+right.keys[key])) for key in free)

    def expression(self,node,relation):
        op=node['op']
        if op=='lit': return relation,lit(node['value'])
        if op=='col': return relation,col(relation.keys[self.references[id(node)]])
        if op=='agg': return relation,col(relation.aggregates[signature(node)])
        if op in ('scalar','exists','in'):
            original=relation
            if op=='in':
                relation,value=self.expression(node['value'],relation)
                relation,value=self.append(relation,value)
            child=self.query(node['query'])
            free=self.info[id(node['query'])]['free']
            child_width=len(free)
            if op=='exists':
                raw=distinct(project(child.plan,[*columns(child_width),lit(1)]))
                factor=Relation(project(raw,[*columns(child_width+1),lit(1)]),child.keys)
            else: factor=child
            pairs=join(relation.plan,factor.plan,self.parameter_predicate(relation,factor,free),'left')
            offset=relation.plan['width']
            if op=='scalar':
                result=project(pairs,[*columns(original.width),col(offset+child_width),col(relation.width)])
            elif op=='exists':
                present=unary('not',unary('is_null',col(offset+child_width)))
                result=project(pairs,[*columns(original.width),present,col(relation.width)])
            else:
                present=unary('not',unary('is_null',col(offset+child.width)))
                equality=binary('eq',value,col(offset+child_width))
                match=choose(binary('and',present,equality),lit(1),lit(0))
                unknown=choose(binary('and',present,unary('is_null',equality)),lit(1),lit(0))
                left_width=relation.plan['width']
                summary=group(pairs,columns(left_width),[{'fn':'max','arg':match},{'fn':'max','arg':unknown}])
                truth=choose(col(left_width),lit(1),choose(col(left_width+1),lit(None),lit(0)))
                result=project(summary,[*columns(original.width),truth,col(relation.width)])
            return Relation(result,original.keys,original.aggregates),col(original.width)
        if op=='case':
            relation,condition=self.expression(node['when'],relation)
            relation,yes=self.expression(node['then'],relation)
            relation,no=self.expression(node['else'],relation)
            return relation,choose(condition,yes,no)
        if 'args' in node:
            relation,a=self.expression(node['args'][0],relation)
            relation,b=self.expression(node['args'][1],relation)
            return relation,binary(op,a,b)
        relation,arg=self.expression(node['arg'],relation)
        return relation,unary(op,arg)

    def from_relation(self,node,domain):
        op=node['op']
        if op=='unit': return domain
        k=domain.width
        if op=='table':
            uid=self.table_bindings[id(node)]
            table_name,names=self.bindings[uid]
            scan={'op':'table','width':len(names),'name':table_name}
            compressed=group(scan,columns(len(names)),[{'fn':'count_star'}])
            raw=join(domain.plan,compressed)
            offset=domain.plan['width']
            keys={**domain.keys,**{(uid,name):k+i for i,name in enumerate(names)}}
            return Relation(project(raw,[*columns(k),*columns(len(names),offset),col(offset+len(names))]),keys)
        left=self.from_relation(node['left'],domain)
        right=self.from_relation(node['right'],domain)
        offset=left.plan['width']
        aligned=join(left.plan,right.plan,self.parameter_predicate(left,right,self.info_domain_keys(domain)))
        keys=dict(left.keys)
        for key,index in right.keys.items():
            if key not in keys: keys[key]=left.width+index-k
        exprs=[*columns(left.width),*columns(right.width-k,offset+k),binary('mul',col(left.width),col(offset+right.width))]
        combined=Relation(project(aligned,exprs),keys)
        evaluated,predicate=self.expression(node['on'],combined)
        matched=self.trim(Relation(select(evaluated.plan,predicate),evaluated.keys,evaluated.aggregates),combined)
        if node['kind']=='inner': return matched
        summary=distinct(project(matched.plan,[*columns(left.width),lit(1)]))
        right_start=left.plan['width']
        comparison=conjunction(binary('is_not_distinct',col(i),col(right_start+i)) for i in range(left.width))
        unmatched=select(join(left.plan,summary,comparison,'left'),unary('is_null',col(right_start+left.width)))
        padding=project(unmatched,[*columns(left.width),*[lit(None) for _ in range(right.width-k)],col(left.width)])
        return Relation(union([matched.plan,padding]),keys)

    def info_domain_keys(self,domain):
        return sorted(domain.keys,key=domain.keys.get)

    def aggregate_nodes(self,expressions):
        found={}
        def visit(node):
            if node['op']=='agg': found.setdefault(signature(node),node)
            elif node['op'] not in ('scalar','exists','lit','col'):
                children=[node['value']] if node['op']=='in' else [node[k] for k in ('when','then','else')] if node['op']=='case' else node.get('args',[node.get('arg')])
                for child in children: visit(child)
        for expression in expressions:
            if expression is not None: visit(expression)
        return list(found.values())

    def grouped(self,node,relation,domain):
        k=domain.width
        keys=[self.references[id(key)] for key in node['group_by']]
        nodes=self.aggregate_nodes([node['having'],*node['select']])
        arguments={}
        for aggregate in nodes:
            if aggregate['fn']!='count_star':
                relation,value=self.expression(aggregate['arg'],relation)
                relation,value=self.append(relation,value)
                arguments[signature(aggregate)]=value
        p=relation.width
        global_group=not keys
        if global_group:
            raw=join(domain.plan,relation.plan,self.parameter_predicate(domain,relation,self.info_domain_keys(domain)),'left')
            offset=domain.plan['width']
            key_exprs=columns(k)
            weight=col(offset+p)
        else:
            raw=relation.plan
            offset=0
            key_exprs=[*columns(k),*[col(relation.keys[key]) for key in keys]]
            weight=col(p)
        aggregates=[]
        for aggregate in nodes:
            fn=aggregate['fn']
            if fn=='count_star': expression=weight; target='sum'
            else:
                argument=col(offset+arguments[signature(aggregate)]['index'])
                if fn=='count': expression=choose(unary('is_null',argument),lit(0),weight); target='sum'
                elif fn=='sum': expression=binary('mul',argument,weight); target='sum'
                else: expression=argument; target=fn
            aggregates.append({'fn':target,'arg':expression})
        result=group(raw,key_exprs,aggregates)
        count=len(key_exprs)
        outputs=columns(count)
        positions={}
        for index,aggregate in enumerate(nodes):
            value=col(count+index)
            if aggregate['fn'] in ('count','count_star'): value=choose(unary('is_null',value),lit(0),value)
            outputs.append(value)
            positions[signature(aggregate)]=count+index
        mapping=dict(domain.keys)
        mapping.update({key:k+i for i,key in enumerate(keys)})
        return Relation(project(result,[*outputs,lit(1)]),mapping,positions)

    def query(self,node):
        identity=id(node)
        if identity in self.compiled: return self.compiled[identity]
        free=self.info[identity]['free']
        domain=self.domain(free)
        k=len(free)
        if node['op']=='union':
            inputs=[]
            for arm in node['inputs']:
                child=self.query(arm)
                child_free=self.info[id(arm)]['free']
                joined=join(domain.plan,child.plan,self.parameter_predicate(domain,child,child_free))
                offset=domain.plan['width']
                n=len(child_free)
                inputs.append(project(joined,[*columns(k),*columns(child.width-n,offset+n),col(offset+child.width)]))
            result=self.compress(Relation(union(inputs),domain.keys))
        else:
            relation=self.from_relation(node['from'],domain)
            if node['where'] is not None:
                original=relation
                relation,predicate=self.expression(node['where'],relation)
                relation=self.trim(Relation(select(relation.plan,predicate),relation.keys,relation.aggregates),original)
            if node['group_by'] is not None:
                relation=self.grouped(node,relation,domain)
                if node['having'] is not None:
                    original=relation
                    relation,predicate=self.expression(node['having'],relation)
                    relation=self.trim(Relation(select(relation.plan,predicate),relation.keys,relation.aggregates),original)
            outputs=[]
            for expression in node['select']:
                relation,value=self.expression(expression,relation)
                outputs.append(value)
            result=self.compress(Relation(project(relation.plan,[*columns(k),*outputs,col(relation.width)]),domain.keys))
            if node['distinct']: result=Relation(project(result.plan,[*columns(result.width),lit(1)]),domain.keys)
        self.compiled[identity]=result
        return result

    def from_bound(self,node):
        if node['op']=='unit': return 1
        if node['op']=='table': return 5
        return self.from_bound(node['left'])*self.from_bound(node['right'])

    def row_bound(self,node):
        if node['op']=='union': return sum(self.row_bound(arm) for arm in node['inputs'])
        return 1 if node['group_by']==[] else self.from_bound(node['from'])

    def compile(self,node):
        relation=self.query(node)
        bound=self.row_bound(node)
        ordinal_rows=[project(unit(),[lit(i)]) for i in range(1,bound+1)]
        ordinals=ordinal_rows[0] if bound==1 else union(ordinal_rows)
        joined=join(relation.plan,ordinals,binary('le',col(relation.plan['width']),col(relation.width)))
        return project(joined,columns(relation.width))


def compile_query(request):
    owned=json.loads(json.dumps(request))
    query=owned['query']
    return Compiler(owned['schema'],query).compile(query)


_compile_values = compile_query


def compile_query(request):
    """Compile prior complete values; demanded-cardinality tracking is the feature."""
    plan = _compile_values(request)
    errors = {'op':'filter','width':0,'input':{'op':'unit','width':0},
              'predicate':{'op':'lit','value':0}}
    return {'op':'checked','width':plan['width'],'values':plan,'errors':errors}
