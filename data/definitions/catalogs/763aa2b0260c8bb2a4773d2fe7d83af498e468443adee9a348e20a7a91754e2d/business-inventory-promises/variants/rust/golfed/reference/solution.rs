#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
fn m(a:i64,b:i64)->i64{a.max(b)}fn n(a:i64,b:i64)->i64{a.min(b)}fn h(a:i64,b:i64)->i64{(2*a+b)/(2*b)}
pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|t|t.parse().unwrap()).collect();let v0=(if (x[7]<=x[8]){x[3]}else{0});let v1=((x[0]-x[1])-x[2]);let v2=m(0,(v1+v0));let v3=(if (x[6]!=0){n(x[5],v2)}else{(if (x[5]<=v2){x[5]}else{0})});let v4=(x[5]-v3);let v5=(v2-v3);[v2,v3,v4,v5].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}
