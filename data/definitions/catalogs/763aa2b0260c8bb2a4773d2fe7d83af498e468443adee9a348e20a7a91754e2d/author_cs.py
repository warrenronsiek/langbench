"""Evaluator-only import and mechanical golfing of the retained CS control specimens."""
import argparse
import ast
import hashlib
import io
import json
import keyword
import re
import string
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT.parents[1] / "tasks"
FAMILIES = ('cache','configuration','expressions','intervals','inventory','ledger','planner','policy','streaming','workflow')
LANGUAGES = ('python','javascript','rust','c')
OPERATORS = ('>>=','<<=','..=','===','!==','=>','->','::','..','&&','||','==','!=','<=','>=','<<','>>','+=','-=','*=','/=','%=','++','--','&=','|=','^=','**','//',':=','?.','??')
RESERVED = set(keyword.kwlist) | set('as async await break const continue crate do dyn else enum export extern false fn for function if impl in int let long loop match mod move mut null pub ref return self Self static str struct super switch trait true type typeof union unsafe use var void where while yield'.split())


def digest(value):
    return hashlib.sha256(value).hexdigest()


def short_names(source):
    existing = set(re.findall(r'\b[A-Za-z_][A-Za-z0-9_]*\b', source))
    chosen = {}
    candidates = list(string.ascii_letters) + [a+b for a in string.ascii_lowercase for b in string.ascii_lowercase]
    available = (name for name in candidates if name not in existing and name not in RESERVED)
    for name in sorted(existing):
        if re.fullmatch(r'v\d+', name):
            chosen[name] = next(available)
    return chosen


class PythonGolf(ast.NodeTransformer):
    def __init__(self, names):
        self.names = names
        self.contractions = 0

    def visit_Name(self, node):
        node.id = self.names.get(node.id, node.id)
        return node

    def visit_arg(self, node):
        node.arg = self.names.get(node.arg, node.arg)
        return node

    def visit_Attribute(self, node):
        self.generic_visit(node)
        node.attr = self.names.get(node.attr, node.attr)
        return node

    def visit_keyword(self, node):
        self.generic_visit(node)
        node.arg = self.names.get(node.arg, node.arg)
        return node

    def visit_ClassDef(self, node):
        node.name = self.names.get(node.name, node.name)
        return self.generic_visit(node)

    def visit_FunctionDef(self, node):
        node.name = self.names.get(node.name, node.name)
        self.generic_visit(node)
        body = []
        index = 0
        while index < len(node.body):
            first = node.body[index]
            following = node.body[index + 1] if index + 1 < len(node.body) else None
            if isinstance(first, ast.If) and not first.orelse and len(first.body) == 1 and isinstance(first.body[0], ast.Return) and isinstance(following, ast.Return):
                body.append(ast.Return(ast.IfExp(first.test, first.body[0].value, following.value)))
                self.contractions += 1
                index += 2
                continue
            body.append(first)
            index += 1
        node.body = body
        return node

    def visit_If(self, node):
        self.generic_visit(node)
        if len(node.body) == len(node.orelse) == 1:
            left, right = node.body[0], node.orelse[0]
            if isinstance(left, ast.Return) and isinstance(right, ast.Return):
                self.contractions += 1
                return ast.Return(ast.IfExp(node.test, left.value, right.value))
            if isinstance(left, ast.Assign) and isinstance(right, ast.Assign) and len(left.targets) == len(right.targets) == 1 and isinstance(left.targets[0], ast.Name) and isinstance(right.targets[0], ast.Name) and left.targets[0].id == right.targets[0].id:
                self.contractions += 1
                return ast.Assign(left.targets, ast.IfExp(node.test, left.value, right.value))
        return node


def needs_space(previous, current):
    if not previous or not current:
        return False
    if (previous[-1].isalnum() or previous[-1] == '_') and (current[0].isalnum() or current[0] == '_'):
        return True
    return previous[-1] + current[0] in OPERATORS or previous[-1] + current[0] in ('/*','//')


def compact_python(source):
    tree = ast.parse(source)
    transform = PythonGolf(short_names(source))
    tree = ast.fix_missing_locations(transform.visit(tree))
    lines = ast.unparse(tree).splitlines()
    # Join adjacent simple statements in the same suite, then make one-statement
    # suites inline. No parser source is executed by this authoring operation.
    joined = []
    compound = ('def ', 'class ', 'if ', 'elif ', 'else:', 'for ', 'while ', 'try:', 'except ', 'finally:', 'with ', '@')
    for line in lines:
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if joined and indent == joined[-1][0] and not line.lstrip().startswith(compound) and not joined[-1][1].endswith(':') and not joined[-1][1].lstrip().startswith(compound):
            joined[-1] = (indent, joined[-1][1] + ';' + line.lstrip())
        else:
            joined.append((indent, line.lstrip()))
    index = 0
    while index + 1 < len(joined):
        depth, text = joined[index]
        inner_depth, inner = joined[index + 1]
        after = joined[index + 2][0] if index + 2 < len(joined) else -1
        if text.endswith(':') and inner_depth == depth + 4 and after <= depth and not inner.startswith(compound):
            joined[index:index+2] = [(depth, text + inner)]
        else:
            index += 1
    prepared = '\n'.join(' ' * (depth // 4) + text for depth, text in joined) + '\n'
    tokens = tokenize.generate_tokens(io.StringIO(prepared).readline)
    output = []
    previous = ''
    depth = 0
    beginning = True
    for token in tokens:
        kind, text = token.type, token.string
        if kind == tokenize.INDENT:
            depth += 1
        elif kind == tokenize.DEDENT:
            depth -= 1
        elif kind == tokenize.NEWLINE:
            output.append('\n'); previous = ''; beginning = True
        elif kind in (tokenize.NL, tokenize.COMMENT, tokenize.ENDMARKER, tokenize.ENCODING):
            continue
        else:
            if beginning:
                output.append(' ' * depth); beginning = False
            if needs_space(previous, text):
                output.append(' ')
            output.append(text); previous = text
    result = ''.join(output).rstrip() + '\n'
    ast.parse(result)
    return result, transform.contractions


def native_tokens(source, language):
    result = []
    index = 0
    while index < len(source):
        char = source[index]
        if char.isspace():
            index += 1; continue
        if language == 'c' and char == '#' and not source[source.rfind('\n',0,index)+1:index].strip():
            end = source.find('\n',index)
            end = len(source) if end < 0 else end
            result.append(source[index:end]); index = end; continue
        if source.startswith('//',index):
            end = source.find('\n',index); index = len(source) if end < 0 else end; continue
        if source.startswith('/*',index):
            end = source.find('*/',index+2)
            if end < 0:raise ValueError('unterminated authored comment')
            index = end + 2; continue
        if char == '"' or char == "'" and language != 'rust':
            quote = char; end = index + 1
            while end < len(source):
                if source[end] == '\\':end += 2;continue
                if source[end] == quote:break
                end += 1
            if end >= len(source):raise ValueError('unterminated authored string')
            result.append(source[index:end+1]); index = end+1; continue
        if char == "'" and language == 'rust':
            literal = re.match(r"'(?:\\.|[^'\\])'",source[index:])
            lifetime = re.match(r"'[A-Za-z_][A-Za-z0-9_]*",source[index:])
            token = literal.group() if literal else lifetime.group() if lifetime else "'"
            result.append(token); index += len(token); continue
        if char == '/' and language == 'javascript' and (not result or result[-1] in ('(', '=', ',', ':', 'return', '[', '!', '?')):
            literal = re.match(r'/((?:\\.|[^/\\\n])*)/[a-z]*',source[index:])
            if literal:
                result.append(literal.group()); index += len(literal.group()); continue
        match = re.match(r'[A-Za-z_][A-Za-z0-9_]*|[0-9][0-9_]*(?:\.[0-9]+)?(?:i64|usize|u8)?',source[index:])
        if match:
            result.append(match.group()); index += len(match.group()); continue
        operator = next((op for op in OPERATORS if source.startswith(op,index)),None)
        result.append(operator or char); index += len(operator or char)
    return result


def contract_braces(tokens):
    tokens = list(tokens); changes = 0; index = 0
    while index < len(tokens):
        if tokens[index] != '{':index += 1;continue
        control = index > 0 and tokens[index - 1] in ('else', 'do')
        if index and tokens[index - 1] == ')':
            depth = 1; before = index - 2
            while before >= 0 and depth:
                if tokens[before] == ')':depth += 1
                if tokens[before] == '(':depth -= 1
                before -= 1
            control = before >= 0 and tokens[before] in ('if','while','for')
        end = index + 1
        while end < len(tokens) and tokens[end] not in ('{','}'):
            end += 1
        body = tokens[index+1:end]
        if control and end < len(tokens) and tokens[end] == '}' and body and body[0] in ('return','break','continue') and body[-1] == ';' and body.count(';') == 1:
            tokens[index:end+1] = body; changes += 1; index += len(body)
        else:index += 1
    return tokens, changes


def join_native(tokens, language):
    output = []; previous = ''
    for token in tokens:
        if language == 'c' and token.startswith('#'):
            if output and output[-1] != '\n':output.append('\n')
            output.extend([token,'\n']);previous='';continue
        literal_boundary = language == 'rust' and previous and (previous[-1].isalnum() or previous[-1]=='_') and token.startswith(('"', "'")) and previous not in ('b','r','br')
        if needs_space(previous,token) or literal_boundary:output.append(' ')
        output.append(token); previous=token
    return ''.join(output).rstrip() + '\n'


def compact_native(source, language):
    return join_native(native_tokens(source,language),language)


def golf(source, language):
    if language == 'python':
        return compact_python(source)
    names = short_names(source)
    tokens = [names.get(token,token) for token in native_tokens(source,language)]
    changes = 0
    if language in ('c','javascript'):
        tokens, changes = contract_braces(tokens)
    if language == 'rust':
        for index in range(len(tokens)-4):
            if tokens[index] in ('"EMPTY"','"ERROR"') and tokens[index+1:index+5] == ['.','to_string','(',')']:
                tokens[index+2]='into';changes += 1
    return join_native(tokens,language), changes


def emitted_files():
    files = {}
    for family in FAMILIES:
        old = ORIGINAL/family; folder = ROOT/('cs-'+family)
        task = json.loads((old/'task.json').read_text()); task.update(id='cs-'+family,domain='cs')
        files[folder/'task.json'] = json.dumps(task,indent=2)+'\n'
        files[folder/'contract.md'] = (old/'contract.md').read_text()
        provenance = {'origin':'model-authored synthetic CS tasks imported unchanged from prior calibration','generator':'author_cs.py','original_family':family,'held_out_claim':False,'treatment':'legacy lexical identifier shortening plus compact syntax/layout and conservative language-specific expression/control contractions; mechanical golf, not globally minimal code','native_validation':'all saved reference cases and per-language starter outputs must agree across representations; finite examples do not prove universal equivalence','original_files':[],'measurements':[]}
        for language in LANGUAGES:
            original = old/'variants'/language/'descriptive'
            short = old/'variants'/language/'short'
            meta = json.loads((original/'variant.json').read_text())
            source = meta['source']; meta.pop('naming');meta.update(task='cs-'+family)
            if language == 'python':meta['build']='python3 -m py_compile solution.py runner.py'
            if language == 'javascript':meta['build']='node --check solution.mjs && node --check runner.mjs'
            if language == 'rust':meta['build']='rustc --edition=2021 --error-format=short runner.rs -o program'
            for condition in ('plain','golfed'):
                path = folder/'variants'/language/condition
                declaration = dict(meta,representation=condition,structure='explicit-control-flow' if condition=='plain' else 'mechanically-golfed-control-flow')
                files[path/'variant.json']=json.dumps(declaration,indent=2)+'\n'
                for runner in (original/'starter').iterdir():
                    if runner.name != source and runner.is_file():files[path/'starter'/runner.name]=runner.read_text()
                for revision in ('starter','reference'):
                    plain = (original/revision/source).read_text()
                    if condition == 'plain':value=plain
                    else:
                        value, contractions = golf((short/revision/source).read_text(),language)
                        provenance['measurements'].append({'language':language,'revision':revision,'plain_bytes':len(plain.encode()),'golfed_bytes':len(value.encode()),'plain_lines':len(plain.splitlines()),'golfed_lines':len(value.splitlines()),'expression_or_control_contractions':contractions})
                    files[path/revision/source]=value
            for revision in ('starter','reference'):
                for base in (original,short):
                    file=base/revision/source;provenance['original_files'].append({'path':str(file.relative_to(ROOT.parents[1])),'sha256':digest(file.read_bytes())})
        for name in ('task.json','contract.md'):
            provenance['original_files'].append({'path':str((old/name).relative_to(ROOT.parents[1])),'sha256':digest((old/name).read_bytes())})
        files[folder/'authoring.json']=json.dumps(provenance,indent=2)+'\n'
    return files


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    files=emitted_files()
    for path,value in files.items():
        if args.check:
            if not path.exists() or path.read_text()!=value:raise SystemExit('authored bytes differ: '+str(path))
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_text(value)
    print(json.dumps({'families':10,'variants':80,'files':len(files),'check':args.check}))

if __name__=='__main__':main()
