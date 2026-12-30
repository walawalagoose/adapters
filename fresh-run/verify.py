"""Offline check of the preregistered r4 comparison. Run with python -B verify.py."""
from pathlib import Path
import base64, csv, datetime as dt, hashlib, json, math, os, runpy
import statistics as st
from collections import defaultdict
from itertools import product

if not __debug__:
    raise SystemExit("Omit -O to enable verification.")
root = Path(__file__).resolve().parent
def read(p):
    return json.loads((root/p).read_bytes())
def rows(p):
    with (root/p).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def sha(p):
    return hashlib.sha256((root/p).read_bytes()).hexdigest()
def same(x,y):
    assert math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-10),(x,y)
def git(kind, data):
    return hashlib.sha1(kind.encode()+b' '+str(len(data)).encode()+b'\0'+data).digest()
for line in (root/'SHA256SUMS').read_text('utf8').splitlines():
    h,p=line.split('  ',1)
    assert sha(p)==h,p
proof=read('registration/git.json')
commit=proof['commit_content'].encode()
tree=base64.b64decode(proof['tree_base64'])
assert git('commit',commit).hex()==proof['commit']=='39cf07db3ed8c899ca442e864828955e4fc2c9fd'
assert git('tree',tree).hex()==commit.decode().split()[1]
for f in ['selection.json','PROTOCOL.md']:
    assert f.encode()+b'\0'+git('blob',(root/'registration'/f).read_bytes()) in tree
registered=int(next(l for l in commit.decode().splitlines() if l.startswith('committer ')).split()[-2])
selection=read('registration/selection.json')
spec={t['cell']:t['instance_id'] for t in selection['entries']}
assert len(spec)==5 and selection==read('src/mind2act/src/mind2act/parity-selection.json')
checks=read('registration/harbor-reference/deployment.json')['checksums']
controls=rows('controls/r4-cases.csv')
assert len(controls)==90 and all(float(r['r4_oracle'])==100 for r in controls)
base={r['case']:float(r['r4_nop']) for r in controls}
path=root/'src/mind2act/src/mind2act/task-template/tests/grade.py'
assert sha(path)=='b5ee44af543530385e972b3b68c897ebf75f1d8b203a18dc7558408b627edfc1'
grade=runpy.run_path(str(path))['evaluate']
meta=read('src/mind2act/parity_experiment.json')[0]
assert meta['number_of_runs']==3 and meta['parity_benchmark_size']==5
metric=meta['metrics'][0]
info=read('by-round.json')
reg=read('registration.json')
cut=dt.datetime.fromisoformat(reg['cutoff_utc']).timestamp()
assert dt.datetime.fromisoformat(reg['edited_at']).timestamp()<cut
assert cut==dt.datetime(2026,12,29,19,tzinfo=dt.timezone.utc).timestamp()
assert '11:00 a.m. PST on December 29, 2026' in reg['body']
assert [reg['body'].index(v) for v in spec.values()]==sorted(reg['body'].index(v) for v in spec.values())
launch=read('launches.json')
ss=rows('sessions.csv')
sessions={s['slot']:s for s in ss}
assert len(ss)==len(sessions)==32 and len(launch)==33
events=defaultdict(list)
for e in rows('requests.csv'):
    events[e['slot']].append(e)
    assert float(e['start'])>cut
assert set(events)==set(sessions)
assert set(launch)-set(sessions)=={'2-2-original-1'}
assert launch['2-2-original-1']['requests']==0
assert all(dt.datetime.fromisoformat(x['start']).timestamp()>cut for x in launch.values())
for slot,s in sessions.items():
    assert launch[slot]['start']==s['start_utc'] and launch[slot]['end']==s['end_utc']
    folder=root/'receipts'/s['phase']/slot
    c=s['case']
    z=read(folder/'simulation/outcome.json')
    assert sha(folder/'simulation/outcome.json')==s['outcome_sha256']
    assert z['valid'] and z['instance_id']==s['instance']==spec[c]
    assert z['execution']['allow_joints'] is False and z['execution']['bind_agent_ip']
    assert z['ticks']==int(s['ticks']) and int(s['control'])==int(not z['padded_idle_step'])
    os.environ['ROBOT_EXPECT_JOINTS']='0'
    normal=grade(folder/'simulation')
    os.environ['ROBOT_EXPECT_JOINTS']='1'
    assert 'reward' not in grade(folder/'simulation')
    same(z['score'],s['score'])
    same(z['score'],100*normal['reward'])
    if s['side']=='harbor':
        t=read(folder/'trial/result.json')
        assert t['reward_valid'] and t['verifier_environment_mode']=='separate' and t['task_checksum']==checks[c]
        g=read(folder/'trial/verifier/grade.json')
        assert g['expected_joints']=='0' and g['outcome']==z
        same(g['reward'],normal['reward'])
        same((folder/'trial/verifier/reward.txt').read_text(),normal['reward'])
    else:
        assert read(folder/'timing.json')['isolation']=='passed'
    ev=events[slot]
    assert len(ev)==int(s['requests'])==launch[slot]['requests']
    assert sum(int(e['timeout']) for e in ev)==int(s['timeouts'])
    assert sum(int(e['finished']) for e in ev)==int(s['completed'])
    assert {e['model'] for e in ev if int(e['finished'])}=={s['model']}=={'deepseek-v4-1-flash-261214'}
    assert [int(e['seq']) for e in ev if int(e['timeout'])]==[i for i,k in launch[slot]['exceptions'] if k=='TimeoutError']
decisions=rows('decisions.csv')
order=list(product(range(1,4),spec))
assert [(int(x['round']),x['case']) for x in decisions]==order
primary=set()
repeated=[]
def pair(names,phase):
    a=[sessions[t] for t in names]
    assert [t['side'] for t in a]==['original','harbor']
    assert all((int(t['round']),t['case'])==k and t['phase']==phase for t in a)
    return a
for k,d in zip(order,decisions):
    first=pair(d['first'].split(),'initial')
    flagged=any(int(s['timeouts']) for s in first)
    counted=pair(d['counted'].split(),'repeat' if flagged else 'initial')
    if flagged:repeated.append(k)
    else:assert first==counted
    primary.update(d['counted'].split())
assert len(primary)==30 and primary=={s['slot'] for s in ss if int(s['counted'])}
assert repeated==[(1,'E2/easy')]
assert min(t['start_utc'] for t in ss if t['phase']=='repeat')>max(t['end_utc'] for t in ss if t['phase']=='initial')
for study in ('initial','primary'):
    for side in ('original','harbor'):
        sub=[s for s in ss if s['side']==side and (s['phase']=='initial' if study=='initial' else s['slot'] in primary)]
        vals={(int(s['round']),s['case']):float(s['score']) for s in sub}
        assert set(vals)==set(order) and len(sub)==15
        rounds=[st.mean(vals[i,c] for c in spec) for i in range(1,4)]
        a=info[study][side]
        for c in spec:assert a['scores'][c]==[vals[i,c] for i in range(1,4)]
        for x,y in zip(a['rounds'],rounds):same(x,y)
        same(a['mean'],st.mean(rounds))
        same(a['sem'],st.stdev(rounds)/math.sqrt(3))
        assert sum(int(t['control']) for t in sub)==a['control']
        if study=='primary':
            for x,y in zip(metric[side+'_runs'],rounds):same(x,y)
        print(study,side,round(a['mean'],5),round(a['sem'],5))
print('Verified all 32 scored sessions, paired timeout decisions, separate verifier rewards and 32 negative authorization checks.')
