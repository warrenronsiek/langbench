"""Fixture-only native emission, copied from frozen v2 authoring; never solver context.

No generated source executes here. Every fixture program is checked only in Docker.
C token/input buffers cover the maintenance contracts; output is bounded separately.
"""
import ast
import json
import re

class NativeEmitter:
    """Emit a small, integer-only imperative subset as native, inspectable source.

    This is authoring machinery, never a specimen dependency or runtime interpreter.
    The emitted implementation uses the same algorithm in every language; retained
    oracles below use different state representations or search algorithms.
    """

    def __init__(self, source, language, expression=False):
        self.tree = ast.parse(source)
        self.language = language
        self.expression = expression
        self.arrays = {}
        self.scalars = set()
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if isinstance(node.value, ast.BinOp) and isinstance(node.value.left, ast.List):
                    self.arrays[name] = ast.literal_eval(node.value.right)
                else:
                    self.scalars.add(name)
            if isinstance(node, ast.For):
                self.scalars.add(node.target.id)

    def value(self, node):
        language = self.language
        if isinstance(node, ast.Constant):
            return json.dumps(node.value)
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Subscript):
            index = self.value(node.slice)
            if language == "rust":
                index = f"({index}) as usize"
            return f"{self.value(node.value)}[{index}]"
        if isinstance(node, ast.UnaryOp):
            operation = {ast.USub: "-", ast.UAdd: "+", ast.Not: "!", ast.Invert: "~"}[type(node.op)]
            if language == "rust" and isinstance(node.op, ast.Invert):
                operation = "!"
            return f"({operation}{self.value(node.operand)})"
        if isinstance(node, ast.BinOp):
            operation = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/",
                         ast.FloorDiv: "/", ast.Mod: "%", ast.BitAnd: "&", ast.BitOr: "|",
                         ast.LShift: "<<", ast.RShift: ">>"}[type(node.op)]
            left, right = self.value(node.left), self.value(node.right)
            if isinstance(node.op, ast.FloorDiv) and language == "javascript":
                return f"Math.trunc({left} / {right})"
            return f"({left} {operation} {right})"
        if isinstance(node, ast.BoolOp):
            operation = " && " if isinstance(node.op, ast.And) else " || "
            return "(" + operation.join(self.value(value) for value in node.values) + ")"
        if isinstance(node, ast.Compare):
            operation = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
                         ast.Gt: ">", ast.GtE: ">="}[type(node.ops[0])]
            assert len(node.ops) == 1
            return f"({self.value(node.left)} {operation} {self.value(node.comparators[0])})"
        if isinstance(node, ast.Call):
            name = node.func.id
            arguments = [self.value(argument) for argument in node.args]
            if name == "len":
                return {"rust": "tokens.len() as i64", "c": "token_count",
                        "javascript": "tokens.length"}[language]
            if name in ("min", "max"):
                if language == "rust":
                    return f"({arguments[0]}).{name}({arguments[1]})"
                if language == "javascript":
                    return f"Math.{name}({', '.join(arguments)})"
                return f"number_{name}({', '.join(arguments)})"
            if name == "quotient" and language == "javascript":
                return f"Math.trunc({arguments[0]} / {arguments[1]})"
            if name == "quotient":
                return f"({arguments[0]} / {arguments[1]})"
            raise ValueError(ast.dump(node))
        raise ValueError(ast.dump(node))

    def block(self, statements, indent=1):
        result = []
        prefix = "    " * indent
        for node in statements:
            if isinstance(node, ast.Assign):
                name = node.targets[0]
                if isinstance(name, ast.Name) and name.id in self.arrays:
                    continue
                result.append(prefix + self.value(name) + " = " + self.value(node.value) + ";")
            elif isinstance(node, ast.AugAssign):
                operation = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.BitOr: "|"}[type(node.op)]
                result.append(prefix + self.value(node.target) + f" {operation}= " + self.value(node.value) + ";")
            elif isinstance(node, (ast.If, ast.While, ast.For)):
                if isinstance(node, ast.If):
                    opening = "if " + self.value(node.test)
                elif isinstance(node, ast.While):
                    opening = "while " + self.value(node.test)
                else:
                    args = node.iter.args
                    start, end = ("0", self.value(args[0])) if len(args) == 1 else map(self.value, args)
                    name = node.target.id
                    if self.language == "rust":
                        opening = f"for {name} in {start}..{end}"
                    else:
                        opening = f"for ({name} = {start}; {name} < {end}; {name}++)"
                result.append(prefix + opening + " {")
                result.extend(self.block(node.body, indent + 1))
                result.append(prefix + "}")
                if node.orelse:
                    result.append(prefix + "else {")
                    result.extend(self.block(node.orelse, indent + 1))
                    result.append(prefix + "}")
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                call = node.value
                argument = self.value(call.args[0])
                if self.language == "c":
                    function = "emit_text" if call.func.id == "emit" else "emit_number"
                    result.append(prefix + f"{function}({argument});")
                elif self.language == "rust":
                    result.append(prefix + f"output.push(({argument}).to_string());")
                else:
                    result.append(prefix + f"output.push(String({argument}));")
            elif isinstance(node, ast.Return):
                result.append(prefix + {"c": "return output;", "rust": 'return output.join(" ");',
                                        "javascript": 'return output.join(" ");'}[self.language])
            elif isinstance(node, ast.Break):
                result.append(prefix + "break;")
            elif isinstance(node, ast.Continue):
                result.append(prefix + "continue;")
            else:
                raise ValueError(ast.dump(node))
        return result

    def emit(self):
        if self.language == "python":
            source = ast.unparse(self.tree)
            source = source.replace("emit_number(", "emit(")
            source = re.sub(r"\breturn(?=\n|$)", 'return " ".join(output)', source)
            prelude = 'def solve(line):\n    output = []\n    def emit(value):\n        output.append(str(value))\n'
            prelude += python_tokens(self.expression)
            prelude += "    def quotient(left, right):\n        return int(left / right)\n"
            return prelude + "\n".join("    " + line for line in source.splitlines()) + '\n    return " ".join(output)\n'
        language = self.language
        if language == "javascript":
            lines = ["export function solve(line) {", "    const output = [];"]
            lines.extend(javascript_tokens(self.expression))
            lines.extend(f"    let {name} = 0;" for name in sorted(self.scalars))
            lines.extend(f"    const {name} = Array({size}).fill(0);" for name, size in self.arrays.items())
            ending = '    return output.join(" ");'
        elif language == "rust":
            lines = ["pub fn solve(line: &str) -> String {", "    let mut output: Vec<String> = Vec::new();"]
            lines.extend(rust_tokens(self.expression))
            lines.extend(f"    let mut {name}: i64 = 0;" for name in sorted(self.scalars))
            lines.extend(f"    let mut {name}: Vec<i64> = vec![0; {size}];" for name, size in self.arrays.items())
            ending = '    output.join(" ")'
        else:
            lines = [C_PRELUDE, "static char *solve(const char *line) {", '    output[0] = 0;']
            lines.extend(c_tokens(self.expression))
            lines.extend(f"    long long {name} = 0;" for name in sorted(self.scalars))
            lines.extend(f"    long long {name}[{size}] = {{0}};" for name, size in self.arrays.items())
            ending = "    return output;"
        lines.extend(self.block(self.tree.body))
        lines.extend([ending, "}", ""])
        return "\n".join(lines)

SYMBOLS = {"+": 1, "-": 2, "*": 3, "/": 4, "%": 5, "<": 6, "<=": 7,
           ">": 8, ">=": 9, "==": 10, "!=": 11, "&&": 12, "||": 13,
           "!": 14, "(": 15, ")": 16, "x": 1001, "y": 1002, "z": 1003}

def python_tokens(expression):
    if not expression:
        return "    tokens = list(map(int, line.split()))\n"
    return ("    parts = line.split()\n    tokens = list(map(int, parts[:3]))\n"
            f"    symbols = {SYMBOLS!r}\n"
            "    tokens += [10000 + int(part) if part.isascii() and part.isdecimal() else symbols.get(part, 999) for part in parts[3:]]\n")

def javascript_tokens(expression):
    if not expression:
        return ['    const tokens = line.trim().split(/\\s+/).map(Number);']
    return [f"    const symbols = {json.dumps(SYMBOLS)};",
            '    const tokens = line.trim().split(/\\s+/).map((part, index) => index < 3 ? Number(part) : /^\\d+$/.test(part) ? 10000 + Number(part) : (symbols[part] ?? 999));']

def rust_tokens(expression):
    if not expression:
        return ['    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();']
    matches = " ".join(f'{json.dumps(symbol)} => {code},' for symbol, code in SYMBOLS.items())
    return ['    let tokens: Vec<i64> = line.split_whitespace().enumerate().map(|(index, part)| {',
            '        if index < 3 { return part.parse::<i64>().unwrap(); }',
            '        if part.bytes().all(|byte| byte.is_ascii_digit()) { return 10000 + part.parse::<i64>().unwrap(); }',
            f'        match part {{ {matches} _ => 999 }}', '    }).collect();']

def c_tokens(expression):
    lines = ['    long long tokens[32768] = {0};', '    long long token_count = 0;',
             '    char input[131072];', '    strcpy(input, line);',
             '    char *part = strtok(input, " \\t\\r\\n");', '    while (part != NULL) {']
    if expression:
        lines.extend(['        long long code = 999;', '        if (token_count < 3) code = strtoll(part, NULL, 10);',
                      '        else if (strspn(part, "0123456789") == strlen(part)) code = 10000 + strtoll(part, NULL, 10);'])
        lines.extend(f'        else if (strcmp(part, {json.dumps(symbol)}) == 0) code = {code};' for symbol, code in SYMBOLS.items())
        lines.append('        tokens[token_count++] = code;')
    else:
        lines.append('        tokens[token_count++] = strtoll(part, NULL, 10);')
    lines.extend(['        part = strtok(NULL, " \\t\\r\\n");', '    }'])
    return lines

C_PRELUDE = '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char output[131072];
static void emit_text(const char *text) {
    if (output[0] != 0) strcat(output, " ");
    strcat(output, text);
}
static void emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    emit_text(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }
'''

def shorten(source, program):
    names = {node.id for node in ast.walk(ast.parse(program)) if isinstance(node, ast.Name)}
    names -= {"range", "len", "min", "max", "quotient", "emit", "emit_number"}
    names |= {"tokens", "output", "emit_text", "emit_number"}
    mapping = {name: f"v{index}" for index, name in enumerate(sorted(names))}
    pattern = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\b[A-Za-z_][A-Za-z_0-9]*\b'
    return re.sub(pattern, lambda match: mapping.get(match.group(), match.group()), source)

# Exact fixed public transports retained for standalone authoring reproduction.
RUNNERS = {'python': {'name': 'runner.py', 'source': 'import sys\nfrom solution import solve\nfor line in sys.stdin:\n    print(solve(line.strip()))\n'}, 'javascript': {'name': 'runner.mjs', 'source': 'import {readFileSync} from "node:fs";\nimport {solve} from "./solution.mjs";\nfor (const line of readFileSync(0, "utf8").trim().split("\\n")) console.log(solve(line));\n'}, 'rust': {'name': 'runner.rs', 'source': 'mod solution;\nuse std::io::{self, BufRead};\nfn main() { for line in io::stdin().lock().lines() { println!("{}", solution::solve(&line.unwrap())); } }\n'}, 'c': {'name': 'runner.c', 'source': '#define _POSIX_C_SOURCE 200809L\n#include <stdio.h>\n#include "solution.h"\nint main(void) { char *line = NULL; size_t capacity = 0; while (getline(&line, &capacity, stdin) >= 0) { line[strcspn(line, "\\n")] = 0; printf("%s\\n", solve(line)); } free(line); return 0; }\n'}}
MANIFESTS = {'python': {'task': 'workflow', 'language': 'python', 'naming': 'descriptive', 'source': 'solution.py', 'build': '', 'run': 'python3 runner.py'}, 'javascript': {'task': 'workflow', 'language': 'javascript', 'naming': 'descriptive', 'source': 'solution.mjs', 'build': '', 'run': 'node runner.mjs'}, 'rust': {'task': 'workflow', 'language': 'rust', 'naming': 'descriptive', 'source': 'solution.rs', 'build': 'rustc --edition=2021 runner.rs -o program', 'run': './program'}, 'c': {'task': 'workflow', 'language': 'c', 'naming': 'descriptive', 'source': 'solution.h', 'build': 'gcc -std=c11 -O0 runner.c -o program', 'run': './program'}}
