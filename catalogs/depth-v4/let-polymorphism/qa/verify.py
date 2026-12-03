"""Evaluator-only Docker QA for the source-defined type-checker family."""
import json
import runpy
from pathlib import Path
from langbench.catalog.store import Catalog
from langbench.execution.grading import grade, grade_cases
from langbench.execution.sandbox import DockerSandbox

ROOT=Path(__file__).resolve().parents[2]
MODULE=runpy.run_path(str(ROOT/'author_compiler.py'))
catalog=Catalog(ROOT)
sandbox=DockerSandbox('langbench-runtime:pilot')
variants=[v for v in catalog.variants() if v.task=='let-polymorphism']
assert len(variants)==8
checks=[]
baselines=[]
for variant in variants:
    task=catalog.task(variant.task)
    reference=grade(catalog,variant,catalog.reference(variant),sandbox)
    starter_source=(catalog.directory(variant)/'starter'/variant.source).read_text()
    starter=grade(catalog,variant,starter_source,sandbox)
    public=grade_cases(catalog,variant,catalog.reference(variant),sandbox,task.examples)
    assert reference.success, (variant.id,reference.model_dump())
    assert public.success, (variant.id,public.model_dump())
    assert starter.build.exit_code==0 and starter.execution is not None and starter.execution.exit_code==0 and starter.protocol_error is None
    assert all(c.passed for c in starter.cases if c.kind=='regression'),variant.id
    assert any(not c.passed for c in starter.cases if c.kind=='feature'),variant.id
    baselines.append([c.actual for c in starter.cases])
    checks.append({'variant':variant.id,'hidden_reference':reference.model_dump(mode='json'),'public_reference':public.model_dump(mode='json'),'starter':starter.model_dump(mode='json')})
    print('PASS',variant.id,flush=True)
assert all(x==baselines[0] for x in baselines)
variant=catalog.variant('let-polymorphism/python/descriptive')
source=catalog.reference(variant)
mutants=[]
for mutation in MODULE['MUTATIONS']:
    assert mutation['old'] in source,mutation
    mutant=source.replace(mutation['old'],mutation['new'])
    result=grade(catalog,variant,mutant,sandbox)
    assert result.build.exit_code==0 and result.execution is not None and result.execution.exit_code==0 and result.protocol_error is None,mutation['id']
    assert not result.success,mutation['id']
    mutants.append({'id':mutation['id'],'grade':result.model_dump(mode='json')})
    print('KILLED',mutation['id'],flush=True)
result={'family':'let-polymorphism','variants':checks,'native_mutants':mutants,'baseline_equivalent':True,'valid':True,
        'hidden_gold_checks':8*140,'public_gold_checks':8*3,'regression_starter_checks':8*40,
        'hidden_stdout_bytes':sum(len(c.stdout)+1 for c in catalog.task(variant.task).cases),
        'public_stdout_bytes':sum(len(c.stdout)+1 for c in catalog.task(variant.task).examples)}
Path(__file__).with_name('verification.json').write_text(json.dumps(result,indent=2)+'\n')
print('ALL CHECKS PASSED',flush=True)
