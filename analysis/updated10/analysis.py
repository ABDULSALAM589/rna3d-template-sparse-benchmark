from pathlib import Path
import argparse, glob, zipfile, json, hashlib, itertools, math, re
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=argparse.ArgumentParser();P.add_argument('--source',default='/mnt/data');P.add_argument('--out',default=str(Path(__file__).resolve().parent));args=P.parse_args()
source=Path(args.source);out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
models=['RhoFold+','NuFold','trRosettaRNA2','Protenix']; ids=['R1209','R1205','R1296','R1288','R1242','R1212','8YDC_A','8HZL_B','9DIB_B','8XTP_A']
metrics={'tm_score_native_observed':'TM-score','rmsd_c3_kabsch':'RMSD (Å)','lddt_heavy_atom':'lDDT','inf_all':'INF-All','inf_wc':'INF-WC','inf_non_wc':'INF-NWC','inf_stack':'INF-Stack'}
perf=['mean_plddt_100','inference_seconds','runtime_seconds','peak_device_vram_mib_sampled','torch_peak_allocated_mib','torch_peak_reserved_mib']
sha=lambda x:hashlib.sha256(x).hexdigest()
frames=[]; provenance=[]; protocols=[]; inputs={}; refhash=sha((source/'RNA3D_Updated10_Evaluation_References.zip').read_bytes())
for f in sorted(source.glob('*Updated10*Evidence.zip')):
 with zipfile.ZipFile(f) as z:
  if 'per_prediction_scores.csv' not in z.namelist():continue
  h=json.loads(z.read('evaluation_sha256.json'));assert all(sha(z.read(k))==v for k,v in h.items())
  d=pd.read_csv(z.open('per_prediction_scores.csv'));p=json.loads(z.read('evaluation_protocol.json'));model=d.model.iloc[0];assert len(d)==20 and d.model.nunique()==1 and set(d.inference_id)==set(ids) and not d.duplicated(['inference_id','condition']).any();assert p['reference_zip_sha256']==refhash
  a=source/Path(p['sources'][0]['archive']).name;assert sha(a.read_bytes())==p['sources'][0]['sha256']
  with zipfile.ZipFile(a) as az:
   for t in ids:
    for c in ['baseline','msa']:
     b=az.read(f'runs/{c}/{t}/input.a3m'); key=(t,c)
     if key in inputs:assert inputs[key]==b,(model,key)
     else:inputs[key]=b
  frames.append(d);protocols.append(p);provenance.append(dict(model=model,evidence=f.name,evidence_sha256=sha(f.read_bytes()),verified_files=len(h),inference_archive=a.name,inference_sha256=sha(a.read_bytes()),reference_sha256=refhash,usalign_commit=p['usalign_commit'],usalign_binary_sha256=p['usalign_binary_sha256']))
assert len(frames)==4 and {d.model.iloc[0] for d in frames}==set(models)
for k in ['reference_zip_sha256','usalign_tag','usalign_commit','usalign_binary_sha256','tm_score','rmsd','lddt','inf','primary','high_coverage_threshold']:
 assert len({str(p[k]) for p in protocols})==1,k
D=pd.concat(frames,ignore_index=True); D['cluster']=D.inference_id.replace({'R1209':'RRE_family','R1296':'RRE_family'}); D['coverage_tier']=D.coverage_tier.fillna('UNRESOLVED');assert D.groupby('inference_id').native_sha256.nunique().max()==1
assert D.groupby(['inference_id','condition']).input_msa_depth.nunique().max()==1
D.to_csv(out/'all_predictions_80.csv',index=False);pd.DataFrame(provenance).to_csv(out/'source_provenance.csv',index=False)
meta=pd.read_csv(source/'RNA3D_MSA_Exploratory_Updated10.csv').set_index('inference_id');mrows=[]
def records(b):
 r=[]
 for l in b.decode().splitlines():
  if l.startswith('>'):r.append('')
  elif l.strip():r[-1]+=l.strip()
 return [re.sub('[a-z]','',s).upper().replace('T','U') for s in r]
for t in ids:
 seqs=records(inputs[t,'msa']);q=records(inputs[t,'baseline']);assert len(q)==1 and q[0]==seqs[0]==meta.loc[t,'sequence'];a=np.array([list(x) for x in seqs]);valid=np.isin(a,list('ACGU'));L=a.shape[1];n=[]
 for i in range(len(a)):
  both=valid[i]&valid;ov=both.sum(1);same=((a[i]==a)&both).sum(1);n.append(max(1,int(((ov>=math.ceil(.5*L))&(same/np.maximum(ov,1)>=.8)).sum())))
 mrows.append(dict(inference_id=t,length=L,cluster='RRE_family' if t in ['R1209','R1296'] else t,full_depth=meta.loc[t,'actual_full_msa_depth'],supplied_depth=len(seqs),neff80_supplied=float(np.sum(1/np.array(n))),input_msa_sha256=sha(inputs[t,'msa']),baseline_sha256=sha(inputs[t,'baseline']),rna_family=meta.loc[t,'rna_family'],audit_flags=meta.loc[t,'audit_flags']))
M=pd.DataFrame(mrows);M.to_csv(out/'target_msa_metadata.csv',index=False)
assert all(D[D.condition=='msa'].set_index('inference_id').input_msa_depth==D[D.condition=='msa'].inference_id.map(M.set_index('inference_id').supplied_depth).values)
B=D[D.condition=='baseline'].set_index(['model','inference_id']);A=D[D.condition=='msa'].set_index(['model','inference_id']); W=B[['cluster','coverage_tier','length']].copy()
for k in list(metrics)+perf+['predicted_tm_score']:
 W[k+'_baseline']=B[k];W[k+'_msa']=A[k];W[k+'_delta']=A[k]-B[k]
W=W.reset_index().merge(M[['inference_id','supplied_depth','full_depth','neff80_supplied']],on='inference_id',validate='many_to_one');W.to_csv(out/'paired_targets_40.csv',index=False)
H=W[W.coverage_tier=='HIGH_COVERAGE'];assert len(H)==32 and H.cluster.nunique()==7

def signflip(x):
 x=np.asarray(x,float); signs=np.array(list(itertools.product([-1,1],repeat=len(x)))); return float(np.mean(np.abs(signs@x)>=abs(x.sum())-1e-12))
def holm(p):
 p=np.asarray(p,float); ix=np.argsort(p); a=np.empty(len(p));a[ix]=np.minimum(1,np.maximum.accumulate(p[ix]*(len(p)-np.arange(len(p)))));return a
rng=np.random.default_rng(101)
def desc(x):
 x=np.asarray(x,float);return dict(n=len(x),mean=x.mean(),median=np.median(x),sd=x.std(ddof=1),improved=int((x>0).sum()),worsened=int((x<0).sum()),ties=int((x==0).sum()))
def test(x):
 x=np.asarray(x,float);boot=x[rng.integers(0,len(x),(50000,len(x)))].mean(1);return dict(n_clusters=len(x),cluster_mean=x.mean(),cluster_median=np.median(x),cluster_sd=x.std(ddof=1),effect_dz=x.mean()/x.std(ddof=1) if x.std(ddof=1)>0 else np.nan,ci_low=np.quantile(boot,.025),ci_high=np.quantile(boot,.975),p_exact_signflip=signflip(x))
rows=[];sens=[]
for model in models:
 for k,label in metrics.items():
  d=H[H.model==model].dropna(subset=[k+'_delta']);sign=-1 if k.startswith('rmsd') else 1;x=sign*d[k+'_delta'];cl=sign*d.groupby('cluster')[k+'_delta'].mean();b=d[k+'_baseline'].mean();a=d[k+'_msa'].mean();rows.append(dict(model=model,metric=label,baseline=b,msa=a,relative_improvement_pct=100*sign*(a-b)/b,**desc(x),**test(cl)))
  for cohort,e in [('all_mapped',W[W.model==model]),('omit_R1296',d[d.inference_id!='R1296']),('omit_R1209',d[d.inference_id!='R1209'])]:
   e=e.dropna(subset=[k+'_delta']);v=sign*e.groupby('cluster')[k+'_delta'].mean();sens.append(dict(model=model,metric=label,cohort=cohort,n_targets=len(e),target_mean=(sign*e[k+'_delta']).mean(),n_clusters=len(v),cluster_mean=v.mean(),p_exact_signflip=signflip(v)))
T=pd.DataFrame(rows);T['p_holm_family']=np.nan
for ix in [T.index[T.metric=='TM-score'],T.index[T.metric!='TM-score']]:T.loc[ix,'p_holm_family']=holm(T.loc[ix,'p_exact_signflip'])
T.to_csv(out/'paired_structural_statistics.csv',index=False);pd.DataFrame(sens).to_csv(out/'sensitivity_analysis.csv',index=False)
# Cross-model average: first average model effects within each target, then related targets within cluster. Not 32 independent samples.
pooled=[]
for k,label in metrics.items():
 sign=-1 if k.startswith('rmsd') else 1;d=H.groupby(['cluster','inference_id'])[k+'_delta'].mean().dropna()*sign;cl=d.groupby('cluster').mean();pooled.append(dict(metric=label,**desc(d),**test(cl)))
O=pd.DataFrame(pooled);O['p_holm_7']=holm(O.p_exact_signflip);O.to_csv(out/'across_model_cluster_statistics.csv',index=False)
# Cross-model pairwise comparisons of MSA TM-score, six pairwise tests; no independent model-level samples.
R=[]
for m1,m2 in itertools.combinations(models,2):
 p=H.pivot(index=['cluster','inference_id'],columns='model',values='tm_score_native_observed_msa');x=(p[m2]-p[m1]);cl=x.groupby('cluster').mean();R.append(dict(model_1=m1,model_2=m2,mean_difference_m2_minus_m1=x.mean(),**test(cl)))
R=pd.DataFrame(R);R['p_holm_6']=holm(R.p_exact_signflip);R.to_csv(out/'msa_tm_pairwise_models.csv',index=False)
# Exact rank permutation tests on 7 cluster means. No pooling models as independent targets.
def corr(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);a=stats.rankdata(x);b=stats.rankdata(y);a=a-a.mean();b=b-b.mean();den=np.linalg.norm(a)*np.linalg.norm(b)
 if den==0:return np.nan,np.nan
 obs=a@b/den;perm=np.array(list(itertools.permutations(b)));p=np.mean(np.abs(perm@a/den)>=abs(obs)-1e-12);return obs,p
C=[]
for model in models+['Across-model mean']:
 d=H if model=='Across-model mean' else H[H.model==model];d=d.groupby('cluster').mean(numeric_only=True)
 for x in ['supplied_depth','neff80_supplied','length']:
  for k in ['tm_score_native_observed','lddt_heavy_atom']:
   for y in [k+'_delta',k+'_msa']:
    v=d[[x,y]].dropna();r,p=corr(v[x],v[y]);C.append(dict(model=model,predictor=x,outcome=y,n_clusters=len(v),spearman_rho=r,p_exact_permutation=p))
for model in models:
 d=H[H.model==model].groupby('cluster').mean(numeric_only=True)
 for c in ['baseline','msa','delta']:
  for k in ['tm_score_native_observed','lddt_heavy_atom']:
   x='mean_plddt_100_'+c;y=k+'_'+c;v=d[[x,y]].dropna();r,p=corr(v[x],v[y]);C.append(dict(model=model,predictor=x,outcome=y,n_clusters=len(v),spearman_rho=r,p_exact_permutation=p))
C=pd.DataFrame(C);C['p_holm_all_exploratory']=holm(C.p_exact_permutation);C.to_csv(out/'exploratory_correlations.csv',index=False)
P=[]
for model in models:
 for k in perf+['predicted_tm_score']:
  d=W[W.model==model].dropna(subset=[k+'_delta']);
  if not len(d):continue
  b=d[k+'_baseline'].mean();a=d[k+'_msa'].mean();P.append(dict(model=model,metric=k,n_pairs=len(d),baseline_mean=b,msa_mean=a,delta_mean=a-b,relative_change_pct=100*(a-b)/b if b else np.nan,baseline_median=d[k+'_baseline'].median(),msa_median=d[k+'_msa'].median()))
pd.DataFrame(P).to_csv(out/'performance_descriptive.csv',index=False)
# Publication-ready descriptive charts; each dot is a target, with family dependence documented.
plt.rcParams.update({'font.size':10,'figure.dpi':150,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(8,4.3));x=np.arange(4);q=T[T.metric=='TM-score'].set_index('model').loc[models];ax.bar(x-.18,q.baseline,.36,label='Baseline');ax.bar(x+.18,q.msa,.36,label='MSA');ax.set_xticks(x,models);ax.set_ylabel('Mean native-observed TM-score');ax.set_ylim(0,.34);ax.legend(frameon=False);ax.set_title('Eight high-coverage targets: descriptive means');fig.tight_layout();fig.savefig(out/'tm_score_means.png',dpi=200);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.5));p=H.pivot(index='inference_id',columns='model',values='tm_score_native_observed_delta').loc[[t for t in ids if t in H.inference_id.values],models];im=ax.imshow(p,cmap='RdBu',vmin=-.15,vmax=.15,aspect='auto');ax.set_xticks(range(4),models);ax.set_yticks(range(len(p)),p.index);ax.set_title('Target-level TM-score change (MSA − baseline)');
for i in range(len(p)):
 for j in range(4):ax.text(j,i,f'{p.iloc[i,j]:+.3f}',ha='center',va='center',fontsize=9)
fig.colorbar(im,ax=ax,label='TM-score difference');fig.tight_layout();fig.savefig(out/'tm_delta_heatmap.png',dpi=200);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.4));q=T[T.metric=='TM-score'].set_index('model').loc[models];ax.errorbar(q.cluster_mean,range(4),xerr=[q.cluster_mean-q.ci_low,q.ci_high-q.cluster_mean],fmt='o',capsize=4);ax.axvline(0,color='gray',ls='--');ax.set_yticks(range(4),models);ax.invert_yaxis();ax.set_xlabel('Cluster-weighted TM-score change (95% percentile bootstrap CI)');ax.set_title('Exploratory effect estimates (7 clusters; 50,000 resamples)');fig.tight_layout();fig.savefig(out/'tm_cluster_effects.png',dpi=200);plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4.5));d=H.groupby('cluster').mean(numeric_only=True);ax.scatter(d.neff80_supplied,d.tm_score_native_observed_delta);ax.set_xscale('log');ax.set_xlabel('Supplied alignment Neff80 (log scale)');ax.set_ylabel('Mean TM-score gain across 4 models');
for t,r in d.iterrows():ax.annotate(t,(r.neff80_supplied,r.tm_score_native_observed_delta),xytext=(4,4),textcoords='offset points',fontsize=8)
fig.tight_layout();fig.savefig(out/'neff_vs_tm_gain.png',dpi=200);plt.close(fig)
print('CHECKSUMS',sum(p['verified_files'] for p in provenance));print('TM',T[T.metric=='TM-score'].to_string(index=False));print('POOLED',O.to_string(index=False));print('PAIRWISE',R.to_string(index=False));print('CORR',C[(C.model=='Across-model mean') & C.outcome.str.contains('tm_score')].to_string(index=False));print('METADATA',M[['inference_id','supplied_depth','neff80_supplied']].to_string(index=False));print('OTHER',T[T.metric!='TM-score'][['model','metric','mean','p_exact_signflip','p_holm_family']].to_string(index=False));print('SENS',pd.DataFrame(sens).query('metric=="TM-score"').to_string(index=False));print('PERF',pd.DataFrame(P).to_string(index=False));print('TARGET',H.pivot(index='inference_id',columns='model',values='tm_score_native_observed_delta').to_string())
