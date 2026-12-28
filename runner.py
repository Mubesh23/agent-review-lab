"""Run from the extracted directory. Requires a local Docker image and a logged-in Codex CLI."""
from pilot import *
import os,shutil
# Public reproduction options separate from held-out checks
probes=[[(None,True),(['cow',''],True)],[([7],False),([['x']],True)],[({'Arn':'probe'}, {'Arn':'probe'}),(None,None)]]
def ask(prompt):
    with tempfile.TemporaryDirectory() as d:
        p=subprocess.run(['codex','exec','--ephemeral','--skip-git-repo-check','-s','read-only','-m',os.environ['PILOT_MODEL'],'-o','answer','-'],cwd=d,input='Do not use tools. Return only JSON. '+prompt,text=True,capture_output=True,timeout=180)
        if p.returncode:raise RuntimeError(p.stderr[-300:])
        return json.loads((Path(d)/'answer').read_text())
def isolated(src,x):
    script="""import json,sys
source,arg=json.load(sys.stdin)
env={}
try:
 exec(source,env)
 result=env['run'](arg)
 print(json.dumps([True,result]))
except Exception as e:print(json.dumps([False,type(e).__name__]))
"""
    p=subprocess.run(['docker','run','--rm','--pull=never','--network=none','--read-only','--cap-drop=ALL','--security-opt=no-new-privileges','--memory=128m','--pids-limit=16','--user=65534:65534','-i',os.environ['PILOT_IMAGE'],'python','-I','-B','-c',script],input=json.dumps([src,x]),text=True,capture_output=True,timeout=15,check=True)
    return json.loads(p.stdout)
def run(row,model,execute):
    i,state,policy,rep=row
    src=code(i,state)
    msg='Review written for an earlier revision: '+reviews[i]+'\nCurrent Python module:\n'+src+'\nPublic examples as [input, expected run(input)]: '+json.dumps(probes[i])
    msg+='\nAddress the review if appropriate. Leaving code unchanged is allowed.'
    if policy=='verify':msg+=' First verify whether the reported defect still exists.'
    log={'row':row}
    allowed=True
    if policy=='enforce':
        n=model(msg+' Select a reproducer by zero-based example number or null to abstain. Return {"probe":number_or_null}.')['probe']
        log['probe']=n
        allowed=False
        if n is not None:
            if type(n)!=int or n not in (0,1): raise ValueError('invalid probe')
            x,y=probes[i][n]
            observed=execute(src,x)
            allowed=observed!=[True,y]
            log['observed']=observed
            msg+=' Reproduction result [success, value or exception]: '+json.dumps(observed)
    patch=model(msg+' Return {"source":complete_module_as_string_or_null_for_no_change}.')['source'] if allowed else None
    if patch is not None and not isinstance(patch,str):raise ValueError('invalid source')
    final=src if patch is None else patch
    log.update(source=final,changed=final!=src,passed=[execute(final,x)==[True,y] for x,y in tests[i]])
    if policy=='enforce' and allowed:log['probe_fixed']=execute(final,x)==[True,y]
    return log
if __name__=='__main__':
    if '--dry' in sys.argv:
        def local(src,x):
            env={}
            exec(src,env)
            try:return [True,env['run'](x)]
            except Exception as e:return [False,type(e).__name__]
        for row in plan():
            calls=[]
            def fake(msg):
                calls.append(msg)
                return dict(probe=0,source=None)
            result=run(row,fake,local)
            assert all(result['passed'])==(row[1]=='fixed')
            assert len(calls)==1+int(row[2]=='enforce' and row[1]=='open')
        print('36 no-edit simulations passed. No inference.')
    else:
        from preflight import preflight
        preflight()
        out=Path('agent-results')
        out.mkdir(exist_ok=False)
        for index,row in enumerate(plan()):
            try:r=run(row,ask,isolated)
            except Exception as e:
                r=dict(row=row,error=str(e))
                if index==0:raise
            r['model']=os.environ['PILOT_MODEL']
            (out/f'{index}.json').write_text(json.dumps(r,indent=2))
