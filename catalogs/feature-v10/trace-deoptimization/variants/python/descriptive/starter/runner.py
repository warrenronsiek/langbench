import sys
from solution import *

def _read_bundle_description(reader):
    assert reader.take()==1
    nodes=[]
    for _ in range(reader.take()):
        description=reader.block().description()
        sites=[SiteBinding(reader.take(),reader.take(),reader.take(),Route(reader.take(),reader.take())) for _ in range(reader.take())]
        nodes.append(NodeDescription(description,sites))
    return BundleDescription(nodes,[reader.take() for _ in range(reader.take())])


def fixed_solve_extension(packet):
    if int(packet.split(maxsplit=1)[0])!=5: return solve_extension(packet)
    reader=NumericReader(list(map(int,packet.split())));reader.take();action=reader.take()
    if action==0: bundle=decode_bundle(reader.block().values)
    else:
        program=Program.decode(' '.join(map(str,reader.block().values)))
        bundle=compile_bundle(program,_read_bundle_description(reader.block()))
        if isinstance(bundle,BundleCompileError): return f'1 {bundle.node} {bundle.code}'
    bundle=decode_bundle(bundle_tokens(bundle))
    count=reader.take();out=[0,count]
    for _ in range(count):
        state=reader.block().snapshot();start=Start(reader.take(),reader.take())
        late=[[reader.take() for _ in range(8)] for _ in range(reader.take())]
        result=run_bundle(bundle,state,start,late)
        observed=list(map(int,result.observable.output().split()))
        values=[len(observed),*observed,result.late_used,len(result.events)]
        for e in result.events: values += [e.kind,e.node,e.detail]
        out += [len(values),*values]
    return ' '.join(map(str,out))


for line in sys.stdin:
    print(fixed_solve_extension(line))
