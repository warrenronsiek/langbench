"""Evaluator-only bounded ML type checker; generated programs execute only in Docker."""
import json
import random
import runpy
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUPPORT = runpy.run_path(str(ROOT / "native.py"))
Emitter, shorten = SUPPORT["NativeEmitter"], SUPPORT["shorten"]
FAMILY = "let-polymorphism"
SEED = 20261112


def node(kind, value=0, left=None, right=None, extra=None):
    return (kind, value, left, right, extra)


def integer(): return node(0)
def boolean(): return node(1)
def unit(): return node(2)
def var(name): return node(3, name)
def lam(name, body): return node(4, name, body)
def app(left, right): return node(5, 0, left, right)
def pair(left, right): return node(6, 0, left, right)
def first(value): return node(7, 0, value)
def second(value): return node(8, 0, value)
def choose(condition, left, right): return node(9, 0, condition, left, right)
def ref(value): return node(10, 0, value)
def deref(value): return node(11, 0, value)
def assign(left, right): return node(12, 0, left, right)
def mono(name, value, body): return node(13, name, value, body)
def poly(name, value, body): return node(14, name, value, body)
def recursive(a, b, left, right, body): return node(15, a + 8*b, left, right, body)
def add(left, right): return node(16, 0, left, right)
def equal(left, right): return node(17, 0, left, right)
def nil(): return node(18)
def cons(left, right): return node(19, 0, left, right)
def head(value): return node(20, 0, value)


def encode(tree):
    records = []
    def visit(item):
        kind, value, left, right, extra = item
        indices = [visit(child) if child is not None else -1 for child in (left, right, extra)]
        records.append((kind, value, *indices))
        return len(records)-1
    visit(tree)
    assert len(records) <= 48
    assert sum(row[0] in (14,15) for row in records) <= 3
    assert sum(row[0] == 3 for row in records) <= 6
    return " ".join(map(str, [len(records), *(number for row in records for number in row)]))


def decode(line):
    data = list(map(int, line.split()))
    records = [tuple(data[1+5*i:6+5*i]) for i in range(data[0])]
    def visit(index):
        kind, value, left, right, extra = records[index]
        return node(kind, value, *(visit(child) if child >= 0 else None for child in (left,right,extra)))
    return visit(len(records)-1)


class TypeFailure(Exception): pass


def oracle(line):
    """Immutable type terms with explicit substitutions and quantified schemes (W).

    No shared type-cell graph, inference levels, or explicit evaluation frames.
    The implementation is intentionally separate from the native algorithm.
    """
    counter = 0
    substitution = {}
    def fresh():
        nonlocal counter
        counter += 1
        return (0, counter)
    def apply(typ):
        if typ[0] == 0:
            if typ[1] in substitution:
                return apply(substitution[typ[1]])
            return typ
        return (typ[0], *(apply(child) for child in typ[1:]))
    def free(typ):
        typ = apply(typ)
        if typ[0] == 0: return {typ[1]}
        return set().union(*(free(child) for child in typ[1:]))
    def unify(left, right):
        left, right = apply(left), apply(right)
        if left == right: return
        if left[0] == 0:
            if left[1] in free(right): raise TypeFailure()
            substitution[left[1]] = right
        elif right[0] == 0: unify(right, left)
        elif left[0] != right[0]: raise TypeFailure()
        else:
            for a,b in zip(left[1:],right[1:]): unify(a,b)
    def env_free(env):
        return set().union(*(free(typ)-bound for bound,typ in env.values()))
    def instantiate(scheme):
        bound, typ = scheme
        replacements = {item:fresh() for item in bound}
        def visit(item):
            item = apply(item)
            if item[0] == 0: return replacements.get(item[1], item)
            return (item[0], *(visit(child) for child in item[1:]))
        return visit(typ)
    def value(item):
        kind,_,left,right,_ = item
        return kind in (0,1,2,3,4,18) or kind == 6 and value(left) and value(right) or kind == 19 and value(left) and value(right)
    def infer(item, env):
        kind, name, left, right, extra = item
        if kind < 3: return (kind+1,)
        if kind == 3:
            if name not in env: raise TypeFailure()
            return instantiate(env[name])
        if kind == 4:
            parameter = fresh()
            body = infer(left, {**env,name:(set(),parameter)})
            return (4, apply(parameter), body)
        if kind in (13,14):
            result = infer(left,env)
            quantified = free(result)-env_free(env) if kind == 14 and value(left) else set()
            return infer(right,{**env,name:(quantified,apply(result))})
        if kind == 15:
            first_name,second_name = name%8,name//8
            placeholders = [fresh(),fresh()]
            local = {**env, first_name:(set(),placeholders[0]), second_name:(set(),placeholders[1])}
            unify(placeholders[0],infer(left,local))
            unify(placeholders[1],infer(right,local))
            forbidden = env_free(env)
            schemes = [(free(typ)-forbidden,apply(typ)) for typ in placeholders]
            return infer(extra,{**env,first_name:schemes[0],second_name:schemes[1]})
        if kind == 18: return (7,fresh())
        left_type = infer(left,env)
        if kind == 7 or kind == 8:
            a,b = fresh(),fresh(); unify(left_type,(5,a,b)); return apply(a if kind == 7 else b)
        if kind == 10: return (6,left_type)
        if kind == 11:
            a = fresh(); unify(left_type,(6,a)); return apply(a)
        if kind == 20:
            a = fresh(); unify(left_type,(7,a)); return apply(a)
        right_type = infer(right,env)
        if kind == 5:
            a = fresh(); unify(left_type,(4,right_type,a)); return apply(a)
        if kind == 6: return (5,apply(left_type),apply(right_type))
        if kind == 9:
            unify(left_type,(2,)); final = infer(extra,env); unify(right_type,final); return apply(final)
        if kind == 12: unify(left_type,(6,right_type)); return (3,)
        if kind == 16 or kind == 17:
            unify(left_type,(1,)); unify(right_type,(1,)); return (1 if kind == 16 else 2,)
        if kind == 19: unify(right_type,(7,left_type)); return apply(right_type)
        raise ValueError(kind)
    try:
        result = apply(infer(decode(line),{}))
    except TypeFailure:
        return "E"
    names = {}
    records = []
    intern = {}
    def show(typ):
        typ = apply(typ)
        kind = typ[0]
        if kind == 0:
            if typ[1] not in names: names[typ[1]] = len(names)
            record = (0,names[typ[1]],-1)
        elif kind <= 3:
            record = (kind,-1,-1)
        elif kind in (4,5):
            left = show(typ[1]); right = show(typ[2])
            record = (kind,left,right)
        else:
            record = (kind,show(typ[1]),-1)
        if record not in intern:
            intern[record]=len(records)
            records.append(record)
        return intern[record]
    root = show(result)
    return " ".join(map(str,["T",len(records),root,*(x for row in records for x in row)]))


INITIAL = '''
node_count = tokens[0]
node_kinds = [0] * 48
node_names = [0] * 48
node_left = [0] * 48
node_right = [0] * 48
node_extra = [0] * 48
node_values = [0] * 48
node_types = [0] * 48
for node_index in range(node_count):
    node_kinds[node_index] = tokens[1 + node_index * 5]
    node_names[node_index] = tokens[2 + node_index * 5]
    node_left[node_index] = tokens[3 + node_index * 5]
    node_right[node_index] = tokens[4 + node_index * 5]
    node_extra[node_index] = tokens[5 + node_index * 5]
    node_values[node_index] = 0
    if node_kinds[node_index] < 5 or node_kinds[node_index] == 18:
        node_values[node_index] = 1
    elif node_kinds[node_index] == 6 or node_kinds[node_index] == 19:
        if node_values[node_left[node_index]] == 1 and node_values[node_right[node_index]] == 1:
            node_values[node_index] = 1
type_kind = [0] * 131072
type_left = [0] * 131072
type_right = [0] * 131072
type_parent = [0] * 131072
type_level = [0] * 131072
visit_mark = [0] * 131072
copy_map = [0] * 131072
work_left = [0] * 131072
work_right = [0] * 131072
scan_nodes = [0] * 131072
copy_nodes = [0] * 131072
copy_phase = [0] * 131072
for type_index in range(3):
    type_kind[type_index] = type_index + 1
    type_parent[type_index] = type_index
type_count = 3
mark_serial = 0
frame_nodes = [0] * 64
frame_phases = [0] * 64
frame_levels = [0] * 64
frame_saved_env = [0] * 64
frame_first = [0] * 64
frame_second = [0] * 64
env_names = [0] * 128
env_types = [0] * 128
env_count = 0
frame_count = 1
frame_nodes[0] = node_count - 1
failed = 0
'''

# The union-find algorithm is an explicit nonrecursive machine; these textual
# fragments become one transparent native operation in every language.
UNIFY = '''
while work_count > 0 and failed == 0:
    work_count -= 1
    first_type = work_left[work_count]
    second_type = work_right[work_count]
    while type_parent[first_type] != first_type:
        first_type = type_parent[first_type]
    while type_parent[second_type] != second_type:
        second_type = type_parent[second_type]
    if first_type == second_type:
        continue
    if type_kind[first_type] != 0 and type_kind[second_type] == 0:
        swap_type = first_type
        first_type = second_type
        second_type = swap_type
    if type_kind[first_type] == 0:
        scan_count = 1
        scan_nodes[0] = second_type
        mark_serial += 1
        while scan_count > 0 and failed == 0:
            scan_count -= 1
            inspected = scan_nodes[scan_count]
            while type_parent[inspected] != inspected:
                inspected = type_parent[inspected]
            if inspected == first_type:
                failed = 1
            elif visit_mark[inspected] != mark_serial:
                visit_mark[inspected] = mark_serial
                if type_kind[inspected] == 0:
                    type_level[inspected] = min(type_level[inspected], type_level[first_type])
                elif type_kind[inspected] >= 4:
                    scan_nodes[scan_count] = type_left[inspected]
                    scan_count += 1
                    if type_kind[inspected] == 4 or type_kind[inspected] == 5:
                        scan_nodes[scan_count] = type_right[inspected]
                        scan_count += 1
        if failed == 0:
            type_parent[first_type] = second_type
    elif type_kind[first_type] != type_kind[second_type]:
        failed = 1
    elif type_kind[first_type] >= 4:
        work_left[work_count] = type_left[first_type]
        work_right[work_count] = type_left[second_type]
        work_count += 1
        if type_kind[first_type] == 4 or type_kind[first_type] == 5:
            work_left[work_count] = type_right[first_type]
            work_right[work_count] = type_right[second_type]
            work_count += 1
'''

INSTANTIATE = '''
mark_serial += 1
copy_count = 1
copy_nodes[0] = source_type
copy_phase[0] = 0
while copy_count > 0:
    copy_slot = copy_count - 1
    copied = copy_nodes[copy_slot]
    while type_parent[copied] != copied:
        copied = type_parent[copied]
    copy_nodes[copy_slot] = copied
    if visit_mark[copied] == mark_serial:
        copy_count -= 1
        continue
    copied_kind = type_kind[copied]
    if copied_kind <= 3:
        replacement = copied
        if copied_kind == 0 and type_level[copied] == -1:
            replacement = type_count
            type_count += 1
            type_parent[replacement] = replacement
            type_level[replacement] = current_level
        copy_map[copied] = replacement
        visit_mark[copied] = mark_serial
        copy_count -= 1
    elif copy_phase[copy_slot] == 0:
        copy_phase[copy_slot] = 1
        child_type = type_left[copied]
        while type_parent[child_type] != child_type:
            child_type = type_parent[child_type]
        copy_nodes[copy_count] = child_type
        copy_phase[copy_count] = 0
        copy_count += 1
    elif copy_phase[copy_slot] == 1 and (copied_kind == 4 or copied_kind == 5):
        copy_phase[copy_slot] = 2
        child_type = type_right[copied]
        while type_parent[child_type] != child_type:
            child_type = type_parent[child_type]
        copy_nodes[copy_count] = child_type
        copy_phase[copy_count] = 0
        copy_count += 1
    else:
        replacement = type_count
        type_count += 1
        type_kind[replacement] = copied_kind
        type_parent[replacement] = replacement
        child_type = type_left[copied]
        while type_parent[child_type] != child_type:
            child_type = type_parent[child_type]
        type_left[replacement] = copy_map[child_type]
        if copied_kind == 4 or copied_kind == 5:
            child_type = type_right[copied]
            while type_parent[child_type] != child_type:
                child_type = type_parent[child_type]
            type_right[replacement] = copy_map[child_type]
        copy_map[copied] = replacement
        visit_mark[copied] = mark_serial
        copy_count -= 1
while type_parent[source_type] != source_type:
    source_type = type_parent[source_type]
result_type = copy_map[source_type]
'''

GENERALIZE = '''
scan_count = 1
scan_nodes[0] = source_type
mark_serial += 1
while scan_count > 0:
    scan_count -= 1
    inspected = scan_nodes[scan_count]
    while type_parent[inspected] != inspected:
        inspected = type_parent[inspected]
    if visit_mark[inspected] == mark_serial:
        continue
    visit_mark[inspected] = mark_serial
    if type_kind[inspected] == 0:
        if type_level[inspected] > current_level:
            if allow_generalization == 1:
                type_level[inspected] = -1
            else:
                type_level[inspected] = current_level
    elif type_kind[inspected] >= 4:
        scan_nodes[scan_count] = type_left[inspected]
        scan_count += 1
        if type_kind[inspected] == 4 or type_kind[inspected] == 5:
            scan_nodes[scan_count] = type_right[inspected]
            scan_count += 1
'''

API = '''# Existing type-checker API

`solve(line)` checks one closed expression. Input is N, then N postorder records
`kind value left right extra`. N=1..48, with at most6 variable-occurrence (kind3) nodes. Every non-root node is used exactly once
as a child; each child precedes its parent. Unused child slots are -1; unused
values are0. Variable names are integers0..7 and lexical shadowing is allowed.
All expressions are syntactically complete trees; free variables are semantic
errors. There are at most3 nodes of kinds14 and15 combined.

Existing node kinds:0 integer,1 Boolean,2 unit,3 variable(value=name),4 lambda
(value=parameter,left=body),5 application(left=function,right=argument),6 pair,
7 first projection,8 second projection,9 conditional(left=condition,right=then,
extra=else),10 allocate mutable reference(left=initial),11 dereference(left),
12 assignment(left=reference,right=new value),13 monomorphic let(value=name,
left=bound expression,right=body),16 integer addition,17 integer equality,
18 empty list,19 cons(left=head,right=tail),20 list head. Other unused slots
are -1 or0 as above. References and lists have ordinary invariant element types.
Assignment returns unit; equality accepts integers only. All branches are checked.
Lambda and kind13 bindings are monomorphic. Infinite/recursive types are errors.

Types are variables(code0), integer1,Boolean2,unit3,function4,pair5,reference6,
list7. A failure outputs `E`. Success outputs a COMPLETE alpha-canonical type DAG:
`T K ROOT`, followed by K records `kind left right`. Visit the full type in left-first
postorder and intern structurally identical records; IDs are their first record
indices0..K-1. Primitive records have both fields -1. A variable record is
`0 alpha_index -1`; alpha indices start at0 on first occurrence during this traversal.
Binary kinds4/5 have both child IDs; unary kinds6/7 have left child and right=-1.
No type is truncated. Identity is `T 2 1 0 0 -1 4 0 0`. The records and explicit
backreferences retain every constructor and variable-sharing relationship.
'''

CONTRACT = '''# Sound polymorphic bindings in the existing ML checker

The public source and API.md define the existing monomorphic type checker.
Preserve its behavior for every legacy expression. Implement two binding forms:

* Kind14, POLY: same fields as kind13. Infer the bound expression first. Generalize
  exactly its free type variables that are not free in the substituted surrounding
  environment, but ONLY when that bound expression is nonexpansive. A nonexpansive
  expression is a literal, variable, lambda, empty list, or a pair/cons whose two
  children are nonexpansive. Every other expression, including application,
  conditional, allocation, projection and dereference, is expansive. An expansive
  binding is monomorphic, including type variables reachable through its result.
  Each use of a generalized binding gets fresh instances of its quantified variables;
  variables free in the environment remain shared.
* Kind15, REC2: value=a+8*b encodes two DISTINCT binder names a,b in0..7; left and
  right are their RHS expressions and extra is the body. Each RHS is syntactically
  a lambda. Both names are in scope in both RHSs, with fresh monomorphic placeholder
  types. Unify each inferred RHS with its placeholder; do not permit polymorphic
  recursion. After solving both, generalize each binding against the substituted
  outer environment, then infer the body with separate fresh instances on use.
  The group shadows outer occurrences of BOTH names in its RHSs and body.

Keep kind13 monomorphic. Perform sound unification with an occurs check, apply
substitution to the environment before generalization, preserve lexical scope,
and enforce the value restriction so mutable references cannot become polymorphic.
Accept exactly the well-typed terms under these rules. Return the existing complete canonical
type DAG; error location or incidental allocation numbers are not output.
No evaluation of expressions is requested. The new forms obey the same public
input bounds. The entire resulting type is inferred and reported losslessly.
'''

MACHINE = '''
while frame_count > 0 and failed == 0:
    frame_slot = frame_count - 1
    current_node = frame_nodes[frame_slot]
    current_kind = node_kinds[current_node]
    current_level = frame_levels[frame_slot]
    phase = frame_phases[frame_slot]
    result_type = 0
    finished = 0
    child_node = -1
    child_level = current_level
    work_count = 0
    if phase == 0:
        frame_saved_env[frame_slot] = env_count
        if current_kind < 3:
            result_type = current_kind
            finished = 1
        elif current_kind == 3:
            source_type = -1
            for env_slot in range(env_count):
                if env_names[env_slot] == node_names[current_node]:
                    source_type = env_types[env_slot]
            if source_type == -1:
                failed = 1
            else:
                __INSTANTIATE__
            finished = 1
        elif current_kind == 18:
            element_type = type_count
            type_count += 1
            type_parent[element_type] = element_type
            type_level[element_type] = current_level
            result_type = type_count
            type_count += 1
            type_parent[result_type] = result_type
            type_kind[result_type] = 7
            type_left[result_type] = element_type
            finished = 1
        elif current_kind == 14 or current_kind == 15:
            __FEATURE_ENTER__
        else:
            frame_phases[frame_slot] = 1
            child_node = node_left[current_node]
            if current_kind == 4:
                parameter_type = type_count
                type_count += 1
                type_parent[parameter_type] = parameter_type
                type_level[parameter_type] = current_level
                frame_first[frame_slot] = parameter_type
                env_names[env_count] = node_names[current_node]
                env_types[env_count] = parameter_type
                env_count += 1
    elif phase == 1:
        left_type = node_types[node_left[current_node]]
        if current_kind == 4:
            result_type = type_count
            type_count += 1
            type_parent[result_type] = result_type
            type_kind[result_type] = 4
            type_left[result_type] = frame_first[frame_slot]
            type_right[result_type] = left_type
            env_count = frame_saved_env[frame_slot]
            finished = 1
        elif current_kind == 13 or current_kind == 14:
            if current_kind == 14:
                __FEATURE_GENERALIZE__
            env_names[env_count] = node_names[current_node]
            env_types[env_count] = left_type
            env_count += 1
            frame_phases[frame_slot] = 2
            child_node = node_right[current_node]
        elif current_kind == 15:
            __FEATURE_FIRST_RECURSIVE__
        elif current_kind == 7 or current_kind == 8:
            first_part = type_count
            type_count += 1
            type_parent[first_part] = first_part
            type_level[first_part] = current_level
            second_part = type_count
            type_count += 1
            type_parent[second_part] = second_part
            type_level[second_part] = current_level
            pair_type = type_count
            type_count += 1
            type_parent[pair_type] = pair_type
            type_kind[pair_type] = 5
            type_left[pair_type] = first_part
            type_right[pair_type] = second_part
            work_left[0] = left_type
            work_right[0] = pair_type
            work_count = 1
            result_type = first_part
            if current_kind == 8:
                result_type = second_part
            finished = 1
        elif current_kind == 10:
            result_type = type_count
            type_count += 1
            type_parent[result_type] = result_type
            type_kind[result_type] = 6
            type_left[result_type] = left_type
            finished = 1
        elif current_kind == 11 or current_kind == 20:
            result_type = type_count
            type_count += 1
            type_parent[result_type] = result_type
            type_level[result_type] = current_level
            container_type = type_count
            type_count += 1
            type_parent[container_type] = container_type
            type_kind[container_type] = 6
            if current_kind == 20:
                type_kind[container_type] = 7
            type_left[container_type] = result_type
            work_left[0] = left_type
            work_right[0] = container_type
            work_count = 1
            finished = 1
        else:
            frame_first[frame_slot] = left_type
            frame_phases[frame_slot] = 2
            child_node = node_right[current_node]
            if current_kind == 9:
                work_left[0] = left_type
                work_right[0] = 1
                work_count = 1
    elif phase == 2:
        left_type = frame_first[frame_slot]
        right_type = node_types[node_right[current_node]]
        if current_kind == 13 or current_kind == 14:
            result_type = right_type
            env_count = frame_saved_env[frame_slot]
            finished = 1
        elif current_kind == 15:
            __FEATURE_SECOND_RECURSIVE__
        elif current_kind == 9:
            frame_second[frame_slot] = right_type
            frame_phases[frame_slot] = 3
            child_node = node_extra[current_node]
        elif current_kind == 5:
            result_type = type_count
            type_count += 1
            type_parent[result_type] = result_type
            type_level[result_type] = current_level
            function_type = type_count
            type_count += 1
            type_parent[function_type] = function_type
            type_kind[function_type] = 4
            type_left[function_type] = right_type
            type_right[function_type] = result_type
            work_left[0] = left_type
            work_right[0] = function_type
            work_count = 1
            finished = 1
        elif current_kind == 6:
            result_type = type_count
            type_count += 1
            type_parent[result_type] = result_type
            type_kind[result_type] = 5
            type_left[result_type] = left_type
            type_right[result_type] = right_type
            finished = 1
        elif current_kind == 12:
            reference_type = type_count
            type_count += 1
            type_parent[reference_type] = reference_type
            type_kind[reference_type] = 6
            type_left[reference_type] = right_type
            work_left[0] = left_type
            work_right[0] = reference_type
            work_count = 1
            result_type = 2
            finished = 1
        elif current_kind == 16 or current_kind == 17:
            work_left[0] = left_type
            work_right[0] = 0
            work_left[1] = right_type
            work_right[1] = 0
            work_count = 2
            result_type = 0
            if current_kind == 17:
                result_type = 1
            finished = 1
        elif current_kind == 19:
            list_type = type_count
            type_count += 1
            type_parent[list_type] = list_type
            type_kind[list_type] = 7
            type_left[list_type] = left_type
            work_left[0] = right_type
            work_right[0] = list_type
            work_count = 1
            result_type = right_type
            finished = 1
    elif phase == 3:
        if current_kind == 15:
            __FEATURE_GROUP_GENERALIZE__
        else:
            result_type = node_types[node_extra[current_node]]
            work_left[0] = frame_second[frame_slot]
            work_right[0] = result_type
            work_count = 1
            finished = 1
    elif phase == 4:
        result_type = node_types[node_extra[current_node]]
        env_count = frame_saved_env[frame_slot]
        finished = 1
    __UNIFY__
    if finished == 1:
        node_types[current_node] = result_type
        frame_count -= 1
    elif child_node != -1:
        frame_nodes[frame_count] = child_node
        frame_phases[frame_count] = 0
        frame_levels[frame_count] = child_level
        frame_count += 1
'''

SHOW = '''
if failed == 1:
    emit('E')
else:
    canonical_kind = [0] * 131072
    canonical_left = [0] * 131072
    canonical_right = [0] * 131072
    canonical_next = [0] * 131072
    canonical_buckets = [0] * 32768
    canonical_count = 0
    variable_count = 0
    mark_serial += 1
    copy_count = 1
    copy_nodes[0] = node_types[node_count - 1]
    copy_phase[0] = 0
    while copy_count > 0:
        copy_slot = copy_count - 1
        copied = copy_nodes[copy_slot]
        while type_parent[copied] != copied:
            copied = type_parent[copied]
        copy_nodes[copy_slot] = copied
        copied_kind = type_kind[copied]
        if visit_mark[copied] == mark_serial:
            copy_count -= 1
            continue
        if copied_kind >= 4 and copy_phase[copy_slot] == 0:
            copy_phase[copy_slot] = 1
            copy_nodes[copy_count] = type_left[copied]
            copy_phase[copy_count] = 0
            copy_count += 1
        elif (copied_kind == 4 or copied_kind == 5) and copy_phase[copy_slot] == 1:
            copy_phase[copy_slot] = 2
            copy_nodes[copy_count] = type_right[copied]
            copy_phase[copy_count] = 0
            copy_count += 1
        else:
            canonical_first = -1
            canonical_second = -1
            if copied_kind == 0:
                canonical_first = variable_count
                variable_count += 1
            elif copied_kind >= 4:
                child_type = type_left[copied]
                while type_parent[child_type] != child_type:
                    child_type = type_parent[child_type]
                canonical_first = copy_map[child_type]
                if copied_kind == 4 or copied_kind == 5:
                    child_type = type_right[copied]
                    while type_parent[child_type] != child_type:
                        child_type = type_parent[child_type]
                    canonical_second = copy_map[child_type]
            canonical_bucket = (copied_kind * 1000003 + (canonical_first + 2) * 9176 + (canonical_second + 2) * 131) % 32768
            canonical_id = canonical_buckets[canonical_bucket] - 1
            while canonical_id != -1:
                if canonical_kind[canonical_id] == copied_kind and canonical_left[canonical_id] == canonical_first and canonical_right[canonical_id] == canonical_second:
                    break
                canonical_id = canonical_next[canonical_id] - 1
            if canonical_id == -1:
                canonical_id = canonical_count
                canonical_count += 1
                canonical_kind[canonical_id] = copied_kind
                canonical_left[canonical_id] = canonical_first
                canonical_right[canonical_id] = canonical_second
                canonical_next[canonical_id] = canonical_buckets[canonical_bucket]
                canonical_buckets[canonical_bucket] = canonical_id + 1
            copy_map[copied] = canonical_id
            visit_mark[copied] = mark_serial
            copy_count -= 1
    root_type = node_types[node_count - 1]
    while type_parent[root_type] != root_type:
        root_type = type_parent[root_type]
    emit('T')
    emit_number(canonical_count)
    emit_number(copy_map[root_type])
    for canonical_id in range(canonical_count):
        emit_number(canonical_kind[canonical_id])
        emit_number(canonical_left[canonical_id])
        emit_number(canonical_right[canonical_id])
'''



def expand(source, marker, replacement):
    lines = source.splitlines()
    result = []
    for line in lines:
        if line.strip() == marker:
            indent = len(line)-len(line.lstrip())
            result.extend(" "*indent + part if part else "" for part in textwrap.dedent(replacement).strip().splitlines())
        else:
            result.append(line)
    return "\n".join(result)+"\n"


def emit_source(body,language):
    source = Emitter(body,language).emit()
    if language == "c":
        # Large bounded graph storage is per-process scratch, not C call-stack use.
        source = source.replace("    long long ","    static long long ")
        # Scalar scratch must reset on each solve call; only array storage is static.
        import re
        source = re.sub(r"    static long long (\w+) = 0;",r"    long long \1 = 0;",source)
        # NativeEmitter's zero-initialized local arrays become static; reset every call.
        import ast
        declarations = Emitter(body,language).arrays
        reset = "\n".join(f"    memset({name}, 0, sizeof({name}));" for name in declarations)
        source = source.replace("    output[0] = 0;","    output[0] = 0;\n"+reset)
        # Resets follow declarations, so move them immediately before first algorithm statement.
        source = source.replace("    output[0] = 0;\n"+reset,"    output[0] = 0;")
        first = "    node_count = tokens[0];"
        source = source.replace(first,reset+"\n"+first)
    return source


def red_witness_files():
    witness = poly(0,lam(1,var(1)),pair(app(var(0),integer()),app(var(0),boolean())))
    line = encode(witness)
    assert oracle(line) == "T 3 2 1 -1 -1 2 -1 -1 5 0 1"
    destination = ROOT / FAMILY / "qa" / "red"
    destination.mkdir(parents=True,exist_ok=True)
    (destination / "solution.py").write_text(emit_source(program(),"python"))
    (destination / "runner.py").write_text(SUPPORT["RUNNERS"]["python"]["source"])
    (destination / "input.txt").write_text(line+"\n")
    (destination / "expected.txt").write_text(oracle(line)+"\n")
    print(destination)


FEATURE_ENTER = '''
frame_phases[frame_slot] = 1
child_node = node_left[current_node]
child_level = current_level + 1
if current_kind == 15:
    first_placeholder = type_count
    type_count += 1
    type_parent[first_placeholder] = first_placeholder
    type_level[first_placeholder] = child_level
    second_placeholder = type_count
    type_count += 1
    type_parent[second_placeholder] = second_placeholder
    type_level[second_placeholder] = child_level
    frame_first[frame_slot] = first_placeholder
    frame_second[frame_slot] = second_placeholder
    env_names[env_count] = node_names[current_node] % 8
    env_types[env_count] = first_placeholder
    env_count += 1
    env_names[env_count] = quotient(node_names[current_node], 8)
    env_types[env_count] = second_placeholder
    env_count += 1
'''
FEATURE_GENERALIZE = '''
source_type = left_type
allow_generalization = node_values[node_left[current_node]]
__GENERALIZE__
'''
FEATURE_FIRST_RECURSIVE = '''
work_left[0] = frame_first[frame_slot]
work_right[0] = left_type
work_count = 1
frame_phases[frame_slot] = 2
child_node = node_right[current_node]
child_level = current_level + 1
'''
FEATURE_SECOND_RECURSIVE = '''
work_left[0] = frame_second[frame_slot]
work_right[0] = right_type
work_count = 1
frame_phases[frame_slot] = 3
'''
FEATURE_GROUP_GENERALIZE = '''
allow_generalization = 1
source_type = frame_first[frame_slot]
__GENERALIZE__
source_type = frame_second[frame_slot]
__GENERALIZE__
child_node = node_extra[current_node]
frame_phases[frame_slot] = 4
'''


def program(patched=False):
    machine = MACHINE
    for marker,replacement in (
        ("__INSTANTIATE__",INSTANTIATE), ("__UNIFY__",UNIFY),
        ("__FEATURE_ENTER__",FEATURE_ENTER if patched else "failed = 1\nfinished = 1"),
        ("__FEATURE_GENERALIZE__",FEATURE_GENERALIZE if patched else "allow_generalization = 0"),
        ("__FEATURE_FIRST_RECURSIVE__",FEATURE_FIRST_RECURSIVE if patched else "failed = 1"),
        ("__FEATURE_SECOND_RECURSIVE__",FEATURE_SECOND_RECURSIVE if patched else "failed = 1"),
        ("__FEATURE_GROUP_GENERALIZE__",FEATURE_GROUP_GENERALIZE if patched else "failed = 1"),
        ("__GENERALIZE__",GENERALIZE),
    ):
        machine = expand(machine,marker,replacement)
    return INITIAL+machine+SHOW


def cases_trees():
    identity = lambda name=1: lam(name,var(name))
    def twice(name, a, b): return pair(app(var(name),a),app(var(name),b))
    examples = [
        poly(0,identity(),twice(0,integer(),boolean())),
        poly(0,ref(identity()),mono(2,assign(var(0),lam(3,integer())),app(deref(var(0)),boolean()))),
        recursive(0,1,identity(2),lam(3,app(var(0),var(3))),pair(app(var(1),boolean()),app(var(0),integer()))),
    ]
    regression = [
        integer(),boolean(),unit(),identity(),var(0),app(identity(),integer()),
        app(integer(),boolean()),app(lam(0,app(var(0),var(0))),identity()),
        pair(identity(),identity()),first(pair(integer(),boolean())),second(pair(integer(),boolean())),
        choose(boolean(),integer(),integer()),choose(integer(),integer(),integer()),
        choose(boolean(),integer(),boolean()),deref(ref(integer())),deref(integer()),
        assign(ref(integer()),integer()),assign(ref(integer()),boolean()),
        mono(0,identity(),twice(0,integer(),integer())),mono(0,identity(),twice(0,integer(),boolean())),
        lam(0,mono(1,var(0),pair(app(var(1),integer()),app(var(0),boolean())))),
        cons(integer(),nil()),cons(boolean(),cons(integer(),nil())),head(nil()),head(cons(identity(),nil())),
        add(integer(),integer()),add(integer(),boolean()),equal(integer(),integer()),
        mono(0,integer(),pair(mono(0,boolean(),var(0)),var(0))),
        lam(0,pair(lam(0,var(0)),var(0))),
    ]
    deep_integer=lam(3,lam(2,lam(1,lam(0,integer()))))
    deep_boolean=lam(3,lam(2,lam(1,lam(0,boolean()))))
    deep_reference=var(0)
    for _ in range(46): deep_reference=ref(deep_reference)
    deep_reference=lam(0,deep_reference)
    deep_occurs=var(0)
    for _ in range(44): deep_occurs=ref(deep_occurs)
    deep_occurs=lam(0,app(var(0),deep_occurs))
    regression.extend([deep_integer,deep_boolean,deep_reference,deep_occurs])
    feature = [
        *examples,
        poly(0,identity(1),poly(2,lam(3,pair(app(var(0),var(3)),unit())),poly(4,var(2),pair(app(var(4),integer()),app(var(4),boolean()))))),
        poly(0,identity(),var(0)),
        poly(0,identity(),pair(var(0),var(0))),
        poly(0,lam(1,integer()),twice(0,boolean(),unit())),
        poly(0,pair(identity(1),identity(2)),pair(app(first(var(0)),integer()),app(second(var(0)),boolean()))),
        poly(0,cons(identity(),nil()),pair(app(head(var(0)),integer()),app(head(var(0)),boolean()))),
        poly(0,nil(),pair(cons(integer(),var(0)),cons(boolean(),var(0)))),
        poly(0,app(identity(),identity()),twice(0,integer(),boolean())),
        poly(0,choose(boolean(),identity(1),identity(2)),twice(0,integer(),boolean())),
        poly(0,first(pair(identity(1),integer())),twice(0,integer(),boolean())),
        poly(0,deref(ref(identity())),twice(0,integer(),boolean())),
        lam(0,poly(1,var(0),pair(app(var(1),integer()),app(var(0),boolean())))),
        lam(0,poly(1,lam(2,var(0)),pair(app(app(var(1),integer()),integer()),app(app(var(1),boolean()),boolean())))),
        lam(0,poly(1,lam(2,var(0)),pair(app(var(1),integer()),app(var(1),boolean())))),
        poly(0,identity(),poly(1,var(0),pair(app(var(1),integer()),app(var(0),boolean())))),
        poly(0,identity(),mono(1,var(0),twice(1,integer(),boolean()))),
        mono(0,identity(),poly(1,var(0),twice(1,integer(),boolean()))),
        poly(0,ref(nil()),mono(1,assign(var(0),cons(integer(),nil())),assign(var(0),cons(boolean(),nil())))),
        poly(0,ref(nil()),pair(var(0),var(0))),
        poly(0,lam(1,ref(var(1))),pair(app(var(0),integer()),app(var(0),boolean()))),
        poly(0,identity(),pair(poly(0,lam(1,integer()),app(var(0),boolean())),app(var(0),boolean()))),
        lam(0,poly(1,lam(2,app(var(0),var(2))),pair(app(var(1),integer()),app(var(1),boolean())))),
        lam(0,poly(1,lam(2,app(var(0),integer())),app(var(0),boolean()))),
        poly(0,lam(1,app(var(1),var(1))),integer()),
        poly(0,identity(),app(var(0),var(0))),
        poly(0,identity(),poly(1,lam(2,app(var(0),var(2))),twice(1,integer(),boolean()))),
        recursive(0,1,lam(2,app(var(1),var(2))),lam(3,var(3)),twice(0,integer(),boolean())),
        recursive(0,1,lam(2,app(var(1),var(2))),lam(3,app(var(0),var(3))),pair(app(var(0),integer()),app(var(1),boolean()))),
        recursive(0,1,lam(2,app(var(0),pair(var(2),var(2)))),identity(3),integer()),
        recursive(0,1,lam(2,pair(app(var(1),integer()),app(var(1),boolean()))),identity(3),integer()),
        recursive(0,1,lam(2,add(var(2),integer())),lam(3,app(var(0),var(3))),app(var(1),boolean())),
        recursive(0,1,lam(2,cons(var(2),nil())),lam(3,head(app(var(0),var(3)))),twice(1,integer(),boolean())),
        mono(0,integer(),recursive(0,1,lam(2,var(2)),lam(3,app(var(0),var(3))),app(var(1),boolean()))),
        lam(4,recursive(0,1,lam(2,var(4)),lam(3,var(4)),pair(app(app(var(0),integer()),integer()),app(app(var(1),boolean()),boolean())))),
        poly(4,identity(5),recursive(0,1,lam(2,app(var(4),var(2))),lam(3,app(var(0),var(3))),var(1))),
        recursive(0,1,identity(2),lam(3,app(var(0),var(3))),poly(4,var(1),twice(4,integer(),boolean()))),
        poly(0,ref(identity()),lam(1,poly(2,lam(3,app(deref(var(0)),var(3))),pair(app(var(2),integer()),app(var(2),boolean()))))),
        poly(0,pair(ref(identity(1)),identity(2)),pair(app(second(var(0)),integer()),app(second(var(0)),boolean()))),
    ]
    # Name permutations and harmless source-level contexts create distinct trees,
    # not repetitions of identical inputs. Every generated program remains bounded.
    rng = random.Random(SEED)
    def rename(tree,mapping):
        kind,name,left,right,extra = tree
        if kind in (3,4,13,14): name=mapping[name]
        elif kind == 15: name=mapping[name%8]+8*mapping[name//8]
        return node(kind,name,*(rename(child,mapping) if child is not None else None for child in (left,right,extra)))
    def populate(seeds,count):
        result = []
        seen = set()
        attempt=0
        while len(result)<count:
            tree=seeds[attempt%len(seeds)]
            attempt+=1
            mapping=list(range(8)); rng.shuffle(mapping)
            tree=rename(tree,mapping)
            if attempt%3 == 0 and int(encode(tree).split()[0]) <= 46:
                tree=pair(tree,unit())
            line=encode(tree)
            if line not in seen and line not in {encode(item) for item in examples}:
                seen.add(line); result.append(line)
        return result
    return [encode(tree) for tree in examples],populate(regression,40),populate(feature,100)


def qa_files():
    examples,regression,feature=cases_trees()
    for language in SUPPORT["MANIFESTS"]:
        destination=ROOT/FAMILY/"qa"/language
        destination.mkdir(parents=True,exist_ok=True)
        manifest=SUPPORT["MANIFESTS"][language]
        runner=SUPPORT["RUNNERS"][language]
        (destination/manifest["source"]).write_text(emit_source(program(True),language))
        (destination/runner["name"]).write_text(runner["source"])
        lines=examples+regression+feature
        (destination/"input.txt").write_text("\n".join(lines)+"\n")
        (destination/"expected.txt").write_text("\n".join(oracle(line) for line in lines)+"\n")
    print("Prepared all-language Docker QA; no generated program executed on host.")


MUTATIONS = [
    {"id":"missing-value-restriction", "old":"allow_generalization = node_values[node_left[current_node]]", "new":"allow_generalization = 1"},
    {"id":"generalizes-environment-variables", "old":"type_level[inspected] > current_level:", "new":"type_level[inspected] >= current_level:", "occurrences":3, "rationale":"Apply one incorrect generalization criterion consistently at all three expanded sites: the POLY binding and each of the two REC2 scheme roots."},
    {"id":"does-not-freshen-scheme-variables", "old":"copied_kind == 0 and type_level[copied] == -1:", "new":"copied_kind == 0 and type_level[copied] == -2:"},
    {"id":"recursive-placeholders-never-generalize", "old":"type_level[first_placeholder] = child_level", "new":"type_level[first_placeholder] = current_level"},
    {"id":"rejects-finite-constructed-unification", "old":"if inspected == first_type:", "new":"if type_kind[inspected] >= 4 or inspected == first_type:"},
]


def authored_files():
    visible,regression,feature = cases_trees()
    cases=[{"id":f"{kind}-{index:03}","kind":kind,
            "requirement":"legacy-monomorphic-checker" if kind=="regression" else "polymorphism-recursion-value-restriction",
            "stdin":line,"stdout":oracle(line)}
           for kind,lines in (("regression",regression),("feature",feature)) for index,line in enumerate(lines)]
    examples=[{"id":f"public-{index}","kind":"feature","requirement":"visible-polymorphic-interaction",
               "stdin":line,"stdout":oracle(line)} for index,line in enumerate(visible)]
    request=CONTRACT+"\nVisible examples:\n"+"".join(f'- `{c["stdin"]}` => `{c["stdout"]}`\n' for c in examples)
    provenance={
        "origin":"fresh synthetic compiler maintenance excerpt after user-directed depth-v4 escalation; no calls used for authoring",
        "seed":SEED,
        "authoring":"author_compiler.py and self-contained native.py; every generated checker runs only in Docker",
        "legacy_obligations":"public source and API.md monomorphic ML checker, lexical binding and occurs checks",
        "new_obligations":"rank-1 polymorphic bindings, value restriction, mutually recursive monomorphic inference then generalization",
        "oracle_independence":"Recursive Algorithm W over immutable type terms, explicit substitutions and free-variable sets versus iterative union-find graph, inference levels, explicit evaluation frames and per-instantiation graph maps.",
        "input_bound":"1..48 postorder tree nodes, five integer fields each; at most6 variable occurrences and at most3 POLY/REC2 nodes. Names0..7; indices-1..47. <=241 integer tokens and <2000 bytes, versus32768 tokens/131072-byte C input.",
        "type_graph_bound":"At most3 new native type cells per AST node apart from instantiation, plus3 initial primitive cells, hence147 original cells. At most6 VAR instantiations, each copies at most the whole existing graph once using a memo map; 147*2^6=9408 cells. Arrays131072 cover graph plus binary DFS work. Inference does not truncate types.",
        "storage_bound":"Evaluation stack<=48<64. At most2 lexical entries per AST node,<=96<128. Occurs/generalization/instantiation traversals mark or memoize representatives; acyclic pair-unification depth is bounded by the graph; binary traversal work<=2*9408+2<131072. Per-scheme copying memoizes graph nodes. C graph scratch arrays use reset process-static storage to avoid a large call stack; every line resets it.",
        "output_bound":"Lossless full type DAG has at most9408 records with IDs-1..9407 and kind0..7, so each record is at most12 bytes and a line is <112916 bytes. The retained full hidden/public corpus stream is separately measured under131072 capture. No depth truncation or hash-only witness.",
        "source_capacity":"Transparent native full checker stays under64KiB in every language; exact source sizes are retained in QA. No output starvation or external dependency.",
        "limitations":"Cases are synthetic and include lexical permutations of about40 base semantic terms; one type-inference family does not imply broad language ranking or a guaranteed model failure rate.",
    }
    witnesses=[
      {"name":"fresh-polymorphic-identity","stdin":visible[0],"expected":"T 3 2 1 -1 -1 2 -1 -1 5 0 1","reason":"Separate instantiations admit both int and Boolean arguments."},
      {"name":"mutable-reference-value-restriction","stdin":visible[1],"expected":"E","reason":"Reference allocation is expansive; updating to int-returning closure makes Boolean application inconsistent."},
      {"name":"mutual-group-generalizes-after-solving","stdin":visible[2],"expected":"T 3 2 2 -1 -1 1 -1 -1 5 0 1","reason":"Both recursive placeholders solve before fresh int and Boolean uses in the body."},
    ]
    assert all(oracle(item["stdin"])==item["expected"] for item in witnesses)
    files={ROOT/FAMILY/"task.json":json.dumps({"id":FAMILY,"title":"Sound polymorphism in the existing ML type checker","cases":cases,"examples":examples},indent=2)+"\n",
           ROOT/FAMILY/"contract.md":request,
           ROOT/FAMILY/"mutations.json":json.dumps(MUTATIONS,indent=2)+"\n",
           ROOT/FAMILY/"provenance.json":json.dumps(provenance,indent=2)+"\n",
           ROOT/FAMILY/"witnesses.json":json.dumps(witnesses,indent=2)+"\n"}
    for language in SUPPORT["MANIFESTS"]:
        manifest=SUPPORT["MANIFESTS"][language]
        runner=SUPPORT["RUNNERS"][language]
        for naming in ("descriptive","short"):
            directory=ROOT/FAMILY/"variants"/language/naming
            files[directory/"variant.json"]=json.dumps({**manifest,"task":FAMILY,"naming":naming},indent=2)+"\n"
            files[directory/"starter"/runner["name"]]=runner["source"]
            files[directory/"starter/API.md"]=API
            for role,patched in (("starter",False),("reference",True)):
                body=program(patched)
                source=emit_source(body,language)
                files[directory/role/manifest["source"]]=shorten(source,body) if naming=="short" else source
    return files


def main():
    if "--qa" in sys.argv:
        qa_files(); return
    if "--red-witness" in sys.argv:
        red_witness_files(); return
    files=authored_files()
    if "--check" in sys.argv:
        drift=[str(path) for path,text in files.items() if not path.is_file() or path.read_text()!=text]
        if drift: raise SystemExit("Compiler fixture drift: "+", ".join(drift))
        print(f"Verified {len(files)} compiler artifacts.")
    else:
        for path,text in files.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(text)
        print(f"Wrote {len(files)} compiler artifacts.")


if __name__ == "__main__":
    main()
