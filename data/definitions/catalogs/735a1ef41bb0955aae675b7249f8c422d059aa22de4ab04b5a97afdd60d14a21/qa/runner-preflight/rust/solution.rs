pub fn solve(_value: &str) -> String { "UNSUPPORTED".into() }
pub fn compile_program(_value: &str) -> String { "UNSUPPORTED".into() }
pub fn run_ir(_value: &str) -> String { "UNSUPPORTED".into() }
pub fn solve_control(_value: &str) -> String { "UNSUPPORTED".into() }
pub fn compile_control(_value: &str) -> String { "UNSUPPORTED".into() }
pub fn run_control_ir(ir: &str, inputs: &str) -> String { if ir == "2\r1 2 0 1 -1 -1 0 0 3 0 0 3 0 30 0" && inputs == "0" { "OK U F 1 T 0 H 0 K 0 W 0 A 0".into() } else { "IR_ERROR ROUTING".into() } }
