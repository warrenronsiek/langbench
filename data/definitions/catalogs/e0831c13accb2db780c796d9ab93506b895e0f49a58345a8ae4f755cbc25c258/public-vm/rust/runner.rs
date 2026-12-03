mod vm;
use std::io::{self,BufRead};
fn main(){for line in io::stdin().lock().lines(){println!("{}",vm::run_ir(&line.unwrap()));}}
