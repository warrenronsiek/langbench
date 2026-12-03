#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
fn m(a:i64,b:i64)->i64{a.max(b)}fn n(a:i64,b:i64)->i64{a.min(b)}fn h(a:i64,b:i64)->i64{(2*a+b)/(2*b)}
pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|t|t.parse().unwrap()).collect();let v0=(x[0]-x[1]);let v1=m(0,(x[3]-x[4]));let v2=(if (x[8]!=0){m(0,(x[3]-x[4]))}else{0});let v3=m(0,(v0-v2));let v4=h((v3*x[6]),10000);let v5=(((((v0+v4)+x[7])-x[2])-v1)-x[5]);let v6=m(0,v5);let v7=m(0,(-v5));[(-v1),v3,v4,v6,v7].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}
