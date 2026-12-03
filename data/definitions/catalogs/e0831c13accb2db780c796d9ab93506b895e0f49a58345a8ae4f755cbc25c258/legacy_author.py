"""Evaluator-only legacy lexical interpreter authoring; generated programs run only in Docker.

The recursive object-environment oracle is separate from the emitted continuation
machine. No implementing model, API, credential, or future change request is used.
"""
import argparse
import hashlib
import json
import random
import runpy
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEGACY = ROOT / "legacy"
SUPPORT = runpy.run_path(str(ROOT / "native.py"))
SEED = 2026103101


def expression(kind, payload=0, left=None, right=None, extra=None):
    return (kind, payload, left, right, extra)


def integer(value): return expression(0, value)
def boolean(value): return expression(1, int(value))
def unit(): return expression(2)
def variable(name): return expression(3, name)
def function(name, body): return expression(4, name, body)
def call(callee, argument): return expression(5, 0, callee, argument)
def bind(name, initializer, body): return expression(6, name, initializer, body)
def set_binding(name, value): return expression(7, name, value)
def recursive(first_name, second_name, first_function, second_function, body):
    return expression(8, first_name + 8 * second_name, first_function, second_function, body)
def pair(left, right): return expression(9, 0, left, right)
def first(value): return expression(10, 0, value)
def second(value): return expression(11, 0, value)
def reference(value): return expression(12, 0, value)
def read_reference(value): return expression(13, 0, value)
def write_reference(target, value): return expression(14, 0, target, value)
def choose(condition, consequent, alternative): return expression(15, 0, condition, consequent, alternative)
def sequence(left, right): return expression(16, 0, left, right)
def emit(value): return expression(17, 0, value)
def add(left, right): return expression(18, 0, left, right)
def subtract(left, right): return expression(19, 0, left, right)
def multiply(left, right): return expression(20, 0, left, right)
def less(left, right): return expression(21, 0, left, right)
def equal(left, right): return expression(22, 0, left, right)
def negate(value): return expression(23, 0, value)


def encode(tree, fuel=120):
    records = []
    def visit(item):
        kind, payload, *children = item
        indices = [visit(child) if child is not None else -1 for child in children]
        records.append((kind, payload, *indices))
        return len(records) - 1
    visit(tree)
    line = " ".join(map(str, [len(records), fuel, *(field for record in records for field in record)]))
    decode(line)
    return line


@dataclass(frozen=True)
class SourceNode:
    identity: int
    kind: int
    payload: int
    children: tuple


def decode(line):
    numbers = list(map(int, line.split()))
    if len(numbers) < 2:
        raise ValueError("missing node count/fuel")
    count, fuel = numbers[:2]
    if not 1 <= count <= 48 or not 0 <= fuel <= 300 or len(numbers) != 2 + 5 * count:
        raise ValueError("node count, fuel, or record count outside contract")
    nodes = []
    parents = [0] * count
    arities = [0,0,0,0,1,2,2,1,3,2,1,1,1,1,2,3,2,1,2,2,2,2,2,1]
    for index in range(count):
        kind, payload, *children = numbers[2+5*index:7+5*index]
        if not 0 <= kind <= 23:
            raise ValueError("unknown opcode")
        arity = arities[kind]
        if any(child < 0 or child >= index for child in children[:arity]) or any(child != -1 for child in children[arity:]):
            raise ValueError("children must be preceding nodes, unused fields -1")
        if kind == 0:
            valid = -1000 <= payload <= 1000
        elif kind == 1:
            valid = payload in (0,1)
        elif kind in (3,4,6,7):
            valid = 0 <= payload <= 7
        elif kind == 8:
            valid = 0 <= payload <= 63 and payload % 8 != payload // 8
        else:
            valid = payload == 0
        if not valid:
            raise ValueError("payload outside opcode domain")
        selected = tuple(nodes[child] for child in children[:arity])
        if kind == 8 and (selected[0].kind != 4 or selected[1].kind != 4):
            raise ValueError("recursive group RHSs must be direct lambdas")
        for child in children[:arity]: parents[child] += 1
        nodes.append(SourceNode(index,kind,payload,selected))
    if parents != [1] * (count - 1) + [0]:
        raise ValueError("records must form one tree; sharing and unreachable nodes unsupported")
    return nodes[-1], fuel


@dataclass
class Binding:
    value: object


@dataclass(frozen=True)
class Integer:
    number: int


@dataclass(frozen=True)
class Boolean:
    truth: bool


@dataclass(frozen=True)
class Unit:
    pass


@dataclass(frozen=True)
class Closure:
    source: SourceNode
    environment: dict


@dataclass(frozen=True)
class Reference:
    identity: int


@dataclass(frozen=True)
class Pair:
    left: object
    right: object


class LanguageFailure(Exception):
    pass


def oracle(line):
    """Direct recursive evaluator using captured dictionaries of mutable boxes.

    Values are immutable Python objects; source-visible references use a separate
    list store. There are no continuation frames, numeric environment handles, or
    shared native implementation execution.
    """
    tree, remaining = decode(line)
    heap = []
    trace = []
    def need(value, expected):
        if not isinstance(value,expected): raise LanguageFailure("TYPE")
        return value
    def weight(value):
        return 1 + weight(value.left) + weight(value.right) if isinstance(value,Pair) else 1
    def evaluate(node, environment):
        nonlocal remaining
        if remaining == 0: raise LanguageFailure("FUEL")
        remaining -= 1
        kind, payload, children = node.kind,node.payload,node.children
        if kind == 0: return Integer(payload)
        if kind == 1: return Boolean(payload == 1)
        if kind == 2: return Unit()
        if kind == 3:
            if payload not in environment: raise LanguageFailure("UNBOUND")
            return environment[payload].value
        if kind == 4: return Closure(node,dict(environment))
        if kind == 8:
            local = dict(environment)
            first_name,second_name = payload % 8,payload // 8
            local[first_name] = Binding(Unit())
            local[second_name] = Binding(Unit())
            local[first_name].value = evaluate(children[0],local)
            local[second_name].value = evaluate(children[1],local)
            return evaluate(children[2],local)
        left = evaluate(children[0],environment)
        if kind == 6:
            local = dict(environment)
            local[payload] = Binding(left)
            return evaluate(children[1],local)
        if kind == 7:
            if payload not in environment: raise LanguageFailure("UNBOUND")
            environment[payload].value = left
            return Unit()
        if kind in (10,11):
            value = need(left,Pair)
            return value.left if kind == 10 else value.right
        if kind == 12:
            if len(heap) == 32: raise LanguageFailure("HEAP")
            result = Reference(len(heap))
            heap.append(left)
            return result
        if kind == 13: return heap[need(left,Reference).identity]
        if kind == 15:
            condition = need(left,Boolean)
            return evaluate(children[1] if condition.truth else children[2],environment)
        if kind == 17:
            trace.append(left)
            return left
        if kind == 23: return Boolean(not need(left,Boolean).truth)
        right = evaluate(children[1],environment)
        if kind == 5:
            closure = need(left,Closure)
            local = dict(closure.environment)
            local[closure.source.payload] = Binding(right)
            return evaluate(closure.source.children[0],local)
        if kind == 9:
            result = Pair(left,right)
            if weight(result) > 63: raise LanguageFailure("VALUE")
            return result
        if kind == 14:
            target = need(left,Reference)
            heap[target.identity] = right
            return Unit()
        if kind == 16: return right
        a,b = need(left,Integer).number,need(right,Integer).number
        if kind == 18: return Integer(max(-1000,min(1000,a+b)))
        if kind == 19: return Integer(max(-1000,min(1000,a-b)))
        if kind == 20: return Integer(max(-1000,min(1000,a*b)))
        if kind == 21: return Boolean(a < b)
        if kind == 22: return Boolean(a == b)
        raise AssertionError(kind)
    def show(value):
        if isinstance(value,Integer): return ["I",str(value.number)]
        if isinstance(value,Boolean): return ["B",str(int(value.truth))]
        if isinstance(value,Unit): return ["U"]
        if isinstance(value,Closure): return ["C",str(value.source.identity)]
        if isinstance(value,Reference): return ["R",str(value.identity)]
        return ["P",*show(value.left),*show(value.right)]
    try:
        result = evaluate(tree,{})
        output = ["OK",*show(result)]
    except LanguageFailure as failure:
        output = ["ERROR",str(failure)]
    output += ["F",str(remaining),"T",str(len(trace))]
    for value in trace: output += show(value)
    output += ["H",str(len(heap))]
    for identity,value in enumerate(heap): output += [str(identity),*show(value)]
    return " ".join(output)


PROGRAM = '''
node_count = tokens[0]
fuel = tokens[1]
node_kinds = [0] * 48
node_payloads = [0] * 48
node_left = [0] * 48
node_right = [0] * 48
node_extra = [0] * 48
for node_index in range(node_count):
    node_kinds[node_index] = tokens[2 + 5 * node_index]
    node_payloads[node_index] = tokens[3 + 5 * node_index]
    node_left[node_index] = tokens[4 + 5 * node_index]
    node_right[node_index] = tokens[5 + 5 * node_index]
    node_extra[node_index] = tokens[6 + 5 * node_index]
value_kinds = [0] * 1024
value_first = [0] * 1024
value_second = [0] * 1024
value_environments = [0] * 1024
value_sizes = [0] * 1024
value_kinds[0] = 2
value_sizes[0] = 1
value_count = 1
binding_names = [0] * 1024
binding_values = [0] * 1024
binding_parents = [0] * 1024
binding_count = 0
heap_values = [0] * 32
heap_count = 0
trace_values = [0] * 300
trace_count = 0
frame_nodes = [0] * 512
frame_environments = [0] * 512
frame_phases = [0] * 512
frame_saved_values = [0] * 512
frame_local_environments = [0] * 512
frame_nodes[0] = node_count - 1
frame_environments[0] = -1
frame_count = 1
result = 0
error = 0
while frame_count > 0 and error == 0:
    frame_index = frame_count - 1
    node_index = frame_nodes[frame_index]
    kind = node_kinds[node_index]
    payload = node_payloads[node_index]
    environment = frame_environments[frame_index]
    phase = frame_phases[frame_index]
    finished = 0
    pending = 0
    next_node = 0
    next_environment = environment
    new_kind = -1
    new_first = 0
    new_second = 0
    new_environment = -1
    new_size = 1
    if phase == 0:
        if fuel == 0:
            error = 1
        else:
            fuel -= 1
            if kind == 0 or kind == 1:
                new_kind = kind
                new_first = payload
                finished = 1
            elif kind == 2:
                result = 0
                finished = 1
            elif kind == 3:
                binding = environment
                while binding >= 0 and binding_names[binding] != payload:
                    binding = binding_parents[binding]
                if binding < 0:
                    error = 2
                else:
                    result = binding_values[binding]
                finished = 1
            elif kind == 4:
                new_kind = 3
                new_first = node_index
                new_environment = environment
                finished = 1
            else:
                frame_phases[frame_index] = 1
                next_node = node_left[node_index]
                pending = 1
                if kind == 8:
                    binding_names[binding_count] = payload % 8
                    binding_values[binding_count] = 0
                    binding_parents[binding_count] = environment
                    binding_count += 1
                    binding_names[binding_count] = quotient(payload, 8)
                    binding_values[binding_count] = 0
                    binding_parents[binding_count] = binding_count - 1
                    binding_count += 1
                    next_environment = binding_count - 1
                    frame_local_environments[frame_index] = next_environment
    elif phase == 1:
        frame_phases[frame_index] = 2
        if kind == 6:
            binding_names[binding_count] = payload
            binding_values[binding_count] = result
            binding_parents[binding_count] = environment
            next_environment = binding_count
            binding_count += 1
            next_node = node_right[node_index]
            pending = 1
        elif kind == 7:
            binding = environment
            while binding >= 0 and binding_names[binding] != payload:
                binding = binding_parents[binding]
            if binding < 0:
                error = 2
            else:
                binding_values[binding] = result
                result = 0
            finished = 1
        elif kind == 8:
            local_environment = frame_local_environments[frame_index]
            binding_values[local_environment - 1] = result
            next_environment = local_environment
            next_node = node_right[node_index]
            pending = 1
        elif kind == 10 or kind == 11:
            if value_kinds[result] != 5:
                error = 3
            elif kind == 10:
                result = value_first[result]
            else:
                result = value_second[result]
            finished = 1
        elif kind == 12:
            if heap_count == 32:
                error = 4
            else:
                heap_values[heap_count] = result
                new_kind = 4
                new_first = heap_count
                heap_count += 1
            finished = 1
        elif kind == 13:
            if value_kinds[result] != 4:
                error = 3
            else:
                result = heap_values[value_first[result]]
            finished = 1
        elif kind == 15:
            if value_kinds[result] != 1:
                error = 3
            else:
                next_node = node_extra[node_index]
                if value_first[result] == 1:
                    next_node = node_right[node_index]
                pending = 1
        elif kind == 17:
            trace_values[trace_count] = result
            trace_count += 1
            finished = 1
        elif kind == 23:
            if value_kinds[result] != 1:
                error = 3
            else:
                new_kind = 1
                new_first = 1 - value_first[result]
            finished = 1
        else:
            frame_saved_values[frame_index] = result
            next_node = node_right[node_index]
            pending = 1
    elif phase == 2:
        frame_phases[frame_index] = 3
        left_value = frame_saved_values[frame_index]
        right_value = result
        if kind == 6 or kind == 15 or kind == 16:
            finished = 1
        elif kind == 8:
            local_environment = frame_local_environments[frame_index]
            binding_values[local_environment] = result
            next_environment = local_environment
            next_node = node_extra[node_index]
            pending = 1
        elif kind == 5:
            if value_kinds[left_value] != 3:
                error = 3
            else:
                lambda_node = value_first[left_value]
                binding_names[binding_count] = node_payloads[lambda_node]
                binding_values[binding_count] = right_value
                binding_parents[binding_count] = value_environments[left_value]
                next_environment = binding_count
                binding_count += 1
                next_node = node_left[lambda_node]
                pending = 1
        elif kind == 9:
            new_size = 1 + value_sizes[left_value] + value_sizes[right_value]
            if new_size > 63:
                error = 5
            else:
                new_kind = 5
                new_first = left_value
                new_second = right_value
            finished = 1
        elif kind == 14:
            if value_kinds[left_value] != 4:
                error = 3
            else:
                heap_values[value_first[left_value]] = right_value
                result = 0
            finished = 1
        else:
            if value_kinds[left_value] != 0 or value_kinds[right_value] != 0:
                error = 3
            else:
                left_number = value_first[left_value]
                right_number = value_first[right_value]
                new_kind = 0
                if kind == 18:
                    new_first = max(-1000, min(1000, left_number + right_number))
                elif kind == 19:
                    new_first = max(-1000, min(1000, left_number - right_number))
                elif kind == 20:
                    new_first = max(-1000, min(1000, left_number * right_number))
                elif kind == 21:
                    new_kind = 1
                    if left_number < right_number:
                        new_first = 1
                elif kind == 22:
                    new_kind = 1
                    if left_number == right_number:
                        new_first = 1
            finished = 1
    else:
        finished = 1
    if new_kind >= 0:
        value_kinds[value_count] = new_kind
        value_first[value_count] = new_first
        value_second[value_count] = new_second
        value_environments[value_count] = new_environment
        value_sizes[value_count] = new_size
        result = value_count
        value_count += 1
    if finished == 1:
        frame_count -= 1
    if pending == 1 and error == 0:
        frame_nodes[frame_count] = next_node
        frame_environments[frame_count] = next_environment
        frame_phases[frame_count] = 0
        frame_saved_values[frame_count] = 0
        frame_local_environments[frame_count] = 0
        frame_count += 1
if error == 0:
    emit("OK")
else:
    emit("ERROR")
    if error == 1:
        emit("FUEL")
    elif error == 2:
        emit("UNBOUND")
    elif error == 3:
        emit("TYPE")
    elif error == 4:
        emit("HEAP")
    else:
        emit("VALUE")
print_stack = [0] * 64
print_count = 0
if error == 0:
    print_stack[0] = result
    print_count = 1
section = 0
trace_index = 0
heap_index = 0
while section < 3:
    while print_count > 0:
        print_count -= 1
        print_value = print_stack[print_count]
        print_kind = value_kinds[print_value]
        if print_kind == 0:
            emit("I")
            emit_number(value_first[print_value])
        elif print_kind == 1:
            emit("B")
            emit_number(value_first[print_value])
        elif print_kind == 2:
            emit("U")
        elif print_kind == 3:
            emit("C")
            emit_number(value_first[print_value])
        elif print_kind == 4:
            emit("R")
            emit_number(value_first[print_value])
        else:
            emit("P")
            print_stack[print_count] = value_second[print_value]
            print_count += 1
            print_stack[print_count] = value_first[print_value]
            print_count += 1
    if section == 0:
        emit("F")
        emit_number(fuel)
        emit("T")
        emit_number(trace_count)
        section = 1
    elif section == 1:
        if trace_index < trace_count:
            print_stack[0] = trace_values[trace_index]
            print_count = 1
            trace_index += 1
        else:
            emit("H")
            emit_number(heap_count)
            section = 2
    else:
        if heap_index < heap_count:
            emit_number(heap_index)
            print_stack[0] = heap_values[heap_index]
            print_count = 1
            heap_index += 1
        else:
            section = 3
'''

CONTRACT = '''# Legacy lexical interpreter API

The entire module exposes `solve(line)` through the fixed language-specific runner.
One valid input line produces exactly one output line. Calls have independent state.
This is a small interpreter, with no compiler, host execution, external I/O, or
implicit standard library. All application programs are data interpreted by it.

Input is space-separated decimal integers: `N F`, then N records of five integers
`opcode payload child-a child-b child-c`. N is 1..48; F is 0..300. Root is N-1.
Node IDs are zero-based record positions. Every child precedes its parent. Unused
child fields are -1. Every nonroot node has exactly one parent: one tree, no shared
AST nodes, no cycles or unreachable records. Only the following shapes are valid.
Zero payload is required except where the table specifies another domain.

| opcode | expression | payload | children |
|---|---|---|---|
|0|integer|-1000..1000|none|
|1|boolean|0 false, 1 true|none|
|2|unit|0|none|
|3|variable|name 0..7|none|
|4|lambda|parameter name 0..7|body|
|5|application|0|function, argument|
|6|lexical let|name 0..7|initializer, body|
|7|binding assignment|name 0..7|new value|
|8|two-function recursive group|a+8*b, distinct names a,b in 0..7|first lambda, second lambda, body|
|9|pair|0|first, second|
|10|first projection|0|pair|
|11|second projection|0|pair|
|12|allocate reference|0|initial value|
|13|read reference|0|reference|
|14|write reference|0|reference, new value|
|15|conditional|0|condition, consequent, alternative|
|16|sequence|0|first, second|
|17|EMIT|0|value|
|18|add|0|left, right|
|19|subtract|0|left, right|
|20|multiply|0|left, right|
|21|integer less-than|0|left, right|
|22|integer equality|0|left, right|
|23|boolean negation|0|value|

Recursive RHS nodes must both be direct lambdas. All other syntactically valid
expressions are permitted, including unbound variables, type errors, diverging
applications, and assignments changing a binding's value type. Invalid encodings
are outside the API domain; there is no malformed-input recovery obligation.

Evaluation is lexical and eager, strictly left-to-right. Both operands of every
binary operation, including application/write/arithmetic, are evaluated before
checking operand types. Earlier failures stop evaluation immediately. `let`
evaluates its initializer in the old environment, then introduces a new mutable
binding for its body. Assignment searches the nearest lexical binding, evaluates
its RHS first, then replaces that binding's value and returns unit. Lambdas capture
the existing mutable bindings, not copies of their values. Each call introduces
a fresh parameter binding in the captured environment, so escaping closures and
independent factory calls work. Function arguments are evaluated in the caller.
The recursive group creates both fresh bindings before evaluating first lambda,
then second lambda, then body in that shared environment. Either function can call
or assign either group binding. Parameters can shadow group or outer names.

Conditional checks for a boolean and evaluates exactly the chosen branch. Sequence
returns its second value. EMIT appends its operand's value to the visible trace and
returns that same value. Pairs are immutable and projections return a component.
Reference allocation uses the next identity 0..31, with no deallocation or reuse;
read returns its stored value; write replaces it and returns unit. A 33rd allocation
fails after its initializer's effects. Reference IDs remain stable through aliasing
and closure calls. Binding allocation IDs are private and never rendered.
Arithmetic requires two integers and clamps each result to [-1000,1000]. Less-than
and equality require integers and return booleans. No implicit coercions exist;
equality of booleans, pairs, references and closures is unsupported. Negation
requires a boolean. A fully expanded pair value may contain at most 63 constructor
nodes, counting each repeated occurrence (each scalar, closure or reference counts
as one; a pair counts as one plus both sizes). Pair construction that would exceed
63 fails after evaluating both components. This bounds complete output, including
programs that duplicate a previously constructed pair. Reference contents and
closure environments do not contribute to a value's size.

Fuel is language semantics: each attempted expression entry consumes one unit
before any expression effects. Entering an expression with zero fuel fails without
consuming anything further. Each recursive RHS lambda is entered and charged like
any other lambda. Returning from an expression, creating bindings, checking types,
and rendering output consume no fuel. Fuel exhaustion is deterministic, including
for nonterminating recursion. At most 300 expression entries occur per call.

Output is whitespace-separated canonical text. A successful computation begins
`OK <value>`; a failure begins `ERROR <reason>`. Both continue with `F <remaining>
T <emission-count> <each emitted value in order> H <allocated-reference-count>
<id> <current value> ...`, listing every heap cell in ascending ID order, including
unreachable cells. No value or heap content is summarized or hashed. Errors preserve
all prior emissions and heap effects, but omit a final result. Reasons are `FUEL`,
`UNBOUND`, `TYPE`, `HEAP`, or `VALUE` with the semantics above. Only the first error
is reported. Result/trace/heap values use this self-delimiting prefix encoding:
`I <integer>`, `B <0-or-1>`, `U`, `C <source-lambda-node-id>`, `R <reference-id>`,
or `P <first-value> <second-value>`. Closure environments are opaque; the source
lambda ID identifies the source expression, and is independent of internal value
or binding allocation. Reference values display their ID, and their contents are
listed separately in the heap. EMIT stores the value at emission time: immutable
pairs/scalars keep their contents, while an emitted R continues to denote that
stable identity; the final heap displays the final contents. The canonical output
is below 100 KiB for the stated bounds. Native code has no runtime authoring
machinery dependency, and all generated program execution is networkless Docker.
'''


def baseline_inputs():
    """Every constructor and state-array purpose has a reachable retained witness."""
    records = []
    def retain(name, tree, fuel=120, expected=None):
        line = encode(tree,fuel)
        actual = oracle(line)
        if expected is not None and actual != expected:
            raise AssertionError((name,expected,actual))
        records.append({"id":name,"input":line,"expected":actual,"hand_checked":expected is not None})
    retain("integer-negative",integer(-17),5,"OK I -17 F 4 T 0 H 0")
    retain("boolean-false",boolean(False),5,"OK B 0 F 4 T 0 H 0")
    retain("unit-value",unit(),5,"OK U F 4 T 0 H 0")
    retain("zero-fuel",integer(1),0,"ERROR FUEL F 0 T 0 H 0")
    retain("exact-fuel",add(integer(2),integer(3)),3,"OK I 5 F 0 T 0 H 0")
    retain("fuel-before-right-emission",add(emit(integer(2)),emit(integer(3))),3,"ERROR FUEL F 0 T 1 I 2 H 0")
    retain("add-saturation",add(integer(999),integer(9)),10,"OK I 1000 F 7 T 0 H 0")
    retain("subtract-saturation",subtract(integer(-999),integer(9)),10,"OK I -1000 F 7 T 0 H 0")
    retain("multiply-saturation",multiply(integer(-41),integer(31)),10,"OK I -1000 F 7 T 0 H 0")
    retain("nested-arithmetic",add(multiply(integer(13),integer(-7)),subtract(integer(20),integer(3))))
    retain("less-than",less(integer(-1),integer(0)),10,"OK B 1 F 7 T 0 H 0")
    retain("integer-equality",equal(integer(7),integer(7)),10,"OK B 1 F 7 T 0 H 0")
    retain("boolean-negation",negate(boolean(True)),10,"OK B 0 F 8 T 0 H 0")
    retain("lazy-consequent",choose(boolean(True),emit(integer(8)),variable(7)),10,"OK I 8 F 6 T 1 I 8 H 0")
    retain("lazy-alternative",choose(boolean(False),variable(7),integer(9)),10,"OK I 9 F 7 T 0 H 0")
    retain("nested-pair",pair(integer(1),pair(boolean(True),unit())),10,"OK P I 1 P B 1 U F 5 T 0 H 0")
    retain("first-projection",first(pair(integer(7),integer(8))),10,"OK I 7 F 6 T 0 H 0")
    retain("second-projection",second(pair(unit(),boolean(True))),10,"OK B 1 F 6 T 0 H 0")
    retain("identity-call",call(function(0,variable(0)),integer(6)),10,"OK I 6 F 6 T 0 H 0")
    retain("returned-lambda-id",function(0,variable(0)),10,"OK C 1 F 9 T 0 H 0")
    retain("lexical-shadowing",bind(0,integer(1),bind(1,function(2,variable(0)),bind(0,integer(7),call(variable(1),integer(0))))))
    retain("captured-mutable-binding",bind(0,integer(1),bind(1,function(2,variable(0)),sequence(set_binding(0,integer(9)),call(variable(1),integer(0))))),40,"OK I 9 F 29 T 0 H 0")
    retain("escaping-closure",call(call(function(0,function(1,add(variable(0),variable(1)))),integer(12)),integer(7)))
    retain("independent-factory-environments",bind(0,function(1,function(2,sequence(set_binding(1,add(variable(1),integer(1))),variable(1)))),bind(3,call(variable(0),integer(10)),bind(4,call(variable(0),integer(20)),pair(call(variable(3),unit()),call(variable(4),unit()))))))
    retain("nearest-binding-assignment",bind(0,integer(2),sequence(bind(0,integer(3),set_binding(0,integer(9))),variable(0))),20,"OK I 2 F 12 T 0 H 0")
    retain("assignment-changes-value-kind",bind(0,integer(2),sequence(set_binding(0,pair(unit(),boolean(True))),second(variable(0)))))
    retain("argument-is-eager",call(function(0,integer(7)),emit(integer(2))),20,"OK I 7 F 15 T 1 I 2 H 0")
    retain("binary-effects-left-to-right",pair(emit(integer(1)),emit(integer(2))),20,"OK P I 1 I 2 F 15 T 2 I 1 I 2 H 0")
    retain("reference-read",read_reference(reference(integer(11))),10,"OK I 11 F 7 T 0 H 1 0 I 11")
    retain("reference-alias-write",bind(0,reference(integer(1)),bind(1,variable(0),sequence(write_reference(variable(1),integer(9)),pair(read_reference(variable(0)),variable(1))))))
    retain("source-visible-allocation-order",pair(reference(emit(integer(10))),reference(emit(integer(20)))),20,"OK P R 0 R 1 F 13 T 2 I 10 I 20 H 2 0 I 10 1 I 20")
    retain("heap-reference-cycle",bind(0,reference(unit()),sequence(write_reference(variable(0),variable(0)),variable(0))))
    retain("heap-retains-unreachable-cells",sequence(reference(integer(1)),sequence(reference(boolean(True)),unit())),20,"OK U F 13 T 0 H 2 0 I 1 1 B 1")
    retain("trace-pair-and-final-reference-state",bind(0,reference(integer(1)),sequence(emit(pair(variable(0),read_reference(variable(0)))),sequence(write_reference(variable(0),integer(7)),read_reference(variable(0))))))
    retain("closure-reference-mutation",bind(0,reference(integer(3)),bind(1,function(2,write_reference(variable(0),variable(2))),sequence(call(variable(1),integer(8)),read_reference(variable(0))))))
    countdown = function(2,choose(less(variable(2),integer(1)),integer(0),add(integer(1),call(variable(0),subtract(variable(2),integer(1))))))
    retain("recursive-countdown",recursive(0,1,countdown,function(2,unit()),call(variable(0),integer(8))),200)
    even = function(2,choose(equal(variable(2),integer(0)),boolean(True),call(variable(1),subtract(variable(2),integer(1)))))
    odd = function(2,choose(equal(variable(2),integer(0)),boolean(False),call(variable(0),subtract(variable(2),integer(1)))))
    retain("mutual-recursive-parity",recursive(0,1,even,odd,pair(call(variable(0),integer(5)),call(variable(1),integer(6)))),250)
    retain("escaping-recursive-closure",call(recursive(0,1,even,odd,variable(0)),integer(4)),150)
    retain("recursive-binding-is-mutable",recursive(0,1,function(2,call(variable(1),variable(2))),function(2,integer(3)),sequence(set_binding(1,function(2,integer(8))),call(variable(0),unit()))))
    retain("recursive-parameter-shadows-group",recursive(0,1,function(0,variable(0)),function(1,variable(1)),call(variable(0),integer(17))))
    retain("divergent-mutual-recursion-fuel",recursive(0,1,function(2,call(variable(1),variable(2))),function(2,call(variable(0),variable(2))),call(variable(0),unit())),300)
    retain("unbound-variable",variable(7),10,"ERROR UNBOUND F 9 T 0 H 0")
    retain("assignment-rhs-before-unbound-error",set_binding(7,emit(reference(integer(9)))),10,"ERROR UNBOUND F 6 T 1 R 0 H 1 0 I 9")
    retain("application-evaluates-argument-before-type-error",call(integer(3),emit(reference(integer(9)))),10,"ERROR TYPE F 5 T 1 R 0 H 1 0 I 9")
    retain("arithmetic-evaluates-right-before-type-error",add(boolean(False),emit(integer(9))),10,"ERROR TYPE F 6 T 1 I 9 H 0")
    retain("condition-type-error-skips-both-branches",choose(integer(1),emit(integer(2)),emit(integer(3))),10,"ERROR TYPE F 8 T 0 H 0")
    retain("projection-type-error",first(unit()),10,"ERROR TYPE F 8 T 0 H 0")
    retain("reference-read-type-error",read_reference(integer(0)),10,"ERROR TYPE F 8 T 0 H 0")
    retain("reference-write-type-error-after-rhs",write_reference(unit(),emit(integer(5))),10,"ERROR TYPE F 6 T 1 I 5 H 0")
    retain("negation-type-error",negate(integer(0)),10,"ERROR TYPE F 8 T 0 H 0")
    retain("equality-is-integer-only",equal(boolean(True),boolean(True)),10,"ERROR TYPE F 7 T 0 H 0")
    double_pair = function(2,choose(less(variable(2),integer(1)),variable(3),sequence(set_binding(3,pair(variable(3),variable(3))),call(variable(0),subtract(variable(2),integer(1))))))
    retain("expanded-pair-limit",bind(3,integer(0),recursive(0,1,double_pair,function(2,unit()),call(variable(0),integer(6)))),300)
    allocate = function(2,choose(less(variable(2),integer(1)),unit(),sequence(reference(variable(2)),sequence(reference(variable(2)),call(variable(0),subtract(variable(2),integer(1)))))))
    retain("reference-allocation-limit",recursive(0,1,allocate,function(2,unit()),call(variable(0),integer(17))),300)
    retain("all-thirty-two-references",recursive(0,1,allocate,function(2,unit()),call(variable(0),integer(16))),300)
    expanded = emit(variable(0))
    for _ in range(5):
        expanded = bind(0,pair(variable(0),variable(0)),expanded)
    expanded = bind(0,integer(-1000),expanded)
    # 24 construction/body nodes plus 24 source EMIT wrappers: exact AST bound.
    for _ in range(24): expanded = emit(expanded)
    retain("forty-eight-nodes-full-sixty-three-node-values",expanded,300)
    retain("heap-stores-escaping-closure",bind(0,reference(call(function(1,function(2,variable(1))),integer(12))),call(read_reference(variable(0)),integer(0))))
    retain("callee-value-precedes-argument-binding-mutation",bind(0,function(1,integer(7)),call(variable(0),set_binding(0,function(1,integer(9))))))
    return records


def random_inputs(count=500):
    """Seeded QA includes ill-typed/escaping/effectful and recursive runtime paths."""
    rng = random.Random(SEED)
    lines = []
    def term(depth):
        if depth == 0:
            return rng.choice([integer(rng.randint(-1000,1000)),boolean(rng.choice([0,1])),unit(),variable(rng.randrange(8))])
        selection = rng.randrange(24)
        name = rng.randrange(8)
        if selection < 4: return term(0)
        if selection == 4: return function(name,term(depth-1))
        if selection == 5: return call(term(depth-1),term(depth-1))
        if selection == 6: return bind(name,term(depth-1),term(depth-1))
        if selection == 7: return set_binding(name,term(depth-1))
        if selection == 8:
            return recursive(0,1,function(2,term(depth-1)),function(3,term(depth-1)),term(depth-1))
        if selection == 9: return pair(term(depth-1),term(depth-1))
        if selection == 10: return first(term(depth-1))
        if selection == 11: return second(term(depth-1))
        if selection == 12: return reference(term(depth-1))
        if selection == 13: return read_reference(term(depth-1))
        if selection == 14: return write_reference(term(depth-1),term(depth-1))
        if selection == 15: return choose(term(depth-1),term(depth-1),term(depth-1))
        if selection == 16: return sequence(term(depth-1),term(depth-1))
        if selection == 17: return emit(term(depth-1))
        if selection == 23: return negate(term(depth-1))
        return expression(selection,0,term(depth-1),term(depth-1))
    for index in range(count):
        if index % 5 == 0:
            first_name,second_name = rng.sample(range(8),2)
            parameter = rng.choice([name for name in range(8) if name not in (first_name,second_name)])
            terminal = rng.choice([integer(rng.randrange(-9,10)),boolean(rng.choice([0,1])),reference(integer(rng.randrange(-9,10)))])
            first_body = choose(less(variable(parameter),integer(1)),terminal,sequence(emit(variable(parameter)),call(variable(second_name),subtract(variable(parameter),integer(1)))))
            second_body = choose(less(variable(parameter),integer(1)),terminal,call(variable(first_name),subtract(variable(parameter),integer(1))))
            tree = recursive(first_name,second_name,function(parameter,first_body),function(parameter,second_body),call(variable(first_name),integer(rng.randrange(14))))
        elif index % 5 == 1:
            tree = bind(0,reference(integer(rng.randrange(-50,51))),bind(1,function(2,sequence(write_reference(variable(0),add(read_reference(variable(0)),variable(2))),read_reference(variable(0)))),pair(emit(call(variable(1),integer(rng.randrange(-50,51)))),call(variable(1),integer(rng.randrange(-50,51))))))
        elif index % 5 == 2:
            tree = bind(0,integer(rng.randrange(-50,51)),bind(1,function(2,sequence(set_binding(0,add(variable(0),variable(2))),function(3,variable(0)))),bind(4,call(variable(1),integer(rng.randrange(-50,51))),sequence(call(variable(1),integer(rng.randrange(-50,51))),call(variable(4),unit())))))
        else:
            tree = term(3)
        line = encode(tree,rng.randrange(301))
        lines.append({"id":f"random-{index:04d}","input":line,"expected":oracle(line)})
    return lines


def artifacts():
    files = {"API.md":CONTRACT,"baseline.json":json.dumps(baseline_inputs(),indent=2)+"\n","random-qa.json":json.dumps(random_inputs(),indent=2)+"\n"}
    for language in ("python","javascript","rust","c"):
        manifest = dict(SUPPORT["MANIFESTS"][language])
        manifest["task"] = "legacy-lexical-interpreter"
        runner = SUPPORT["RUNNERS"][language]
        files[f"{language}/{manifest['source']}"] = SUPPORT["NativeEmitter"](PROGRAM,language).emit()
        files[f"{language}/{runner['name']}"] = runner["source"]
        files[f"{language}/manifest.json"] = json.dumps(manifest,indent=2)+"\n"
    return files


def write_artifacts():
    for name,source in artifacts().items():
        target = LEGACY / name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(source)


def verify_docker():
    from langbench.execution.sandbox import DockerSandbox
    sandbox = DockerSandbox("langbench-runtime:pilot")
    cases = baseline_inputs() + random_inputs()
    result = {"image":sandbox.image,"baseline_cases":len(baseline_inputs()),"random_cases":len(random_inputs()),"languages":{}}
    for language in ("python","javascript","rust","c"):
        manifest = json.loads((LEGACY / language / "manifest.json").read_text())
        with tempfile.TemporaryDirectory(prefix="langbench-legacy-") as directory:
            workspace = Path(directory)
            for filename in (manifest["source"],SUPPORT["RUNNERS"][language]["name"]):
                (workspace / filename).write_bytes((LEGACY / language / filename).read_bytes())
            if manifest["build"]:
                build = sandbox.run(workspace,manifest["build"],timeout=40)
                if build.status != "exited" or build.exit_code != 0:
                    raise AssertionError((language,"build",build))
            checks = 0
            maximum_seconds = 0
            # Stay below the sandbox's aggregate 128 KiB capture bound per batch.
            for start in range(0,len(cases),50):
                batch = cases[start:start+50]
                observed = sandbox.run(workspace,manifest["run"],"\n".join(case["input"] for case in batch)+"\n",timeout=10)
                if observed.status != "exited" or observed.exit_code != 0:
                    raise AssertionError((language,"run",start,observed))
                lines = observed.stdout.splitlines()
                if len(lines) != len(batch):
                    raise AssertionError((language,"line-count",start,len(lines),len(batch),observed.stderr))
                for case,actual in zip(batch,lines):
                    if actual != case["expected"]:
                        raise AssertionError((language,case["id"],case["expected"],actual))
                    checks += 1
                maximum_seconds = max(maximum_seconds,observed.seconds)
            result["languages"][language] = {"checks":checks,"maximum_batch_seconds":maximum_seconds,"status":"passed"}
    return result


def freeze_receipt(validation):
    hashes = {}
    for name in artifacts():
        hashes[name] = hashlib.sha256((LEGACY / name).read_bytes()).hexdigest()
    hashes["test_contract.py"] = hashlib.sha256((LEGACY / "test_contract.py").read_bytes()).hexdigest()
    author_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    provenance = {
        "artifact":"genuine existing lexical interpreter, descriptive identifiers only",
        "authorship":"One delegated Codex agent authored only the legacy module/oracle/artifacts before any future change request was provided to this agent.",
        "authoring_source":"../legacy_author.py","authoring_sha256":author_hash,
        "emitter":"../native.py","emitter_sha256":hashlib.sha256((ROOT / "native.py").read_bytes()).hexdigest(),
        "oracle":"Recursive direct evaluator over immutable value objects, captured dictionaries of mutable binding boxes, and a separate list reference store; generated native code uses integer handles and an explicit continuation machine.",
        "shared_origin_limitation":"Oracle and native semantics share the same author/specification; different representations are not independent authorship or proof of correctness.",
        "independent_review":{"status":"PASS","scope":"Read-only separate-agent review of PROGRAM, oracle, API, all 57 baseline witnesses, continuation phases, 24 opcodes, lexical capture/mutation, recursion, error order, serialization and array/output bounds.","generated_execution":"Reviewer executed no generated sources on host or elsewhere; four-language Docker verification was performed by the author.","boundary_witnesses":"48 AST nodes; 63-constructor result and 25 complete emissions; 32 references; escaping heap closure; callee captured before argument mutation."},
        "seed":SEED,"random_qa_cases":500,"model_api_calls":0,"generated_execution":"DockerSandbox only, network=none; no host execution",
        "tdd":{"red_command":"uv run python catalogs/compiler-v5/legacy/test_contract.py","red":"Missing legacy_author.py raised FileNotFoundError before implementation.","green":"Same focused command passes the retained captured-mutable-binding hand witness."},
        "validation":validation,"sha256":hashes,
        "native_source_bytes":{name:len((LEGACY / name).read_bytes()) for name in hashes if name.endswith(("solution.py","solution.mjs","solution.rs","solution.h"))},
        "freeze":"Native source, runner, API, cases, author and retained witness bytes frozen at this receipt; no future change request or feature scaffold is present."
    }
    (LEGACY / "provenance.json").write_text(json.dumps(provenance,indent=2)+"\n")
    return provenance


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--verify",action="store_true")
    args = parser.parse_args()
    if args.write: write_artifacts()
    if args.check:
        for name,expected in artifacts().items():
            if (LEGACY / name).read_text() != expected:
                raise AssertionError(f"legacy artifact drift: {name}")
        receipt = LEGACY / "provenance.json"
        if receipt.exists() and not args.verify:
            frozen = json.loads(receipt.read_text())
            for name,digest in frozen["sha256"].items():
                if hashlib.sha256((LEGACY / name).read_bytes()).hexdigest() != digest:
                    raise AssertionError(f"frozen legacy hash drift: {name}")
            if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != frozen["authoring_sha256"]:
                raise AssertionError("frozen authoring hash drift")
            if hashlib.sha256((ROOT / "native.py").read_bytes()).hexdigest() != frozen["emitter_sha256"]:
                raise AssertionError("frozen emitter hash drift")
        print("Legacy byte regeneration: PASS")
    if args.verify:
        verification = verify_docker()
        provenance = freeze_receipt(verification)
        print(json.dumps({"validation":verification,"authoring_sha256":provenance["authoring_sha256"],"source_sha256":{name:digest for name,digest in provenance["sha256"].items() if name.endswith((".py",".mjs",".rs",".h"))}},indent=2))


if __name__ == "__main__": main()
