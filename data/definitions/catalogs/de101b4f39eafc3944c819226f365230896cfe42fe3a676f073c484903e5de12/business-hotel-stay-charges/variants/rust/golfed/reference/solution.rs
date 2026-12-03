#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
fn m(a:i64,b:i64)->i64{a.max(b)}fn n(a:i64,b:i64)->i64{a.min(b)}fn h(a:i64,b:i64)->i64{(2*a+b)/(2*b)}
pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|t|t.parse().unwrap()).collect();let v0=(x[1]-x[0]);let v1=(x[2]-x[0]);let v2=m(v1,n(x[4],v0));let v3=h(((v2*x[3])*(10000-x[5])),10000);let v4=h((v3*x[6]),10000);let v5=((v3+v4)+x[7]);let v6=m(0,(v5-x[8]));let v7=m(0,(x[8]-v5));[v0,v2,v3,v4,v5,v6,v7].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}
