#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
fn m(a:i64,b:i64)->i64{a.max(b)}fn n(a:i64,b:i64)->i64{a.min(b)}fn h(a:i64,b:i64)->i64{(2*a+b)/(2*b)}
pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|t|t.parse().unwrap()).collect();let v0=m(0,(x[0]-x[2]));let v1=m(0,(x[4]-x[6]));let v2=(v1+x[5]);let v3=v1;let v4=n(((v3*x[8])/10000),m(0,(v2-x[9])));let v5=n((n(x[3],v0)/x[7]),v4);let v6=(v5*x[7]);let v7=(v2-v5);let v8=(v0-v6);[v6,v5,v7,v8,x[1]].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}
