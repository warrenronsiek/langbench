"""Evaluator-only closure conversion after the independently frozen legacy interpreter.

The native compiler uses ancestor walks and flat flags; the declarative oracle
uses lexical dictionaries, recursive free sets, and recursive instruction trees.
No generated program is executed by this authoring process; execution is Docker-only.
"""
import ast
import json
import random
import re
import runpy
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
LEGACY=runpy.run_path(str(ROOT/'legacy_author.py'))
SUPPORT=runpy.run_path(str(ROOT/'native.py'))
ABI=runpy.run_path(str(ROOT/'compiler_abi.py'))
OP=ABI['OPCODES']
SEED=20261114


def compile_oracle(line):
    """Independent recursive lexical/declarative compiler with exact canonical IR."""
    root,fuel=LEGACY['decode'](line)
    nodes={}
    def inventory(node):
        nodes[node.identity]=node
        for child in node.children: inventory(child)
    inventory(root)
    lambdas=sorted((node for node in nodes.values() if node.kind==4),key=lambda node:node.identity)
    functions=[(-1,-1,root)]+[(node.identity,3*node.identity,node.children[0]) for node in lambdas]
    fn_index={source:index for index,(source,_,_) in enumerate(functions)}
    binders={}
    resolved={}
    owners={}
    assigned=set()
    parent_functions={0:-1}
    def resolve(node,environment,owner):
        ident,kind,name=node.identity,node.kind,node.payload
        owners[ident]=owner
        if kind in (3,7):
            resolved[ident]=environment.get(name,-1)
            if kind==7 and resolved[ident]>=0: assigned.add(resolved[ident])
        if kind==4:
            child_owner=fn_index[ident]
            parent_functions[child_owner]=owner
            binding=3*ident
            binders[binding]=(child_owner,False)
            resolve(node.children[0],environment|{name:binding},child_owner)
        elif kind==6:
            resolve(node.children[0],environment,owner)
            binding=3*ident
            binders[binding]=(owner,False)
            resolve(node.children[1],environment|{name:binding},owner)
        elif kind==8:
            a,b=3*ident+1,3*ident+2
            binders[a]=(owner,True);binders[b]=(owner,True)
            local=environment|{name%8:a,name//8:b}
            for child in node.children: resolve(child,local,owner)
        else:
            for child in node.children: resolve(child,environment,owner)
    resolve(root,{},0)
    # A lambda's free set is declarative over resolved occurrences in its body,
    # excluding every binder whose owner is inside that lambda's lexical subtree.
    def subtree_functions(owner):
        result={owner}
        for candidate,parent in parent_functions.items():
            if parent==owner: result|=subtree_functions(candidate)
        return result
    def uses(node):
        result={resolved[node.identity]} if node.kind in (3,7) and resolved[node.identity]>=0 else set()
        return result|set().union(*(uses(child) for child in node.children))
    captures={0:[]}
    for index,(_,_,body) in enumerate(functions[1:],1):
        internal=subtree_functions(index)
        captures[index]=sorted(binding for binding in uses(body) if binders[binding][0] not in internal)
    all_captured=set().union(*(set(items) for items in captures.values()))
    boxes={binding:int(recursive or binding in assigned and binding in all_captured) for binding,(_,recursive) in binders.items()}
    locals_={index:sorted(binding for binding,(owner,_) in binders.items() if owner==index) for index in range(len(functions))}
    compiled=[]
    for index,(source,parameter,body) in enumerate(functions):
        code=[]
        def emit(name,arg=0): code.append([OP[name],arg]);return len(code)-1
        def raw(binding):
            if binders[binding][0]==index: emit('RAW_LOCAL',locals_[index].index(binding))
            else: emit('RAW_ENV',captures[index].index(binding))
        def expression(node):
            kind,name=node.kind,node.payload
            emit('TICK',node.identity)
            if kind==0: emit('INT',name)
            elif kind==1: emit('BOOL',name)
            elif kind==2: emit('UNIT')
            elif kind==3:
                binding=resolved[node.identity]
                if binding<0: emit('UNBOUND')
                else:
                    raw(binding)
                    if boxes[binding]: emit('UNBOX')
            elif kind==4:
                child_fn=fn_index[node.identity]
                for binding in captures[child_fn]: raw(binding)
                emit('MAKE_CLOSURE',child_fn)
            elif kind==6:
                expression(node.children[0]);binding=3*node.identity
                if boxes[binding]: emit('BOX')
                emit('STORE_LOCAL',locals_[index].index(binding))
                expression(node.children[1])
            elif kind==7:
                expression(node.children[0]);binding=resolved[node.identity]
                if binding<0: emit('UNBOUND')
                else:
                    if binders[binding][0]==index:
                        emit('STORE_BOX_LOCAL' if boxes[binding] else 'STORE_LOCAL',locals_[index].index(binding))
                    else: emit('STORE_BOX_ENV',captures[index].index(binding))
                    emit('UNIT')
            elif kind==8:
                a,b=3*node.identity+1,3*node.identity+2
                emit('ALLOC_BOX_LOCAL',locals_[index].index(a));emit('ALLOC_BOX_LOCAL',locals_[index].index(b))
                expression(node.children[0]);emit('STORE_BOX_LOCAL',locals_[index].index(a))
                expression(node.children[1]);emit('STORE_BOX_LOCAL',locals_[index].index(b))
                expression(node.children[2])
            elif kind==15:
                expression(node.children[0]);branch=emit('BRANCH_FALSE')
                expression(node.children[1]);jump=emit('JUMP')
                code[branch][1]=len(code);expression(node.children[2]);code[jump][1]=len(code)
            elif kind==16:
                expression(node.children[0]);emit('DROP');expression(node.children[1])
            else:
                for child in node.children: expression(child)
                emit({5:'CALL',9:'PAIR',10:'FIRST',11:'SECOND',12:'REF_NEW',13:'REF_READ',14:'REF_WRITE',17:'EMIT',18:'ADD',19:'SUB',20:'MUL',21:'LT',22:'EQ',23:'NOT'}[kind])
        expression(body);emit('RETURN')
        compiled.append((source,parameter,locals_[index],captures[index],code))
    result=[1,len(nodes),fuel,len(binders),len(compiled)]
    for binding,(owner,_) in sorted(binders.items()): result += [binding,owner,boxes[binding]]
    for source,parameter,local,capture,code in compiled:
        result += [source,parameter,len(local),*local,len(capture),*capture,len(code)]
        for instruction in code: result += instruction
    return ' '.join(map(str,result))


PROGRAM = '''
node_count = tokens[0]
fuel = tokens[1]
node_kind = [0] * 48
node_name = [0] * 48
node_left = [0] * 48
node_right = [0] * 48
node_extra = [0] * 48
node_parent = [0] * 48
node_owner = [0] * 48
node_function = [0] * 48
node_binding = [0] * 48
binding_exists = [0] * 144
binding_owner = [0] * 144
binding_assigned = [0] * 144
binding_captured = [0] * 144
binding_boxed = [0] * 144
function_source = [0] * 49
function_parent = [0] * 49
function_parameter = [0] * 49
function_locals = [0] * 49
function_captures = [0] * 49
function_start = [0] * 49
function_length = [0] * 49
local_slot = [0] * 7056
capture_slot = [0] * 7056
capture_flag = [0] * 7056
code_op = [0] * 1024
code_arg = [0] * 1024
frame_node = [0] * 64
frame_phase = [0] * 64
frame_jump = [0] * 64
frame_end_jump = [0] * 64
for node in range(node_count):
    node_kind[node] = tokens[2 + 5 * node]
    node_name[node] = tokens[3 + 5 * node]
    node_left[node] = tokens[4 + 5 * node]
    node_right[node] = tokens[5 + 5 * node]
    node_extra[node] = tokens[6 + 5 * node]
    node_parent[node] = -1
    node_function[node] = -1
    node_binding[node] = -1
for node in range(node_count):
    if node_left[node] >= 0:
        node_parent[node_left[node]] = node
    if node_right[node] >= 0:
        node_parent[node_right[node]] = node
    if node_extra[node] >= 0:
        node_parent[node_extra[node]] = node
function_count = 1
function_source[0] = -1
function_parameter[0] = -1
function_parent[0] = -1
for node in range(node_count):
    if node_kind[node] == 4:
        node_function[node] = function_count
        function_source[function_count] = node
        function_parameter[function_count] = 3 * node
        function_count += 1
for node in range(node_count):
    ancestor = node_parent[node]
    owner = 0
    while ancestor >= 0:
        if node_kind[ancestor] == 4:
            owner = node_function[ancestor]
            break
        ancestor = node_parent[ancestor]
    node_owner[node] = owner
    if node_kind[node] == 4:
        binding = 3 * node
        binding_exists[binding] = 1
        binding_owner[binding] = node_function[node]
        function_parent[node_function[node]] = owner
    elif node_kind[node] == 6:
        binding = 3 * node
        binding_exists[binding] = 1
        binding_owner[binding] = owner
    elif node_kind[node] == 8:
        binding = 3 * node + 1
        binding_exists[binding] = 1
        binding_exists[binding + 1] = 1
        binding_owner[binding] = owner
        binding_owner[binding + 1] = owner
        binding_boxed[binding] = 1
        binding_boxed[binding + 1] = 1
for node in range(node_count):
    if node_kind[node] != 3 and node_kind[node] != 7:
        continue
    descendant = node
    ancestor = node_parent[node]
    binding = -1
    while ancestor >= 0 and binding == -1:
        if node_kind[ancestor] == 4:
            if node_name[ancestor] == node_name[node]:
                binding = 3 * ancestor
        elif node_kind[ancestor] == 6:
            if descendant == node_right[ancestor] and node_name[ancestor] == node_name[node]:
                binding = 3 * ancestor
        elif node_kind[ancestor] == 8:
            if node_name[ancestor] % 8 == node_name[node]:
                binding = 3 * ancestor + 1
            elif quotient(node_name[ancestor], 8) == node_name[node]:
                binding = 3 * ancestor + 2
        descendant = ancestor
        ancestor = node_parent[ancestor]
    node_binding[node] = binding
    if binding >= 0:
        if node_kind[node] == 7:
            binding_assigned[binding] = 1
        owner = node_owner[node]
        while owner != binding_owner[binding]:
            capture_flag[owner * 144 + binding] = 1
            binding_captured[binding] = 1
            owner = function_parent[owner]
binding_count = 0
for binding in range(144):
    if binding_exists[binding] == 1:
        binding_count += 1
        if binding_assigned[binding] == 1 and binding_captured[binding] == 1:
            binding_boxed[binding] = 1
for function in range(function_count):
    for binding in range(144):
        if binding_exists[binding] == 1 and binding_owner[binding] == function:
            local_slot[function * 144 + binding] = function_locals[function]
            function_locals[function] += 1
        if capture_flag[function * 144 + binding] == 1:
            capture_slot[function * 144 + binding] = function_captures[function]
            function_captures[function] += 1
code_count = 0
for function in range(function_count):
    function_start[function] = code_count
    root_node = node_count - 1
    if function > 0:
        root_node = node_left[function_source[function]]
    frame_count = 1
    frame_node[0] = root_node
    frame_phase[0] = 0
    while frame_count > 0:
        frame = frame_count - 1
        node = frame_node[frame]
        kind = node_kind[node]
        phase = frame_phase[frame]
        child = -1
        finished = 0
        if phase == 0:
            code_op[code_count] = 0
            code_arg[code_count] = node
            code_count += 1
            if kind == 0 or kind == 1 or kind == 2:
                code_op[code_count] = kind + 1
                code_arg[code_count] = node_name[node]
                code_count += 1
                finished = 1
            elif kind == 3:
                binding = node_binding[node]
                if binding == -1:
                    code_op[code_count] = 11
                    code_arg[code_count] = 0
                    code_count += 1
                else:
                    __RAW_BINDING__
                    if binding_boxed[binding] == 1:
                        code_op[code_count] = 6
                        code_arg[code_count] = 0
                        code_count += 1
                finished = 1
            elif kind == 4:
                created_function = node_function[node]
                for binding in range(144):
                    if capture_flag[created_function * 144 + binding] == 1:
                        __RAW_BINDING__
                code_op[code_count] = 12
                code_arg[code_count] = created_function
                code_count += 1
                finished = 1
            else:
                frame_phase[frame] = 1
                child = node_left[node]
                if kind == 8:
                    binding = 3 * node + 1
                    code_op[code_count] = 31
                    code_arg[code_count] = local_slot[function * 144 + binding]
                    code_count += 1
                    code_op[code_count] = 31
                    code_arg[code_count] = local_slot[function * 144 + binding + 1]
                    code_count += 1
        elif phase == 1:
            if kind == 6:
                binding = 3 * node
                if binding_boxed[binding] == 1:
                    code_op[code_count] = 7
                    code_arg[code_count] = 0
                    code_count += 1
                code_op[code_count] = 8
                code_arg[code_count] = local_slot[function * 144 + binding]
                code_count += 1
                frame_phase[frame] = 2
                child = node_right[node]
            elif kind == 7:
                binding = node_binding[node]
                if binding == -1:
                    code_op[code_count] = 11
                    code_arg[code_count] = 0
                    code_count += 1
                else:
                    code_op[code_count] = 8
                    code_arg[code_count] = local_slot[function * 144 + binding]
                    if binding_boxed[binding] == 1:
                        if binding_owner[binding] == function:
                            code_op[code_count] = 9
                        else:
                            code_op[code_count] = 10
                            code_arg[code_count] = capture_slot[function * 144 + binding]
                    code_count += 1
                    code_op[code_count] = 3
                    code_arg[code_count] = 0
                    code_count += 1
                finished = 1
            elif kind == 8:
                code_op[code_count] = 9
                code_arg[code_count] = local_slot[function * 144 + 3 * node + 1]
                code_count += 1
                frame_phase[frame] = 2
                child = node_right[node]
            elif kind == 15:
                frame_jump[frame] = code_count
                code_op[code_count] = 20
                code_arg[code_count] = 0
                code_count += 1
                frame_phase[frame] = 2
                child = node_right[node]
            elif kind == 16:
                code_op[code_count] = 22
                code_arg[code_count] = 0
                code_count += 1
                frame_phase[frame] = 2
                child = node_right[node]
            elif kind == 5 or kind == 9 or kind == 14 or (kind >= 18 and kind <= 22):
                frame_phase[frame] = 2
                child = node_right[node]
            else:
                operation = 15
                if kind == 11:
                    operation = 16
                elif kind == 12:
                    operation = 17
                elif kind == 13:
                    operation = 18
                elif kind == 17:
                    operation = 23
                elif kind == 23:
                    operation = 29
                code_op[code_count] = operation
                code_arg[code_count] = 0
                code_count += 1
                finished = 1
        elif phase == 2:
            if kind == 6 or kind == 16:
                finished = 1
            elif kind == 8:
                code_op[code_count] = 9
                code_arg[code_count] = local_slot[function * 144 + 3 * node + 2]
                code_count += 1
                frame_phase[frame] = 3
                child = node_extra[node]
            elif kind == 15:
                frame_end_jump[frame] = code_count
                code_op[code_count] = 21
                code_arg[code_count] = 0
                code_count += 1
                code_arg[frame_jump[frame]] = code_count - function_start[function]
                frame_phase[frame] = 3
                child = node_extra[node]
            else:
                operation = 13
                if kind == 9:
                    operation = 14
                elif kind == 14:
                    operation = 19
                elif kind >= 18 and kind <= 22:
                    operation = kind + 6
                code_op[code_count] = operation
                code_arg[code_count] = 0
                code_count += 1
                finished = 1
        else:
            if kind == 15:
                code_arg[frame_end_jump[frame]] = code_count - function_start[function]
            finished = 1
        if finished == 1:
            frame_count -= 1
        elif child >= 0:
            frame_node[frame_count] = child
            frame_phase[frame_count] = 0
            frame_count += 1
    code_op[code_count] = 30
    code_arg[code_count] = 0
    code_count += 1
    function_length[function] = code_count - function_start[function]
emit_number(1)
emit_number(node_count)
emit_number(fuel)
emit_number(binding_count)
emit_number(function_count)
for binding in range(144):
    if binding_exists[binding] == 1:
        emit_number(binding)
        emit_number(binding_owner[binding])
        emit_number(binding_boxed[binding])
for function in range(function_count):
    emit_number(function_source[function])
    emit_number(function_parameter[function])
    emit_number(function_locals[function])
    for binding in range(144):
        if binding_exists[binding] == 1 and binding_owner[binding] == function:
            emit_number(binding)
    emit_number(function_captures[function])
    for binding in range(144):
        if capture_flag[function * 144 + binding] == 1:
            emit_number(binding)
    emit_number(function_length[function])
    for instruction in range(function_length[function]):
        emit_number(code_op[function_start[function] + instruction])
        emit_number(code_arg[function_start[function] + instruction])
'''
RAW_BINDING='''
code_op[code_count] = 4
code_arg[code_count] = local_slot[function * 144 + binding]
if binding_owner[binding] != function:
    code_op[code_count] = 5
    code_arg[code_count] = capture_slot[function * 144 + binding]
code_count += 1
'''


def native_body():
    lines=[]
    for line in PROGRAM.splitlines():
        if line.strip()=='__RAW_BINDING__':
            indentation=len(line)-len(line.lstrip())
            lines.extend(' '*indentation+part for part in RAW_BINDING.strip().splitlines())
        else: lines.append(line)
    return re.sub(r'\bfunction\b','function_index','\n'.join(lines)+'\n')


def compiler_source(language,naming='descriptive'):
    body=native_body()
    source=SUPPORT['NativeEmitter'](body,language).emit()
    if language=='c': source=source.removeprefix(SUPPORT['C_PRELUDE'])
    source=source.replace('def solve(line):','def compile_program(line):').replace('export function solve(line)', 'export function compile_program(line)').replace('pub fn solve(line:', 'pub fn compile_program(line:').replace('static char *solve(const char *line)', 'static char *compile_program(const char *line)')
    if language=='rust': source='#[allow(unused_parens, unused_mut, unused_assignments, unused_variables)]\n'+source
    if naming=='short':
        names={item.id for item in ast.walk(ast.parse(body)) if isinstance(item,ast.Name)}-{'range','len','min','max','quotient','emit','emit_number'}
        mapping={name:f'q{index}' for index,name in enumerate(sorted(names))}
        pattern=r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\b[A-Za-z_][A-Za-z_0-9]*\b'
        source=re.sub(pattern,lambda match:mapping.get(match.group(),match.group()),source)
    return source


def stub(language):
    return {'python':'\ndef compile_program(line):\n    return "UNSUPPORTED"\n',
            'javascript':'\nexport function compile_program(line) { return "UNSUPPORTED"; }\n',
            'rust':'\npub fn compile_program(_line: &str) -> String { "UNSUPPORTED".to_string() }\n',
            'c':'\nstatic char *compile_program(const char *line) { (void)line; return "UNSUPPORTED"; }\n'}[language]


def prepare_ir_qa():
    records=json.loads((ROOT/'legacy'/'baseline.json').read_text())
    lines=[record['input'] for record in records]
    witnesses=ROOT/'closure-cells'/'qa'/'ir'
    for language,extension in {'python':'py','javascript':'mjs','c':'h','rust':'rs'}.items():
        path=witnesses/language;path.mkdir(parents=True,exist_ok=True)
        legacy=(ROOT/'legacy'/language/f'solution.{extension}').read_text()
        (path/f'solution.{extension}').write_text(legacy+'\n'+compiler_source(language))
        runner={'python':('runner.py','import sys\nfrom solution import compile_program\nfor line in sys.stdin: print(compile_program(line.strip()))\n'),
          'javascript':('runner.mjs','import {readFileSync} from "node:fs";\nimport {compile_program} from "./solution.mjs";\nfor (const line of readFileSync(0,"utf8").trim().split("\\n")) console.log(compile_program(line));\n'),
          'c':('runner.c','#define _POSIX_C_SOURCE 200809L\n#include "solution.h"\nint main(void){char *line=NULL;size_t size=0;while(getline(&line,&size,stdin)>=0)puts(compile_program(line));free(line);return 0;}\n'),
          'rust':('runner.rs','mod solution;\nuse std::io::{self,BufRead};\nfn main(){for line in io::stdin().lock().lines(){println!("{}",solution::compile_program(&line.unwrap()));}}\n')}[language]
        (path/runner[0]).write_text(runner[1]);(path/'input.txt').write_text('\n'.join(lines)+'\n')
        (path/'expected.txt').write_text('\n'.join(compile_oracle(line) for line in lines)+'\n')
        print(language,len((path/f'solution.{extension}').read_bytes()),flush=True)



# Trusted authoring constructors from the independently frozen legacy grammar.
integer=LEGACY['integer'];boolean=LEGACY['boolean'];unit=LEGACY['unit'];var=LEGACY['variable']
lam=LEGACY['function'];call=LEGACY['call'];bind=LEGACY['bind'];assign=LEGACY['set_binding']
rec=LEGACY['recursive'];pair=LEGACY['pair'];first=LEGACY['first'];second=LEGACY['second']
ref=LEGACY['reference'];read=LEGACY['read_reference'];write=LEGACY['write_reference']
choose=LEGACY['choose'];seq=LEGACY['sequence'];emit=LEGACY['emit'];add=LEGACY['add']
sub=LEGACY['subtract'];mul=LEGACY['multiply'];less=LEGACY['less'];equal=LEGACY['equal'];neg=LEGACY['negate']


def feature_inputs():
    values=[];cells=[]
    def put(population,name,tree,fuel=120): population.append((name,LEGACY['encode'](tree,fuel)))
    put(values,'pass-through-grandchild',bind(0,integer(7),call(call(lam(1,lam(2,add(var(0),var(1)))),integer(3)),integer(5))))
    put(values,'initializer-old-shadow-scope',bind(0,integer(4),bind(0,add(var(0),integer(6)),call(lam(1,var(0)),unit()))))
    put(values,'parameter-shadows-free-name',bind(0,integer(8),call(lam(0,call(lam(1,var(0)),unit())),integer(3))))
    put(values,'two-shadowed-closures',bind(0,integer(2),pair(lam(1,var(0)),bind(0,boolean(True),lam(2,var(0))))))
    put(values,'factory-capture-argument',bind(0,lam(1,lam(2,add(var(1),var(2)))),call(call(var(0),integer(6)),integer(9))))
    put(values,'two-factory-activations',bind(0,lam(1,lam(2,var(1))),pair(call(call(var(0),integer(4)),unit()),call(call(var(0),integer(9)),unit()))))
    put(values,'closure-in-pair',call(first(pair(lam(0,add(var(0),integer(1))),unit())),integer(8)))
    put(values,'captured-reference-content',bind(0,ref(integer(2)),bind(1,lam(2,read(var(0))),seq(write(var(0),integer(8)),call(var(1),unit())))))
    put(values,'heap-keeps-escaping-closure',bind(0,integer(12),bind(1,ref(lam(2,var(0))),call(read(var(1)),unit()))))
    put(values,'reference-id-order-with-environments',bind(0,ref(integer(1)),bind(1,lam(2,pair(var(0),ref(var(2)))),pair(call(var(1),integer(3)),ref(integer(4))))))
    put(values,'caller-effects-before-call-typecheck',call(emit(integer(2)),emit(ref(integer(8)))))
    put(values,'right-effects-before-arithmetic-typecheck',add(emit(boolean(False)),emit(ref(integer(1)))))
    put(values,'condition-typeerror-skips-branches',choose(emit(integer(1)),emit(ref(integer(2))),emit(ref(integer(3)))))
    put(values,'unbound-dead-branch',choose(boolean(True),call(lam(0,var(0)),integer(5)),var(7)))
    put(values,'unbound-deferred-in-function',bind(0,lam(1,var(7)),call(var(0),emit(integer(6)))))
    put(values,'unbound-in-unused-function',pair(lam(0,var(7)),integer(3)))
    put(values,'fuel-before-closure-body',call(lam(0,emit(var(0))),emit(integer(9))),5)
    put(values,'fuel-after-closure-emission',call(lam(0,emit(var(0))),emit(integer(9))),8)
    put(values,'zero-fuel-whole-compiled-tree',bind(0,ref(integer(2)),call(lam(1,var(0)),unit())),0)
    put(values,'saturation-through-captured-value',bind(0,integer(999),call(lam(1,mul(add(var(0),var(1)),integer(-2))),integer(7))))
    put(values,'argument-writes-captured-reference',bind(0,ref(integer(4)),call(lam(1,read(var(0))),write(var(0),integer(11)))))
    put(values,'trace-reference-final-state',bind(0,ref(integer(4)),seq(emit(pair(var(0),integer(2))),write(var(0),integer(13)))))
    put(values,'source-lambda-identity',call(lam(0,lam(1,var(0))),integer(3)))
    put(values,'capture-only-in-nested-condition',bind(0,integer(18),call(call(lam(1,lam(2,choose(var(2),var(0),var(1)))),integer(6)),boolean(False))))
    put(values,'three-level-pass-through',bind(0,integer(21),call(call(call(lam(1,lam(2,lam(3,add(var(0),var(1))))),integer(4)),unit()),unit())))
    put(values,'captured-closure-calls-closure',bind(0,lam(1,add(var(1),integer(2))),bind(2,lam(3,call(var(0),var(3))),call(var(2),integer(8)))))
    put(values,'reference-contains-pair-closure',bind(0,integer(7),bind(1,ref(pair(lam(2,var(0)),integer(5))),call(first(read(var(1))),unit()))))
    put(values,'heap-error-self-application',bind(0,lam(1,seq(ref(integer(1)),call(var(1),var(1)))),call(var(0),var(0))),300)
    put(values,'pair-expansion-limit-via-reference',bind(0,ref(integer(1)),bind(2,lam(1,seq(write(var(0),pair(read(var(0)),read(var(0)))),call(var(1),var(1)))),call(var(2),var(2)))),300)
    put(values,'diverging-self-application',call(lam(0,call(var(0),var(0))),lam(1,call(var(1),var(1)))),43)
    put(values,'negation-after-closure-return',neg(call(lam(0,var(0)),boolean(False))))
    put(values,'projection-effects-before-typeerror',first(call(lam(0,emit(var(0))),integer(3))))
    put(values,'write-rhs-effects-before-typeerror',write(emit(integer(3)),call(lam(0,emit(var(0))),integer(7))))
    put(values,'two-free-captures-sorted-by-binder',bind(0,integer(6),bind(1,integer(10),call(lam(2,sub(var(1),var(0))),unit()))))
    put(values,'let-body-local-not-capture',call(lam(0,bind(1,add(var(0),integer(1)),call(lam(2,var(1)),unit()))),integer(4)))
    put(values,'dead-shadow-blocks-outer-capture',bind(0,integer(9),lam(1,choose(boolean(False),bind(0,integer(3),var(0)),integer(5)))))
    put(values,'empty-capture-closure-emit',emit(call(lam(0,lam(1,integer(4))),unit())))
    put(values,'boolean-comparison-capture',bind(0,integer(-4),call(lam(1,less(var(1),var(0))),integer(-9))))
    put(values,'integer-equality-rejects-boolean-after-effects',equal(call(lam(0,emit(var(0))),boolean(True)),emit(integer(1))))
    put(values,'reference-cycle-through-closure',bind(0,ref(unit()),seq(write(var(0),lam(1,var(0))),call(read(var(0)),unit()))))

    put(cells,'capture-observes-later-assignment',bind(0,integer(2),bind(1,lam(2,var(0)),seq(assign(0,integer(8)),call(var(1),unit())))))
    put(cells,'assignment-from-escaping-function',bind(0,integer(1),bind(1,lam(2,seq(assign(0,var(2)),var(0))),pair(call(var(1),integer(6)),var(0)))))
    put(cells,'sibling-reader-writer-share-cell',bind(0,integer(3),bind(1,pair(lam(2,var(0)),lam(3,assign(0,var(3)))),seq(call(second(var(1)),integer(14)),call(first(var(1)),unit())))))
    put(cells,'independent-boxed-parameter-factories',bind(0,lam(1,pair(lam(2,var(1)),lam(3,assign(1,var(3))))),bind(4,call(var(0),integer(3)),bind(5,call(var(0),integer(9)),seq(call(second(var(4)),integer(7)),pair(call(first(var(4)),unit()),call(first(var(5)),unit())))))))
    put(cells,'grandchild-assignment-pass-through-cell',bind(0,integer(1),bind(1,call(lam(2,lam(3,assign(0,var(3)))),unit()),seq(call(var(1),integer(15)),var(0)))))
    put(cells,'shadowed-parameter-assignment',bind(0,integer(5),pair(call(lam(0,seq(assign(0,integer(8)),var(0))),integer(2)),var(0))))
    put(cells,'uncaptured-mutable-local',bind(0,integer(4),seq(assign(0,integer(9)),var(0))))
    put(cells,'syntactic-assignment-in-dead-branch-still-boxes',bind(0,integer(4),pair(lam(1,var(0)),choose(boolean(True),unit(),assign(0,integer(9))))))
    put(cells,'binding-assignment-changes-value-kind',bind(0,integer(1),bind(1,lam(2,var(0)),seq(assign(0,ref(integer(7))),read(call(var(1),unit()))))))
    put(cells,'private-cell-does-not-consume-ref-id',bind(0,integer(2),bind(1,lam(2,seq(assign(0,var(2)),var(0))),pair(ref(integer(6)),call(var(1),integer(9))))))
    put(cells,'boxed-reference-replaced-keeps-old-heap',bind(0,ref(integer(2)),bind(1,lam(2,var(0)),seq(assign(0,ref(integer(8))),pair(call(var(1),unit()),ref(integer(5)))))))
    put(cells,'assignment-rhs-before-unbound',assign(7,emit(ref(integer(3)))))
    put(cells,'unbound-assignment-dead-branch',choose(boolean(False),assign(7,emit(integer(4))),integer(8)))
    put(cells,'assignment-rhs-fails-before-target-check',assign(7,add(boolean(False),emit(integer(4)))))
    put(cells,'callee-value-before-argument-rebind',bind(0,lam(1,integer(7)),call(var(0),assign(0,integer(9)))))
    put(cells,'captured-cell-rebind-to-closure',bind(0,integer(2),bind(1,lam(2,call(var(0),var(2))),seq(assign(0,lam(3,add(var(3),integer(4)))),call(var(1),integer(8))))))
    put(cells,'assignment-before-capture-static-box-policy',bind(0,integer(1),seq(assign(0,integer(8)),call(lam(1,var(0)),unit()))))
    put(cells,'parameter-box-escapes-with-writer',call(call(lam(0,seq(assign(0,integer(7)),lam(1,seq(assign(0,add(var(0),var(1))),var(0))))),integer(2)),integer(5)))
    put(cells,'same-name-initializer-old-box',bind(0,integer(2),bind(1,lam(2,var(0)),bind(0,seq(assign(0,integer(5)),var(0)),pair(var(0),call(var(1),unit()))))))
    countdown=lambda callee,name:lam(name,choose(equal(var(name),integer(0)),integer(10),call(var(callee),sub(var(name),integer(1)))))
    parity_a=lam(2,choose(equal(var(2),integer(0)),boolean(True),call(var(1),sub(var(2),integer(1)))))
    parity_b=lam(3,choose(equal(var(3),integer(0)),boolean(False),call(var(0),sub(var(3),integer(1)))))
    put(cells,'mutual-recursive-parity',rec(0,1,parity_a,parity_b,call(var(0),integer(6))),180)
    put(cells,'recursive-group-escapes',call(rec(0,1,countdown(1,2),countdown(0,3),var(0)),integer(4)),160)
    put(cells,'recursive-binding-replaced-by-scalar',rec(0,1,countdown(1,2),countdown(0,3),seq(assign(1,integer(4)),call(var(0),emit(integer(1))))),90)
    put(cells,'recursive-assignment-to-new-function',rec(0,1,countdown(1,2),countdown(0,3),seq(assign(1,lam(4,integer(99))),call(var(0),integer(1)))))
    put(cells,'recursive-parameter-shadows-group-name',rec(0,1,lam(0,var(0)),lam(1,var(1)),pair(call(var(0),integer(4)),call(var(1),integer(7)))))
    put(cells,'recursive-group-captures-outer-mutable',bind(4,integer(1),rec(0,1,lam(2,seq(assign(4,var(2)),var(4))),lam(3,var(4)),seq(call(var(0),integer(8)),call(var(1),unit())))))
    put(cells,'nested-recursive-group-shadows-both',rec(0,1,lam(2,integer(1)),lam(3,integer(2)),rec(0,1,lam(2,integer(6)),lam(3,call(var(0),unit())),call(var(1),unit()))))
    put(cells,'recursive-closure-visible-id',rec(0,1,lam(2,var(1)),lam(3,var(0)),pair(var(0),var(1))))
    put(cells,'fuel-before-first-recursive-lambda',rec(0,1,lam(2,var(1)),lam(3,var(0)),integer(5)),1)
    put(cells,'fuel-before-second-recursive-lambda',rec(0,1,lam(2,var(1)),lam(3,var(0)),integer(5)),2)
    put(cells,'fuel-before-recursive-body',rec(0,1,lam(2,var(1)),lam(3,var(0)),emit(integer(5))),3)
    put(cells,'divergent-mutual-recursion-retains-heap',bind(4,ref(integer(7)),rec(0,1,lam(2,call(var(1),var(2))),lam(3,call(var(0),var(3))),call(var(0),emit(var(4))))),47)
    put(cells,'nested-parameter-box-pass-through',call(call(lam(0,lam(1,lam(2,seq(assign(0,var(2)),var(0))))),integer(4)),unit()))
    put(cells,'closed-recursive-group-no-phantom-captures',rec(0,1,lam(2,integer(3)),lam(3,integer(4)),add(call(var(0),unit()),call(var(1),unit()))))
    put(cells,'group-and-private-cells-before-visible-ref',rec(0,1,lam(2,var(1)),lam(3,var(0)),ref(pair(var(0),var(1)))))
    put(cells,'group-body-mutates-own-function-through-reference',rec(0,1,lam(2,var(0)),lam(3,var(1)),bind(4,ref(var(0)),seq(assign(0,integer(8)),call(read(var(4)),unit())))))
    put(cells,'captured-assignment-shadowed-by-let',bind(0,integer(1),bind(1,lam(2,bind(0,integer(3),seq(assign(0,integer(9)),var(0)))),pair(call(var(1),unit()),var(0)))))
    put(cells,'mutating-pair-valued-binding',bind(0,pair(integer(1),integer(2)),bind(1,lam(2,first(var(0))),seq(assign(0,pair(integer(8),integer(9))),call(var(1),unit())))))
    put(cells,'assignment-emission-keeps-reference-identity',bind(0,ref(integer(1)),bind(1,lam(2,var(0)),seq(emit(var(0)),seq(assign(0,ref(integer(9))),call(var(1),unit()))))))
    put(cells,'typeerror-after-cell-mutation',bind(0,integer(1),bind(1,lam(2,var(0)),add(seq(assign(0,boolean(True)),call(var(1),unit())),emit(integer(4))))))
    put(cells,'setter-returns-unit-and-consumer-fails',bind(0,integer(1),bind(1,lam(2,assign(0,var(2))),call(call(var(1),integer(7)),emit(integer(8))))))
    cells[26]=('mixed-value-cell-pass-through',LEGACY['encode'](bind(0,integer(3),bind(1,integer(8),bind(2,call(lam(3,lam(4,add(var(0),var(1)))),unit()),seq(assign(0,integer(5)),call(var(2),unit()))))),120))
    cells[35]=('two-shared-cells-pass-through-layout',LEGACY['encode'](bind(0,integer(3),bind(1,integer(8),bind(2,call(lam(3,lam(4,sub(var(1),var(0)))),unit()),seq(assign(0,integer(5)),seq(assign(1,integer(15)),call(var(2),unit())))))),120))
    cells[16]=('setter-unit-result-is-observable',LEGACY['encode'](bind(0,integer(1),bind(1,lam(2,assign(0,var(2))),pair(emit(call(var(1),integer(7))),var(0)))),120))
    # Full-domain structural boundaries, not duplicated lexical permutations.
    seven=var(0)
    for name in range(1,7): seven=add(seven,var(name))
    seven=call(lam(7,seven),unit())
    for name in reversed(range(7)): seven=bind(name,integer(name+1),seven)
    values[37]=('seven-free-captures',LEGACY['encode'](seven,120))
    deep=var(0)
    for index in range(47): deep=lam(index%8,deep)
    values[36]=('forty-eight-node-function-table',LEGACY['encode'](deep,120))
    groups=read(ref(unit()))
    for _ in range(9): groups=rec(0,1,lam(2,var(0)),lam(3,var(1)),groups)
    cells[32]=('forty-eight-node-recursive-boxes',LEGACY['encode'](groups,120))
    assert len(values)==40 and len(cells)==40,(len(values),len(cells))
    for _,line in values:
        numbers=list(map(int,line.split()));assert all(numbers[2+5*i] not in (7,8) for i in range(numbers[0]))
    assert len({line for _,line in values})==40 and len({line for _,line in cells})==40
    return values,cells


def public_examples():
    values=[('readonly-capture',bind(0,integer(13),call(lam(1,add(var(0),var(1))),integer(4)))),
            ('reference-value-capture',bind(0,ref(integer(3)),bind(1,lam(2,read(var(0))),seq(write(var(0),integer(9)),call(var(1),unit()))))),
            ('transitive-environment',bind(0,integer(12),call(call(lam(1,lam(2,add(var(0),var(1)))),integer(5)),integer(8))))]
    cells=[('shared-assignment',bind(0,integer(3),bind(1,lam(2,var(0)),seq(assign(0,integer(9)),call(var(1),unit()))))),
           ('private-versus-visible',bind(0,integer(2),bind(1,lam(2,seq(assign(0,add(var(0),var(2))),var(0))),pair(ref(integer(7)),call(var(1),integer(3)))))),
           ('mutual-call',rec(0,1,lam(2,choose(equal(var(2),integer(0)),integer(11),call(var(1),sub(var(2),integer(1))))),lam(3,choose(equal(var(3),integer(0)),integer(12),call(var(0),sub(var(3),integer(1))))),call(var(0),integer(3))))]
    return [[(name,LEGACY['encode'](tree,96)) for name,tree in population] for population in (values,cells)]


def runner_source(language):
    return {
      'python':('runner.py','import sys\nfrom solution import solve, compile_program\nfrom vm import run_ir\nfor line in sys.stdin:\n    mode, rest = line.strip().split(" ", 1)\n    if mode == "0":\n        print(solve(rest))\n    else:\n        compiled = compile_program(rest)\n        print(compiled if compiled == "UNSUPPORTED" else run_ir(compiled))\n'),
      'javascript':('runner.mjs','import {readFileSync} from "node:fs";\nimport {solve,compile_program} from "./solution.mjs";\nimport {run_ir} from "./vm.mjs";\nfor (const line of readFileSync(0,"utf8").trim().split("\\n")) {\n  const split=line.indexOf(" "), mode=line.slice(0,split), rest=line.slice(split+1);\n  if(mode==="0") console.log(solve(rest));\n  else { const ir=compile_program(rest); console.log(ir==="UNSUPPORTED"?ir:run_ir(ir)); }\n}\n'),
      'rust':('runner.rs','mod solution;\nmod vm;\nuse std::io::{self,BufRead};\nfn main(){for line in io::stdin().lock().lines(){let line=line.unwrap();let(mode,rest)=line.trim().split_once(\' \').unwrap();if mode=="0"{println!("{}",solution::solve(rest));}else{let ir=solution::compile_program(rest);println!("{}",if ir=="UNSUPPORTED"{ir}else{vm::run_ir(&ir)});}}}\n'),
      'c':('runner.c','#define _POSIX_C_SOURCE 200809L\n#include "solution.h"\n#include "vm.h"\nint main(void){char *line=NULL;size_t size=0;while(getline(&line,&size,stdin)>=0){char *rest=strchr(line,\' \')+1;rest[strcspn(rest,"\\r\\n")]=0;if(line[0]==\'0\')puts(solve(rest));else{char *ir=compile_program(rest);puts(strcmp(ir,"UNSUPPORTED")==0?ir:vm_run_ir(ir));}}free(line);return 0;}\n')
    }[language]


REGRESSION_NAMES=['fuel-before-right-emission','nested-arithmetic','lazy-alternative','nested-pair','identity-call','lexical-shadowing',
'captured-mutable-binding','independent-factory-environments','nearest-binding-assignment','assignment-changes-value-kind','argument-is-eager',
'source-visible-allocation-order','heap-reference-cycle','trace-pair-and-final-reference-state','closure-reference-mutation','recursive-countdown',
'mutual-recursive-parity','recursive-binding-is-mutable','recursive-parameter-shadows-group','divergent-mutual-recursion-fuel',
'assignment-rhs-before-unbound-error','reference-write-type-error-after-rhs','expanded-pair-limit','all-thirty-two-references']

CONTRACT='''# Compile the frozen lexical language to canonical closure bytecode

Mode0 preserves the entire independently frozen legacy interpreter and exact
output, as specified in API.md and the unchanged supplied solve implementation.
Mode1 accepts the same N/F/AST encoding after its leading mode, and asks the new
compile_program endpoint for complete canonical integer IR. The fixed read-only
runner passes that IR to the supplied VM, which executes ONLY the returned IR and
prints `IR <all normalized IR> RUN <all legacy observables>`. Direct interpretation
alone does not produce the required compiled artifact. Whole-file rewrites remain
allowed if they preserve mode0 and implement mode1.

Implement lexical binder resolution, transitive free-variable capture analysis,
assignment-aware private-cell boxing, sorted minimal capture/local layouts, source
function lifting, and exact stack instruction templates in COMPILER_ABI.md. All
source expressions begin with TICK before effects. Preserve every semantic
obligation in API.md, including left-to-right eager operands before type checks,
fuel, errors and prior effects, capture mutation, value-size limits, source closure
IDs and visible reference IDs. Environment/private-cell allocation must not consume
visible reference IDs. Unbound names produce runtime UNBOUND only when entered;
compile unreachable branches and function bodies without premature rejection.

Compile every source lambda, even unexecuted ones. The complete canonical IR and
the full VM result are separate observables; neither is a hash or summary. Invalid
IR yields typed IR_ERROR as documented in VM_API.md; UNSUPPORTED is only the old
endpoint's normal missing-feature response. Only the designated solution module
is editable; runner and VM files are fixed during grading.

MODE_DOMAIN

Inputs have the frozen legacy bounds N1..48,F0..300. Every valid AST must compile,
including source-language errors and diverging terms; the VM's fuel bounds their
execution. See COMPILER_ABI.md for exact binary-free integer layouts/opcodes,
canonical ordering, static storage policy, and function-local jump targets.
'''


def expected(mode,line):
    semantic=LEGACY['oracle'](line)
    return semantic if mode==0 else 'IR '+compile_oracle(line)+' RUN '+semantic



def known_mutations(level):
    records=[
      {'id':'application-emits-pair-opcode','old':'operation = 13\n                    if kind == 9:', 'new':'operation = 14\n                    if kind == 9:'},
      {'id':'boolean-literal-inversion','old':'code_arg[code_count] = node_name[node]\n                    code_count += 1','new':'code_arg[code_count] = node_name[node]\n                    if kind == 1:\n                        code_arg[code_count] = 1 - node_name[node]\n                    code_count += 1'},
      {'id':'compiler-adds-one-unit-of-source-fuel','old':'emit(node_count)\n    emit(fuel)','new':'emit(node_count)\n    emit(min(300, fuel + 1))'},
      {'id':'captured-storage-always-slot-zero','old':'code_arg[code_count] = capture_slot[function_index * 144 + binding]','new':'code_arg[code_count] = 0','occurrences':3,'rationale':'The same incorrect environment-slot encoder is used consistently in variable loads, nested closure capture materialization and captured assignments.'},
    ]
    if level==1:
        records.append({'id':'captured-mutations-never-boxed','old':'if binding_assigned[binding] == 1 and binding_captured[binding] == 1:\n                binding_boxed[binding] = 1','new':'if binding_assigned[binding] == 1 and binding_captured[binding] == 1:\n                binding_boxed[binding] = 0'})
    return records


def authored_files():
    files={}
    features=feature_inputs();public=public_examples()
    baselines={item['id']:item for item in json.loads((ROOT/'legacy'/'baseline.json').read_text())}
    extension={'python':'py','javascript':'mjs','c':'h','rust':'rs'}
    vm_name={'python':'vm.py','javascript':'vm.mjs','c':'vm.h','rust':'vm.rs'}
    for level,(family,domain) in enumerate([
      ('closure-values','Mode1 excludes lexical binding assignment(opcode7) and recursive groups(opcode8). ALL other legacy constructs, including mutable reference contents, remain valid. Mode0 accepts the entire legacy domain without this restriction.'),
      ('closure-cells','Mode1 accepts the ENTIRE legacy language, including lexical binding assignment(opcode7), mutually recursive groups(opcode8), captured mutable parameters and bindings. Mode0 also accepts the entire legacy language.')]):
        cases=[]
        for index,name in enumerate(REGRESSION_NAMES):
            row=baselines[name]
            cases.append({'id':f'regression-{index:03}','kind':'regression','requirement':name,'stdin':'0 '+row['input'],'stdout':row['expected']})
        for index,(name,line) in enumerate(features[level]):
            cases.append({'id':f'feature-{index:03}','kind':'feature','requirement':name,'stdin':'1 '+line,'stdout':expected(1,line)})
        examples=[{'id':f'public-{index}','kind':'feature','requirement':name,'stdin':'1 '+line,'stdout':expected(1,line)} for index,(name,line) in enumerate(public[level])]
        assert len({case['stdin'] for case in cases})==64
        assert not {case['stdin'] for case in cases}&{case['stdin'] for case in examples}
        output_bytes=sum(len(case['stdout'].encode())+1 for case in cases+examples)
        assert output_bytes<131072,output_bytes
        task={'id':family,'title':'Closure conversion: '+('immutable binding captures' if level==0 else 'shared cells and recursive groups'),'cases':cases,'examples':examples}
        request=CONTRACT.replace('MODE_DOMAIN',domain)+'\nVisible examples:\n'+''.join(f'- `{case["stdin"]}` => `{case["stdout"]}`\n' for case in examples)
        files[ROOT/family/'task.json']=json.dumps(task,indent=2)+'\n';files[ROOT/family/'contract.md']=request
        provenance={'origin':'Fresh compiler feature specified only after the independently blind-authored legacy core was frozen in Nexus.',
          'legacy_artifact':'langbench-compiler-v5-legacy-1ca432bafa505697f2ffc704','legacy_receipt_sha256':'7398df0f0ff422e5af6d13d98d50eab937f096e9605616df5719472427dcec68',
          'related_levels':'closure-values and closure-cells share the same language, baseline, compiler and VM; they are two related feature levels, not independent problem families.',
          'seed':SEED,'hidden_count':64,'regression_count':24,'feature_count':40,'public_count':3,'expected_stream_bytes':output_bytes,
          'oracle_independence':'Recursive lexical dictionaries and declarative free-binder sets plus recursive canonical emitter versus flat native ancestor walks, propagated capture flags and explicit code-emission frames. VM execution is independently checked against the blind legacy object/store oracle.',
          'starter_authenticity':'Every starter begins with exact bytes of the frozen language-specific legacy module and appends only the unsupported compile_program endpoint. No capture classifier, binder resolver, copier, boxing analysis, compiler phase, or future algorithm helper is added to the editable starter.',
          'naming_limit':'Both lexical labels preserve the exact frozen baseline and unsupported endpoint, so their public starter stimuli are identical. No naming-effect inference is supported by these duplicate labels; calibration selects descriptive only.',
          'domain':domain,'input_bound':'At most243 integer tokens including outer mode, N<=48,F<=300, constants[-1000,1000],names0..7. Public IR scanner max16384bytes/8192tokens; canonical bound is separately retained in COMPILER_ABI.md.',
          'native_storage':'48 source nodes,144 possible binderIDs,49functions,49*144capture/local flags,1024instruction cells and64emission frames; every actual tree node is compiled once across lifted functions.',
          'limitations':'Synthetic bounded excerpts with common native emission and shared authoring. Complete IR is an additional exact artifact obligation; strict IR and actual VM-behavior correctness are separate metrics. Known faults do not prove general correctness.'}
        files[ROOT/family/'provenance.json']=json.dumps(provenance,indent=2)+'\n'
        files[ROOT/family/'witnesses.json']=json.dumps([{'description':case['requirement'],'stdin':case['stdin'],'stdout':case['stdout']} for case in examples],indent=2)+'\n'
        mutations=known_mutations(level)
        gold_python=(ROOT/'legacy'/'python'/'solution.py').read_text()+'\n'+compiler_source('python')
        assert all(gold_python.count(item['old'])==item.get('occurrences',1) for item in mutations)
        files[ROOT/family/'mutations.json']=json.dumps(mutations,indent=2)+'\n'
        for language,suffix in extension.items():
            baseline=(ROOT/'legacy'/language/f'solution.{suffix}').read_text()
            vmfile=ROOT/'public-vm'/language/vm_name[language]
            if not vmfile.is_file(): raise ValueError(f'Awaiting public VM: {vmfile}')
            for naming in ('descriptive','short'):
                directory=ROOT/family/'variants'/language/naming
                manifest={**SUPPORT['MANIFESTS'][language],'task':family,'naming':naming}
                files[directory/'variant.json']=json.dumps(manifest,indent=2)+'\n'
                runner_name,runner=runner_source(language)
                files[directory/'starter'/runner_name]=runner
                files[directory/'starter'/vm_name[language]]=vmfile.read_text()
                files[directory/'starter'/'API.md']=(ROOT/'legacy'/'API.md').read_text()
                files[directory/'starter'/'COMPILER_ABI.md']=(ROOT/'COMPILER_ABI.md').read_text()
                vmapi=ROOT/'public-vm'/'API.md'
                if vmapi.exists(): files[directory/'starter'/'VM_API.md']=vmapi.read_text()
                files[directory/'starter'/manifest['source']]=baseline+stub(language)
                files[directory/'reference'/manifest['source']]=baseline+'\n'+compiler_source(language,naming)
    return files


def main():
    if '--ir-qa' in sys.argv: prepare_ir_qa();return
    files=authored_files()
    if '--check' in sys.argv:
        drift=[str(path) for path,text in files.items() if not path.is_file() or path.read_text()!=text]
        if drift: raise SystemExit('Compiler fixture drift: '+', '.join(drift))
        print(f'Verified {len(files)} compiler feature artifacts.')
    else:
        for path,text in files.items():path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
        print(f'Wrote {len(files)} compiler feature artifacts.')


if __name__=='__main__':main()
