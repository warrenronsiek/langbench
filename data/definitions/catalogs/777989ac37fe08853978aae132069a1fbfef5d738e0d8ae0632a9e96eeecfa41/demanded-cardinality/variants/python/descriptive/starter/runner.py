"""Fixed request transport and isolated compile/portable-execution caller."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import relational

# Cache pristine public bytes before any compiler module is imported anywhere.
PROGRAM_FILES={name:Path(__file__).with_name(name).read_bytes()for name in
    ('solution.py','relational.py','values.py','runner.py','API.md','SCHEMA.md','TOOLCHAIN.md','TASK.md','public-tests.json')
    if Path(__file__).with_name(name).is_file()}
COMPILE_WORKER='''import contextlib,json,sys
sys.path.insert(0,'.')
request=json.load(sys.stdin)
before=json.dumps(request,sort_keys=True,separators=(',',':'))
with contextlib.redirect_stdout(sys.stderr):
    import solution
    plan=solution.compile_query(request)
assert json.dumps(request,sort_keys=True,separators=(',',':'))==before,'compile_query mutated caller input'
sys.stdout.write(json.dumps(plan,separators=(',',':'),allow_nan=False))
'''


class RequestFailure(ValueError):
    def __init__(self,phase,cause):
        self.phase=phase
        super().__init__(phase+' failed: '+str(cause))


def _portable_plan(request):
    with TemporaryDirectory(prefix='relational-compile-')as temporary:
        directory=Path(temporary)
        for name,contents in PROGRAM_FILES.items():(directory/name).write_bytes(contents)
        result=subprocess.run([sys.executable,'-I','-c',COMPILE_WORKER],cwd=directory,
            input=json.dumps(request,separators=(',',':')),capture_output=True,text=True)
    if result.returncode!=0:raise ValueError('compile worker failed: '+result.stderr[-4000:])
    if len(result.stdout.encode())>33554432:raise ValueError('compiled plan byte bound')
    return json.loads(result.stdout)


def evaluate_request(request):
    """The compiler worker receives schema/query only, before runtime databases."""
    schema=request['schema']
    try:plan=_portable_plan({'schema':schema,'query':request['query']})
    except Exception as failure:raise RequestFailure('compile',failure)from failure
    try:relational.validate_plan(plan,schema)
    except Exception as failure:raise RequestFailure('plan',failure)from failure
    results=[]
    try:
        for database in request['databases']:
            try:rows=relational.execute(plan,database,schema)
            except relational.Cardinality:
                results.append({'error':'CARDINALITY'});continue
            rows.sort(key=lambda row:tuple((value is not None,value if value is not None else 0)for value in row))
            results.append(rows)
    except Exception as failure:raise RequestFailure('execute',failure)from failure
    return {'results':results}


def main():
    for line in sys.stdin:
        if not line.strip():continue
        try:result=evaluate_request(json.loads(line))
        except RequestFailure as failure:result={'error':failure.phase}
        print(json.dumps(result,separators=(',',':'),allow_nan=False),flush=True)


if __name__=='__main__':main()
