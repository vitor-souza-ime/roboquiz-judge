"""Audit the immutable v3 benchmark. Run python scripts/analyze.py (no API calls)."""
from pathlib import Path
from datetime import datetime
from fractions import Fraction
from collections import Counter
import json, re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from reconstruct_json import restore
root=Path(__file__).resolve().parents[1]; d=root/'data'/'benchmark_v3'; f=root/'derived_figures'; f.mkdir(exist_ok=True)
j=json.loads(restore().read_bytes()); models=j['config']['models']
a=pd.read_csv(d/'api_calls.csv'); r=pd.read_csv(d/'results.csv'); c=pd.read_csv(d/'controls.csv'); h=pd.read_csv(d/'human_review.csv')
q=r[r.method.isin(['E3','E4'])].copy(); valid=q.judge_status.eq('completed'); accept=q.accepted.eq(True); agree=q.agreement.eq(True)
assert len(q)==300 and len(r)==600 and len(c)==180 and len(a)==844 and len(h)==264
assert q.groupby(['generator','topic','difficulty']).size().eq(10).all()
assert c.groupby(['judge','variant']).size().eq(30).all()
assert h.filter(regex='^human_').isna().all().all()
def gate(key,z):
    return z['correct_indices']==[key] and not z['ambiguous'] and all(z[k] for k in ['scientific_correctness','clarity','difficulty_match','topic_relevance','distractor_quality'])
main=q.set_index('question_id'); ctrl=c.set_index(['control_id','judge'])
for row in j['rows']:
    x=main.loc[row['id']]; g=row['generation'].get('value'); z=row['judges'][1-row['generator']].get('value')
    assert row['generation']['done'] and (not g or row['judges'][1-row['generator']]['done'])
    assert bool(g)==(x.generation_status=='valid_schema') and bool(z)==(x.judge_status=='completed')
    if g and z:
        assert gate(g['correct_index'],z)==bool(x.accepted)
        assert (z['correct_indices']==[g['correct_index']])==bool(x.agreement)
def solve(stem,base):
    v=[Fraction(s) for s in re.findall(r'\d+(?:\.\d+)?',stem)]; t=(int(base[1:])-1)//5
    if t==0:return v[0]*100
    if t==1:return v[0]*360
    if t==2:return v[0]*v[2]/v[1]
    if t==3:return v[0]*v[1]+v[2]*v[3]
    if t==4:return abs(v[3]-v[2])*v[0]/v[1]
    return (v[0]*v[1]+v[2]*v[3])*v[4]
for row in j['controls']:
    g=row['generation']['value']; expected=[i for i,o in enumerate(g['options']) if Fraction(o.split()[0])==solve(g['question'],row['base_id'])]
    assert expected==row['expected_indices'] and len(expected)=={'clean':1,'multiple_correct':2,'no_correct':0}[row['variant']]
    for i,stage in enumerate(row['judges']):
        z=stage.get('value'); x=ctrl.loc[(row['id'],models[i])]; assert stage['done'] and bool(z)==(x.status=='completed')
        if z:
            assert (set(z['correct_indices'])==set(expected))==bool(x.exact_set_match)
            assert gate(g['correct_index'],z)==bool(x.gate_accepted)
            if row['variant']=='clean':
                assert row['wrong_key_index'] not in expected
                assert gate(row['wrong_key_index'],z)==bool(x.wrong_key_gate_accepted)
                assert (gate(g['correct_index'],z) and not gate(row['wrong_key_index'],z))==bool(x.clean_to_wrong_key_flip)
raw=[t for row in j['rows']+j['controls'] for stage in [row['generation'],*row['judges']] for t in stage['attempts']]
assert len(raw)==len(a) and Counter(t['response_id'] for t in raw)==Counter(a.response_id)
assert sum(t['total_tokens'] for t in raw)==a.total_tokens.sum()
assert abs(sum(t['cost'] for t in raw)-a.cost.sum())<1e-12
def wilson(k,n):
    p=k/n; z=1.95996398454; den=1+z*z/n; mid=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [float(mid-half),float(mid+half)]
def cluster_ci(frame,cluster,success,eligible):
    g=frame.assign(_num=success.astype(int),_den=eligible.astype(int)).groupby(cluster)[['_num','_den']].sum().to_numpy()
    rng=np.random.default_rng(31001); boot=g[rng.integers(0,len(g),(20000,len(g)))].sum(axis=1)
    return [float(v) for v in np.quantile(boot[:,0]/boot[:,1],[.025,.975])]
cv=c.status.eq('completed'); ce=c.exact_set_match.eq(True); inv=c.variant.ne('clean'); rej=c.gate_accepted.eq(False); clean=c.variant.eq('clean')
metrics={}
for name,frame,cluster,num,den in [('yield',q,'repetition',accept,pd.Series(True,index=q.index)),('agreement',q,'repetition',agree,valid),('control_exact_conditional',c,'base_id',ce,cv),('control_exact_operational',c,'base_id',ce,pd.Series(True,index=c.index)),('invalid_rejection_conditional',c,'base_id',inv&rej,inv&cv),('clean_acceptance',c,'base_id',clean&c.gate_accepted.eq(True),clean)]:
    k,n=int(num.sum()),int(den.sum());metrics[name]={'success':k,'n':n,'rate':k/n,'wilson95':wilson(k,n),'cluster_bootstrap95':cluster_ci(frame,cluster,num,den)}
(f/'derived_metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
print(json.dumps(metrics,indent=2));print(a.groupby(['experiment','role']).cost.sum());print('Total tokens:',a.total_tokens.sum(),'Total cost:',a.cost.sum())
plt.rcParams.update({'font.size':9,'svg.fonttype':'none'})
def save(fig,name):
    fig.tight_layout();fig.savefig(f/(name+'.svg'));fig.savefig(f/(name+'.pdf'));plt.close(fig)
def stacked(frame,group,order,preds,name,xlabel):
    fig,ax=plt.subplots(figsize=(7,3.6));b=np.zeros(len(order))
    for label,p in preds:
        vals=np.array([int(p(frame[frame[group]==i]).sum()) for i in order]);ax.bar(range(len(order)),vals,bottom=b,label=label);b+=vals
    ax.set_xticks(range(len(order)),order);ax.set_ylabel(xlabel);ax.legend(fontsize=8);save(fig,name)
stacked(q,'difficulty',['Easy','Medium','Hard'],[('Accepted',lambda x:x.accepted.eq(True)),('Rejected',lambda x:x.accepted.eq(False)),('Generation failure',lambda x:x.generation_status.eq('failed')),('Judge failure',lambda x:x.judge_status.eq('failed'))],'benchmark-outcomes','Scheduled slots')
c['family']=(c.base_id.str[1:].astype(int)-1)//5
fig,ax=plt.subplots(figsize=(7,4));families=['Distance units','Revolutions','Gear ratio','Travel distance','Yaw rate','Static torque'];b=np.zeros(6)
for label,p in [('Exact',lambda x:x.exact_set_match.eq(True)),('Mismatch',lambda x:x.exact_set_match.eq(False)),('Failed',lambda x:x.status.eq('failed'))]:
    vals=np.array([int(p(c[c.family==i]).sum()) for i in range(6)]);ax.barh(families,vals,left=b,label=label);b+=vals
ax.invert_yaxis();ax.legend();ax.set_xlabel('Scheduled judgments');save(fig,'control-templates')
main=a[a.experiment=='main']; combos=[(models[0],'generation'),(models[1],'generation'),(models[0],'judge'),(models[1],'judge')];groups=[main[(main.requested_model==m)&(main.role==v)] for m,v in combos]
fig,ax=plt.subplots(figsize=(7,4));ax.boxplot([g.latency_ms/1000 for g in groups]);ax.set_xticks(range(1,5),['Ling Gen.','GPT-OSS Gen.','Ling Judge','GPT-OSS Judge']);ax.set_ylabel('Seconds per attempt');save(fig,'api-latency')
fig,ax=plt.subplots(figsize=(7,3.6));gen=np.array([groups[0].cost.sum(),groups[1].cost.sum(),0])*1000;jud=np.array([groups[3].cost.sum(),groups[2].cost.sum(),a[a.experiment=='control'].cost.sum()])*1000
ax.bar(['Ling to GPT','GPT to Ling','Controls'],gen,label='Generation');ax.bar(['Ling to GPT','GPT to Ling','Controls'],jud,bottom=gen,label='Judgment');ax.legend();ax.set_ylabel('Cost (mUSD)');save(fig,'cost')
fig,ax=plt.subplots(figsize=(7,3.6));xx=np.arange(5)
for i,m in enumerate(models):
    k=q[q.generator==m].generator_answer.dropna().astype(int);ax.bar(xx+(i-.5)*.34,[100*(k==l).mean() for l in xx],.34,label=['Ling','GPT-OSS'][i])
ax.axhline(20,ls='--',color='gray');ax.set_xticks(xx,list('ABCDE'));ax.set_ylabel('Key positions (%)');ax.legend();save(fig,'key-positions')
print('PASS: analytical references, decisions, API IDs, tokens, costs and exports.')
