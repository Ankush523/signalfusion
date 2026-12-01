"""Step 23 diagnostic R/D/M/TMI/Hype Gap panels for configured technologies."""
import argparse
from datetime import date
import math
import os
from pathlib import Path

import yaml

from signalfusion.io import read_csv,write_csv,write_json,sha256


def render(config_path):
    config_path=Path(config_path).resolve();root=config_path.parent.parent
    config=yaml.safe_load(config_path.read_text())
    source=root/config['analytics_run'];out=root/config['output'];out.mkdir(parents=True,exist_ok=True)
    scores=read_csv(source/'technology_scores.csv');ids=config['analytical_technologies']
    if not 3<=len(ids)<=5 or len(ids)!=len(set(ids)):raise ValueError('Choose three to five unique technologies')
    if not set(ids)<={r['technology_id'] for r in scores}:raise ValueError('Unknown analytical technology')
    os.environ.setdefault('MPLCONFIGDIR',str(root/'data/cache/matplotlib'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    colors={'R':'#2563aa','D':'#17835b','M':'#c86b16','TMI':'#202b38'}
    number=lambda value:float(value) if value else math.nan
    fig,axes=plt.subplots(len(ids),2,figsize=(15,3.1*len(ids)),squeeze=False)
    latest=[]
    for i,tech in enumerate(ids):
        rows=sorted([r for r in scores if r['technology_id']==tech],key=lambda r:r['month']);dates=[date.fromisoformat(r['month']) for r in rows]
        for component,color in colors.items():axes[i,0].plot(dates,[number(r[component]) for r in rows],label=component,color=color,lw=1.7,ls='--' if component=='TMI' else '-')
        axes[i,0].set_ylim(-3,103);axes[i,0].set_ylabel('Score')
        axes[i,1].plot(dates,[number(r['Hype_Gap']) for r in rows],color='#8354a4',lw=1.8,label='Hype Gap')
        axes[i,1].axhline(0,color='#687280',lw=.8);axes[i,1].set_ylim(-103,103);axes[i,1].set_ylabel('M − (R+D)/2')
        for ax in axes[i]:
            ax.set_title(tech+' · '+rows[0]['canonical_name'],loc='left',fontsize=10)
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
            ax.grid(axis='y',alpha=.2)
            for r in rows:
                if r['all_sources_complete'].lower()=='false':
                    d=date.fromisoformat(r['month']);end=date(d.year+(d.month==12),d.month%12+1,1)
                    ax.axvspan(d,end,color='#d8dde3',alpha=.35,zorder=-1)
        last=rows[-1];latest.append({k:last[k] for k in ['technology_id','canonical_name','month','R','D','M','TMI','TMI_Change_3M','Hype_Gap']})
    handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',ncol=4,bbox_to_anchor=(.33,.974))
    fig.suptitle(config.get('title','Step 23 analytical validation · frozen v1.4 baseline'),fontsize=14,y=.995)
    fig.text(.5,.977,'Left: component scores and TMI. Right: Hype Gap. Gray bands: incomplete source coverage.',ha='center',fontsize=9)
    fig.tight_layout(rect=(0,0,1,.95));fig.savefig(out/'analytical_validation.png',dpi=160);plt.close(fig)
    write_csv(out/'analytical_latest.csv',latest,list(latest[0]))
    write_json(out/'analytical_evidence.json',{'technology_ids':ids,'scores_sha256':sha256(source/'technology_scores.csv'),
        'plot_sha256':sha256(out/'analytical_validation.png'),'interpretation':config.get('interpretation','Retrospective descriptive diagnostics; source validation findings have not been applied to baseline metrics.')})
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',default='config/validation.yml');a=p.parse_args();print(render(a.config))


if __name__=='__main__':main()
