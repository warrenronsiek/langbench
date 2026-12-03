mod solution;
use solution::*;
use std::io::{self, BufRead, Write};
fn point(v: &[i64], i: usize) -> Point { Point { x: v[i], y: v[i + 1], w: v[i + 2] } }
fn packed(p: Point) -> String { format!("{} {} {}", p.x, p.y, p.w) }
fn run(values: &[i64]) -> String {
    let v = &values[1..];
    match values[0] {
        0 => packed(normalize_point(v[0], v[1], v[2])),
        1 => { let l = support_line(v[0], v[1], v[2], v[3]); format!("{} {} {}", l.a, l.b, l.c) }
        2 => compare_points(point(v, 0), point(v, 3)).to_string(),
        3 => orientation(point(v, 0), point(v, 3), point(v, 6)).to_string(),
        4 => line_side(Line { a: v[0], b: v[1], c: v[2] }, point(v, 3)).to_string(),
        5 => {
            let ps: Vec<Point> = (0..8).step_by(2).map(|i| Point { x: v[i], y: v[i + 1], w: 1 }).collect();
            let found = segment_intersection(ps[0], ps[1], ps[2], ps[3]);
            let mut output = found.len().to_string();
            for p in found { output.push(' '); output.push_str(&packed(p)); }
            output
        }
        6 => compare_directions(v[0], v[1], v[2], v[3]).to_string(),
        7 => packed(midpoint(point(v, 0), point(v, 3))),
        8 => {
            let n = v[0] as usize;
            let ring: Vec<Point> = (1..1 + 2 * n).step_by(2).map(|i| Point { x: v[i], y: v[i + 1], w: 1 }).collect();
            locate_in_ring(&ring, point(v, 1 + 2 * n)).to_string()
        }
        9 => gcd(v[0], v[1]).to_string(),
        _ => panic!("unknown mode"),
    }
}
fn main() {
    let input = io::stdin();
    let mut output = io::BufWriter::new(io::stdout());
    for line in input.lock().lines() {
        let values: Vec<i64> = line.unwrap().split_whitespace().map(|s| s.parse().unwrap()).collect();
        writeln!(output, "{}", run(&values)).unwrap();
    }
}
