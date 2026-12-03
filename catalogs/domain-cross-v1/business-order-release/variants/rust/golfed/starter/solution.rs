#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
fn m(a:i64,b:i64)->i64{a.max(b)}fn n(a:i64,b:i64)->i64{a.min(b)}fn h(a:i64,b:i64)->i64{(2*a+b)/(2*b)}
pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|t|t.parse().unwrap()).collect();let v0=m(0,((((x[0]-x[1])-x[2])-x[3])-x[4]));let v1=m(0,(x[5]-v0));let v2=m(0,(((x[6]+x[7])+x[8])-x[9]));let v3=(if ((v2==0)||((x[12]==0)&&(v2<=v1))){1}else{0});let v4=(if ((x[10]==0)&&(x[11]==0)&&(v3!=0)){1}else{0});let v5=m(0,(v2-v1));[v0,v1,v2,v4,v5].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}
