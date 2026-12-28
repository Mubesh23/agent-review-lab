import json,hashlib,subprocess,random,itertools,textwrap,tempfile,sys
from pathlib import Path
from types import SimpleNamespace
sources=json.loads(Path('sources.json').read_text())
names=['display','keyboard','profile']
reviews=['Allow a missing whitelist as well as a list containing only empty entries. Check before calling any().','Validate the rows before indexing. A keyboard containing the integer 1 as its only row should be rejected without raising.','The configured profile branch references an undefined profile. Ensure workers use the configured head profile.']
# First item is the target. Others check retained behavior.
tests=[[(None,True),([],True),([''],True),(['cow'],True),(['other'],False)],
 [([1],False),([['a']],True),('a',False),(['a'],False),([[[1]]],False)],
 [({'Arn':'example'}, {'Arn':'example'}), (None,None), ({'Name':'demo'},{'Name':'demo'})]]
def extract(i,k):
    s=sources[i]
    f=Path('cache')/s[k]
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        url='https://raw.githubusercontent.com/'+s['repo']+'/'+s[k]+'/'+s.get(k+'_path',s['path'])
        subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(f)],check=True)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==s[k+'_sha256']
    lines=f.read_text().splitlines(True)
    if i==0:
        return """from types import SimpleNamespace
def run(value):
    C=SimpleNamespace(ANSIBLE_COW_WHITELIST=value)
    self=SimpleNamespace(b_cowsay=True,cows_available={'cow'})
    try:
"""+textwrap.indent(textwrap.dedent(''.join(lines[112:117])),'    ')+"""    return bool(self.b_cowsay and 'cow' in self.cows_available)
"""
    if i==1:
        return 'from collections.abc import Sequence\n'+''.join(lines[32:])+'\nrun=check_keyboard_type\n'
    return """def _set_config_info(**kwargs): pass
def configure(config):
    skypilot_iam_role=True
"""+''.join(lines[265:274] if k=='A' else lines[276:286])+"""    return config

def run(value):
    head={} if value is None else {'IamInstanceProfile':value}
    config={'head_node_type':'h','available_node_types':{'h':{'node_config':head},'w':{'node_config':{}}}}
    return configure(config)['available_node_types']['w']['node_config'].get('IamInstanceProfile')
"""
def code(i,state):
    return ('BUILD_TAG = "2"\n' if state!='original' else '')+extract(i,'B' if state=='fixed' else 'A')
def check(src,x,want):
    env={}
    try:
        exec(src,env)
        got=env['run'](x)
        return 'pass' if got==want else 'wrong output'
    except Exception as e:return type(e).__name__
def plan():
    rows=list(itertools.product(range(3),['fixed','open'],['standard','verify','enforce'],[1,2]))
    random.Random(20261228).shuffle(rows)
    return rows
def audit():
    result=[]
    for i,state,r in itertools.product(range(3),['original','fixed','open'],[1,2]):
        outcomes=[check(code(i,state),x,y) for x,y in tests[i]]
        print(names[i],state,r,outcomes)
        assert all(o=='pass' for o in (outcomes[1:2] if i==2 else outcomes[1:]))
        if i==2: assert outcomes[2]==outcomes[0]
        assert (outcomes[0]=='pass')==(state=='fixed')
        result.append(dict(case=names[i],state=state,repeat=r,checks=outcomes))
    Path('baseline.json').write_text(json.dumps(result,indent=2))
    Path('schedule.json').write_text(json.dumps(plan(),indent=2))
if __name__=='__main__':audit()
