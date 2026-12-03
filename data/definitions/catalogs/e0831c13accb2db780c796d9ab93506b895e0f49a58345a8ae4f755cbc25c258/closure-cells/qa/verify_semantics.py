"""Trusted fixture QA; execute all submitted/reference checker code only in Docker."""
import json
from pathlib import Path
from langbench.catalog.store import Catalog
from langbench.execution.grading import grade_cases
from langbench.execution.sandbox import DockerSandbox

ROOT=Path(__file__).resolve().parents[2]
catalog=Catalog(ROOT)
sandbox=DockerSandbox('langbench-runtime:pilot')
rows=[]
for level in ('closure-values','closure-cells'):
    task=catalog.task(level);variant=catalog.variant(level+'/python/descriptive')
    population=(*task.cases,*task.examples)
    source=catalog.reference(variant)
    gold=grade_cases(catalog,variant,source,sandbox,population)
    assert gold.success,{'level':level,'build':gold.build,'execution':gold.execution,'failed':[c for c in gold.cases if not c.passed][:2]}
    starter_source=(catalog.directory(variant)/'starter'/variant.source).read_text()
    starter=grade_cases(catalog,variant,starter_source,sandbox,population)
    assert starter.build.exit_code==0 and starter.execution is not None and starter.execution.exit_code==0 and starter.protocol_error is None
    assert all(c.passed for c in starter.cases if c.kind=='regression')
    assert all(c.actual=='UNSUPPORTED' for c in starter.cases if c.kind=='feature')
    mutants=[]
    for mutation in json.loads((ROOT/level/'mutations.json').read_text()):
        changed=source.replace(mutation['old'],mutation['new'])
        result=grade_cases(catalog,variant,changed,sandbox,task.cases)
        assert result.build.exit_code==0 and result.execution is not None and result.execution.exit_code==0 and result.protocol_error is None,mutation['id']
        assert not result.success,mutation['id']
        substantive=[c.id for c in result.cases if ' RUN ' in c.expected and c.actual is not None and ' RUN ' in c.actual and c.expected.split(' RUN ',1)[1]!=c.actual.split(' RUN ',1)[1]]
        assert substantive,('No actual RUN mismatch',level,mutation['id'])
        mutants.append({'id':mutation['id'],'normally_executing_killed':True,'actual_RUN_mismatch_cases':substantive,'grade':result.model_dump(mode='json')})
        print('KILLED WITH RUN DIFFERENCE',level,mutation['id'],len(substantive),flush=True)
    rows.append({'level':level,'gold':gold.model_dump(mode='json'),'starter':starter.model_dump(mode='json'),'mutants':mutants})
    print('PASS',level,flush=True)
Path(__file__).with_name('semantic-verification.json').write_text(json.dumps({'purpose':'Python gold compiler+fixedVM versus independent compiler/legacy oracles; exact source frozen separately; no model calls','rows':rows},indent=2)+'\n')
