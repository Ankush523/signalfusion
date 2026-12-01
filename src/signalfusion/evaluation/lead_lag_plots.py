"""Diagnostic monthly-score and lag-profile plots; not the final Step 26 figures."""
import argparse
from datetime import date
import math
from pathlib import Path

from signalfusion.io import read_csv


def render(analysis_directory, output_directory):
    import os
    os.environ.setdefault('MPLCONFIGDIR', str(Path('data/cache/matplotlib').resolve()))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    analysis_directory, output_directory = Path(analysis_directory), Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)
    scores = read_csv(analysis_directory/'technology_scores.csv')
    curves = read_csv(analysis_directory/'lead_lag_correlations.csv')
    ids = sorted({r['technology_id'] for r in scores})
    colors = {'R':'#2563aa','D':'#17835b','M':'#c86b16','TMI':'#202b38'}
    def numeric(value):return float(value) if value else math.nan
    rows = math.ceil(len(ids)/2)
    with plt.rc_context({'font.size':9,'axes.spines.top':False,'axes.spines.right':False}):
        fig, axes = plt.subplots(rows,2,figsize=(15,3.0*rows),squeeze=False)
        for ax,tech in zip(axes.flat,ids):
            data = sorted([r for r in scores if r['technology_id']==tech],key=lambda r:r['month'])
            dates = [date.fromisoformat(r['month']) for r in data]
            for c,color in colors.items():
                ax.plot(dates,[numeric(r[c]) for r in data],label=c,color=color,lw=1.7,
                        ls='--' if c=='TMI' else '-')
            for r in data:
                if r['all_sources_complete'].lower()=='false':
                    start=date.fromisoformat(r['month'])
                    stop=date(start.year+(start.month==12),start.month%12+1,1)
                    ax.axvspan(start,stop,color='#d8dde3',alpha=.35,zorder=-1)
            ax.set_title(f"{tech} · {data[0]['canonical_name']}",loc='left',fontsize=10)
            ax.set_ylim(-3,103);ax.set_ylabel('Score');ax.grid(axis='y',alpha=.18)
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        for ax in list(axes.flat)[len(ids):]:ax.set_visible(False)
        handles,labels=axes.flat[0].get_legend_handles_labels()
        fig.legend(handles,labels,loc='upper center',ncol=4,bbox_to_anchor=(.5,.968))
        fig.suptitle('Monthly source scores and TMI · retrospective Nov 2024–Oct 2026',y=.995,fontsize=14)
        fig.text(.5,.975,'Gray bands: incomplete primary source coverage. Unknown scores break lines; zero matches remain zero.',ha='center',fontsize=9)
        fig.tight_layout(rect=(0,.01,1,.95))
        fig.savefig(output_directory/'monthly_scores.png',dpi=160)
        plt.close(fig)
        fig,axes=plt.subplots(rows,2,figsize=(15,3.0*rows),squeeze=False)
        names={r['technology_id']:r['canonical_name'] for r in scores}
        pairs=[('research_to_developer','R → D',colors['D']),('research_to_media','R → M',colors['M']),
               ('developer_to_media','D → M',colors['R'])]
        for ax,tech in zip(axes.flat,ids):
            for pair,label,color in pairs:
                data=sorted([r for r in curves if r['technology_id']==tech and r['pair']==pair],key=lambda r:int(r['lag_months']))
                ax.plot([int(r['lag_months']) for r in data],[numeric(r['correlation']) for r in data],
                        label=label,color=color,marker='o',ms=3,lw=1.5)
            ax.axhline(0,color='#9aa4af',lw=.8);ax.set_ylim(-1.05,1.05);ax.set_xlim(-.2,12.2)
            ax.set_xticks([0,3,6,9,12]);ax.set_xlabel('Following-source lag (months)');ax.set_ylabel('Pearson r')
            ax.set_title(f'{tech} · {names[tech]}',loc='left',fontsize=10);ax.grid(alpha=.16)
        for ax in list(axes.flat)[len(ids):]:ax.set_visible(False)
        handles,labels=axes.flat[0].get_legend_handles_labels()
        fig.legend(handles,labels,loc='upper center',ncol=3,bbox_to_anchor=(.5,.968))
        fig.suptitle('Lead-lag profiles · exploratory correlations of normalized levels',y=.995,fontsize=14)
        fig.text(.5,.975,'At least 8 valid calendar-aligned pairs. Constant series are omitted. Peak selection is not causal evidence.',ha='center',fontsize=9)
        fig.tight_layout(rect=(0,.01,1,.95))
        fig.savefig(output_directory/'lag_profiles.png',dpi=160)
        plt.close(fig)
    return output_directory


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--analysis',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    print(render(args.analysis,args.output))


if __name__=='__main__':main()
