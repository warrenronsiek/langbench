import readline from 'node:readline';
import * as s from './solution.mjs';
const {NumericReader, Program, Route, SiteBinding, NodeDescription, BundleDescription, Start, compile_bundle, run_bundle, bundle_tokens, decode_bundle}=s;
const appendLinked=(out,values)=>{for(const value of values)out.push(value);};
function readBundleDescription(reader){reader.take();const nodes=[];for(let n=reader.take();n>0;n--){const description=reader.block().description(),sites=[];for(let k=reader.take();k>0;k--)sites.push(new SiteBinding(reader.take(),reader.take(),reader.take(),new Route(reader.take(),reader.take())));nodes.push(new NodeDescription(description,sites));}return new BundleDescription(nodes,Array.from({length:reader.take()},()=>reader.take()));}
function fixed_solve_extension(packet){
    if(Number(packet.trim().split(/\s+/,1)[0])!==5)return s.solve_extension(packet);
    const reader=new NumericReader(packet.trim().split(/\s+/).map(Number));reader.take();const action=reader.take();let bundle;
    if(action===0)bundle=decode_bundle(reader.block().values);else{const program=Program.decode(reader.block().values.join(' ')),result=compile_bundle(program,readBundleDescription(reader.block()));if(result.kind)return `1 ${result.error.node} ${result.error.code}`;bundle=result.bundle;}
    bundle=decode_bundle(bundle_tokens(bundle));const count=reader.take(),out=[0,count];
    for(let i=0;i<count;i++){const state=reader.block().snapshot(),start=new Start(reader.take(),reader.take()),late=[];for(let n=reader.take();n>0;n--)late.push(Array.from({length:8},()=>reader.take()));const result=run_bundle(bundle,state,start,late),observed=result.observable.output().split(' ').map(Number),values=[observed.length];appendLinked(values,observed);values.push(result.late_used,result.events.length);for(const e of result.events)values.push(e.kind,e.node,e.detail);out.push(values.length);appendLinked(out,values);}
    return out.join(' ');
}

for await(const line of readline.createInterface({input:process.stdin})){console.log(fixed_solve_extension(line));}
