mod solution;
use std::io::{self, BufRead};

fn present(ir: String, packets: Vec<String>) -> String {
    if ir == "UNSUPPORTED" { return ir; }
    let outputs: Vec<String> = packets.iter().map(|packet| solution::run_control_ir(&ir, packet)).collect();
    for output in &outputs {
        if output == "UNSUPPORTED" || output.starts_with("IR_ERROR ") { return output.clone(); }
    }
    let normalized = ir.split_whitespace().map(|part| part.parse::<i64>().unwrap().to_string()).collect::<Vec<_>>().join(" ");
    if outputs.len() == 1 { return format!("IR {} RUN {}", normalized, outputs[0]); }
    format!("IR {} RUN1 {} RUN2 {}", normalized, outputs[0], outputs[1])
}
fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let (mode, rest) = line.trim().split_once(' ').unwrap();
        if mode == "6" { println!("{}", solution::transport_probe(rest.parse::<i64>().unwrap())); }
        else if mode == "0" { println!("{}", solution::solve(rest)); }
        else if mode == "1" {
            let ir = solution::compile_program(rest);
            println!("{}", if ir == "UNSUPPORTED" { ir } else { solution::run_ir(&ir) });
        } else if mode == "2" { println!("{}", solution::solve_control(rest)); }
        else {
            let bytes = rest.as_bytes();
            let mut spans: Vec<(usize, usize)> = Vec::new();
            let mut position = 0;
            while position < bytes.len() {
                if b" \t\r\n".contains(&bytes[position]) { position += 1; continue; }
                let start = position;
                while position < bytes.len() && !b" \t\r\n".contains(&bytes[position]) { position += 1; }
                spans.push((start, position));
            }
            let parts: Vec<&str> = spans.iter().map(|(start, end)| &rest[*start..*end]).collect();
            let ir;
            let mut packets;
            if mode == "4" {
                let count = parts[0].parse::<usize>().unwrap();
                ir = if count == 0 { String::new() } else { rest[spans[1].0..spans[count].1].to_string() };
                packets = vec![parts[1 + count..].join(" ")];
            } else {
                let end = 2 + 5 * parts[0].parse::<usize>().unwrap();
                ir = solution::compile_control(&parts[..end].join(" "));
                let count = parts[end].parse::<usize>().unwrap();
                packets = vec![parts[end..end + 1 + count].join(" ")];
                if mode == "5" { packets.push(parts[end + 1 + count..].join(" ")); }
            }
            println!("{}", present(ir, packets));
        }
    }
}
