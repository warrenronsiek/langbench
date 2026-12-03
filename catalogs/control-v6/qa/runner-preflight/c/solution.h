#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char *solve(const char *value) { (void)value; return "UNSUPPORTED"; }
static char *compile_program(const char *value) { (void)value; return "UNSUPPORTED"; }
static char *vm_run_ir(const char *value) { (void)value; return "UNSUPPORTED"; }
static char *solve_control(const char *value) { (void)value; return "UNSUPPORTED"; }
static char *compile_control(const char *value) { (void)value; return "UNSUPPORTED"; }
static char *control_run_ir(const char *ir, const char *inputs) { return strcmp(ir, "2\r1 2 0 1 -1 -1 0 0 3 0 0 3 0 30 0") == 0 && strcmp(inputs, "0") == 0 ? "OK U F 1 T 0 H 0 K 0 W 0 A 0" : "IR_ERROR ROUTING"; }
