mod solution;
use std::io::{self,BufRead};
fn main() {
    for line in io::stdin().lock().lines() {
        println!("{}",solution::solve_extension(&line.unwrap()));
    }
}
