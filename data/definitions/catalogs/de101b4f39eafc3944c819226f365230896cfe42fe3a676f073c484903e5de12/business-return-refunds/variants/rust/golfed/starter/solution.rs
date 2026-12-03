#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
fn m(a:i64,b:i64)->i64{a.max(b)}fn n(a:i64,b:i64)->i64{a.min(b)}fn h(a:i64,b:i64)->i64{(2*a+b)/(2*b)}
pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|t|t.parse().unwrap()).collect();let v0=n(x[2],(x[0]-x[1]));let v1=(x[1]+v0);let v2=((x[3]/x[0])*v0);let v3=((x[4]/x[0])*v0);let v4=(if (x[6]!=0){0}else{((v2*x[5])/10000)});let v5=(if ((x[6]!=0)&&(v0>0)){x[7]}else{0});let v6=(((v2+v3)-v4)+v5);[v0,v2,v3,v4,v5,v6].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}
