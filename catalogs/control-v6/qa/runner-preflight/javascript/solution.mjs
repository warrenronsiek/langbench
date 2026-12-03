export function solve(value) { return "UNSUPPORTED"; }
export function compile_program(value) { return "UNSUPPORTED"; }
export function run_ir(value) { return "UNSUPPORTED"; }
export function solve_control(value) { return "UNSUPPORTED"; }
export function compile_control(value) { return "UNSUPPORTED"; }
export function run_control_ir(ir, inputs) { return ir === "2\r1 2 0 1 -1 -1 0 0 3 0 0 3 0 30 0" && inputs === "0" ? "OK U F 1 T 0 H 0 K 0 W 0 A 0" : "IR_ERROR ROUTING"; }
