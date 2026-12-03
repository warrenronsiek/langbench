mod solution;
use std::io::{self,BufRead};
fn main(){for line in io::stdin().lock().lines(){let line=line.unwrap();let(mode,rest)=line.trim().split_once(' ').unwrap();if mode=="9"{println!("{}",solution::transport_control(rest.parse::<i64>().unwrap()));}else if mode=="0"{println!("{}",solution::solve(rest));}else{let ir=solution::compile_program(rest);println!("{}",if ir=="UNSUPPORTED"{ir}else{solution::run_ir(&ir)});}}}
