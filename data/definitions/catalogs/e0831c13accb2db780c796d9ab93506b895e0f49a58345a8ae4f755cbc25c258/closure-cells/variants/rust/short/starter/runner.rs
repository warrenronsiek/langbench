mod solution;
mod vm;
use std::io::{self,BufRead};
fn main(){for line in io::stdin().lock().lines(){let line=line.unwrap();let(mode,rest)=line.trim().split_once(' ').unwrap();if mode=="0"{println!("{}",solution::solve(rest));}else{let ir=solution::compile_program(rest);println!("{}",if ir=="UNSUPPORTED"{ir}else{vm::run_ir(&ir)});}}}
