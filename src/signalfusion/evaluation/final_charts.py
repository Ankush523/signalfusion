"""Code-generated publication figures from the frozen analytical and benchmark runs."""
import argparse
from datetime import date
import json
import math
import os
from pathlib import Path
import yaml
from signalfusion.io import read_csv,write_csv,write_json,sha256


def load_config(path):
    path=Path(path).resolve();root=path.parent.parent
    return {k:root/v for k,v in yaml.safe_load(path.read_text()).items()}


def build(path):
    c=load_config(path);out=c['charts'];out.mkdir(parents=True,exist_ok=False)
    os.environ.setdefault('MPLCONFIGDIR',str(Path('data/cache/matplotlib').resolve()))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({'font.family':'Arial','font.size':10,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
    rows=read_csv(c['analytics_run']/'technology_scores.csv')
    meta=json.loads((c['analytics_run']/'run.json').read_text())
    for file in ['technology_scores.csv','emerging_ranking.csv','lead_lag_summary.csv']:
        if sha256(c['analytics_run']/file)!=meta['artifacts'][file]:raise ValueError('Baseline artifact changed')
    names={r['technology_id']:r['canonical_name'] for r in rows};techs=sorted(names);months=sorted({r['month'] for r in rows})
    mapping={(r['technology_id'],r['month']):r for r in rows};latest=[mapping[t,months[-1]] for t in techs]
    def val(r,k):return float(r[k]) if r[k]!='' else math.nan
    def save(fig,name):
        fig.savefig(out/(name+'.png'),dpi=170,bbox_inches='tight');fig.savefig(out/(name+'.svg'),bbox_inches='tight');plt.close(fig)
    subtitle=('Corrected baseline · Nov 2024–Oct 2026 · independent team review pending'
              if c.get('remediation_run') else 'Provisional baseline · Nov 2024–Oct 2026 · unresolved Step 23 source findings')
    ranking=read_csv(c['analytics_run']/'emerging_ranking.csv')
    fig,ax=plt.subplots(figsize=(10,4.7));y=list(range(len(ranking)));values=[val(r,'TMI_Change_3M') for r in ranking]
    ax.barh(y,values,color=['#167963' if x>0 else '#a85249' for x in values]);ax.set_yticks(y,[r['canonical_name'] for r in ranking]);ax.invert_yaxis();ax.axvline(0,color='#334155',lw=.8)
    for i,v in enumerate(values):ax.annotate(f'{v:+.2f}',(v,i),xytext=(5 if v>=0 else -5,0),textcoords='offset points',va='center',ha='left' if v>=0 else 'right')
    ax.set_xlim(-26,16);ax.set_xlabel('3-Month TMI Change (index points)');ax.set_title('October 2026 emerging ranking · TMI ≥30',loc='left',fontweight='bold');fig.text(.02,.01,subtitle,fontsize=8);fig.tight_layout(rect=(0,.04,1,1));save(fig,'emerging_ranking')
    write_csv(out/'emerging_ranking.csv',ranking,list(ranking[0]))
    for tech in techs:
        data=[mapping[tech,m] for m in months];dates=[date.fromisoformat(m) for m in months]
        fig,ax=plt.subplots(figsize=(10,4));
        for k,color,style in [('R','#2563aa','-'),('D','#17835b','-'),('M','#c86b16','-'),('TMI','#202b38','--')]:ax.plot(dates,[val(r,k) for r in data],label=k,color=color,ls=style,lw=1.7)
        for m in ['2025-06-01','2025-07-01']:
            d=date.fromisoformat(m);ax.axvspan(d,date(d.year,d.month+1,1),color='#d8dde3',alpha=.5,zorder=-1)
        ax.set_ylim(-3,104);ax.set_ylabel('Normalized score (0–100)');ax.legend(ncol=4,loc='upper left');ax.grid(axis='y',alpha=.2);ax.set_title(f'{tech} · {names[tech]}',loc='left',fontweight='bold')
        fig.text(.02,.01,'Provisional baseline · gray bands indicate incomplete source coverage; gaps are not zeros',fontsize=8);fig.tight_layout(rect=(0,.04,1,1));save(fig,tech+'_timeseries')
    # Global overview retains missing values rather than interpolating them.
    matrix=np.array([[val(mapping[t,m],'TMI') for m in months] for t in techs])
    fig,ax=plt.subplots(figsize=(12,5.8));cmap=plt.get_cmap('YlGnBu').copy();cmap.set_bad('#d6dce1')
    im=ax.imshow(matrix,aspect='auto',vmin=0,vmax=100,cmap=cmap);ax.set_yticks(range(len(techs)),[f'{t} {names[t]}' for t in techs]);ax.set_xticks(range(0,len(months),3),[months[i][:7] for i in range(0,len(months),3)],rotation=35,ha='right');fig.colorbar(im,ax=ax,label='TMI');ax.set_title('Monthly technology momentum · all 11 technologies',loc='left',fontweight='bold');fig.text(.02,.01,subtitle+' · gray = NULL',fontsize=8);fig.tight_layout(rect=(0,.04,1,1));save(fig,'tmi_overview')
    scatter=[]
    fig,ax=plt.subplots(figsize=(8,6));ax.plot([0,100],[0,100],color='#8d97a3',ls='--',lw=1)
    offsets={'SF001':(5,5),'SF002':(-40,-18),'SF003':(4,6),'SF004':(-35,7),'SF013':(5,5),'SF014':(5,-14),'SF015':(5,5),'SF016':(5,5),'SF017':(5,5),'SF018':(5,5),'SF019':(5,-14)}
    zero_labels={'SF001':(48,12),'SF016':(48,5),'SF014':(33,-8),
                 'SF017':(29,5),'SF004':(57,10),'SF003':(67,3),'SF019':(15,4)}
    for r in latest:
        x=(val(r,'R')+val(r,'D'))/2;y=val(r,'M');gap=val(r,'Hype_Gap')
        ax.scatter([x],[y],color='#167963' if gap<=0 else '#b46522',s=60)
        if r['technology_id'] in zero_labels:
            ax.annotate(r['technology_id'],(x,y),xytext=zero_labels[r['technology_id']],textcoords='data',
                        fontsize=9,arrowprops=dict(arrowstyle='-',color='#9aa7b4',lw=.7))
        else:
            ax.annotate(r['technology_id'],(x,y),xytext=offsets.get(r['technology_id'],(5,5)),textcoords='offset points',fontsize=9)
        scatter.append(dict(technology_id=r['technology_id'],canonical_name=r['canonical_name'],technical_activity=x,media_activity=y,Hype_Gap=gap))
    ax.set(xlim=(-4,105),ylim=(-12,105),xlabel='Technical activity = (R + D) / 2',ylabel='Media activity = M');ax.set_title('October 2026 media vs technical activity',loc='left',fontweight='bold');ax.text(4,96,'Above diagonal: positive Hype Gap',fontsize=9);fig.text(.02,.01,'Provisional baseline · relative score balance does not establish hype or undervaluation',fontsize=8);fig.tight_layout(rect=(0,.04,1,1));save(fig,'hype_gap');write_csv(out/'hype_gap.csv',scatter,list(scatter[0]))
    lag=read_csv(c['analytics_run']/'lead_lag_summary.csv');pairs=['research_to_developer','research_to_media','developer_to_media'];lookup={(r['technology_id'],r['pair']):r for r in lag}
    fig,ax=plt.subplots(figsize=(8.8,6.8));mat=np.array([[val(lookup[t,p],'best_correlation') for p in pairs] for t in techs]);cm=plt.get_cmap('RdBu').copy();cm.set_bad('#d6dce1');im=ax.imshow(mat,vmin=-1,vmax=1,cmap=cm,aspect='auto')
    for i,t in enumerate(techs):
      for j,p in enumerate(pairs):
        r=lookup[t,p];text='undefined' if not r['best_lag_months'] else f"{int(r['best_lag_months'])} mo, r={float(r['best_correlation']):.2f}"
        ax.text(j,i,text,ha='center',va='center',fontsize=8,color='white' if abs(mat[i,j])>.6 else '#172b41')
    ax.set_yticks(range(len(techs)),techs);ax.set_xticks(range(3),['Research → Developer','Research → Media','Developer → Media']);fig.colorbar(im,ax=ax,label='Maximum signed Pearson r');ax.set_title('Exploratory lag maxima · 0–12 months, ≥8 pairs',loc='left',fontweight='bold');fig.text(.02,.01,'Provisional baseline · negative maximum = no positive association; undefined = constant/insufficient data',fontsize=8);fig.tight_layout(rect=(0,.04,1,1));save(fig,'lead_lag')
    bench=read_csv(c['benchmark_run']/'summary.csv');storage=read_csv(c['benchmark_run']/'storage.csv');layouts=['csv','parquet','partitioned_parquet'];labels=['CSV','Parquet','Month-partitioned\nParquet'];scales=list(dict.fromkeys(r['scale'] for r in bench))
    fig,axes=plt.subplots(len(scales),2,figsize=(10,6),squeeze=False)
    for i,scale in enumerate(scales):
      for j,query in enumerate(['full_scan','selective_month']):
        data=[next(r for r in bench if (r['scale'],r['layout'],r['query'])==(scale,l,query)) for l in layouts];v=[float(r['median_seconds']) for r in data]
        axes[i,j].bar(labels,v,color=['#b27e44','#397fac','#167963']);axes[i,j].set_title(f'{scale.replace("_"," ")} · {query.replace("_"," ")}');axes[i,j].set_ylabel('Median seconds (3 trials)');axes[i,j].set_ylim(0,max(v)*1.3)
        for k,x in enumerate(v):axes[i,j].text(k,x,f'{x:.3f}',ha='center',va='bottom',fontsize=9)
    fig.suptitle('Spark benchmark · identical projected GH Archive records',fontweight='bold');fig.text(.02,.01,'Local[2], warm process, shuffled trial order · task counters and result checksums in benchmark tables',fontsize=8);fig.tight_layout(rect=(0,.04,1,.95));save(fig,'benchmark_runtime')
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    for i,scale in enumerate(scales):
        data=[next(r for r in storage if r['scale']==scale and r['layout']==l) for l in layouts];v=[int(r['data_bytes'])/1024**2 for r in data];axes[i].bar(labels,v,color=['#b27e44','#397fac','#167963']);axes[i].set_ylabel('Data-file size (MiB)');axes[i].set_title(scale.replace('_',' '))
        for k,x in enumerate(v):axes[i].text(k,x,f'{x:.2f}',ha='center',va='bottom',fontsize=9)
        axes[i].set_ylim(0,max(v)*1.2)
    fig.suptitle('Storage of the same eight-column projection',fontweight='bold');fig.text(.02,.01,'CSV is uncompressed; Parquet uses Snappy · sizes exclude sidecars and Spark event logs',fontsize=8);fig.tight_layout(rect=(0,.04,1,.93));save(fig,'benchmark_storage')
    write_json(out/'manifest.json',dict(step=26,status='generated_pending_visual_inspection',baseline=str(c['analytics_run']),
      input_sha256={str(p):sha256(p) for p in [c['analytics_run']/'technology_scores.csv',c['analytics_run']/'emerging_ranking.csv',c['analytics_run']/'lead_lag_summary.csv',c['benchmark_run']/'summary.csv',c['benchmark_run']/'storage.csv']},
      figures={p.name:sha256(p) for p in sorted(out.glob('*')) if p.suffix in ['.svg','.png']},source_quality_findings_open=True))
    print(out)


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='config/final_outputs.yml');a=p.parse_args();build(a.config)
if __name__=='__main__':main()
