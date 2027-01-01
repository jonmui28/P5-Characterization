"""Registered primary comparisons and search behavior, with no pooling between families."""
from pathlib import Path
import json
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,MaxNLocator

D=Path(__file__).resolve().parent
NAMES=('Boundary\nlinked','Boundary\nreassigned','Interior\nlinked','Interior\nreassigned','No ridge')


def plot():
    locked=[json.loads((D/str(i)/'summary.json').read_bytes())for i in range(1,6)]
    colors=['#13645F','#246297','#B24C1D','#835484','#515F69']
    ink='#122C37'
    with (D/'by-family.csv').open(encoding='utf8')as stream:
        data=list(csv.DictReader(stream))
    if len(data)!=25:
        raise ValueError('Need the full five-round study')
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
        'axes.spines.left':False,'axes.spines.bottom':False,'font.size':10,'text.color':ink,
        'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.titlecolor':ink})
    fig,axes=plt.subplots(1,3,figsize=(14.8,8.8),width_ratios=[1.05,1.05,1.7],sharey=True)
    fig.subplots_adjust(left=.19,right=.956,top=.791,bottom=.159,wspace=.24)
    fig.text(.025,.945,'P5    /    SYNTHETIC MATERIALS SEARCH      +      FIVE ADAPTIVE ROUNDS',color='#26756B',size=10,weight='bold')
    fig.text(.025,.888,'When did a better prediction change the best material found?',size=21,weight='bold')
    fig.text(.025,.846,'Each dot in the last panel compares the gated and composition-only searches on the same libraries at 32 purchases.',size=12)
    labels=[]
    for i,entry in enumerate(locked):
        cfg=entry['selection']
        title='Holdout' if i==4 else 'Round '+str(i+1)
        labels.append(title+'   '+cfg['model']+'   '+str(cfg['warm'])+'   '+format(cfg['margin'],'.0%'))
    for ax in axes:
        ax.set_ylim(4.5,-.5)
        ax.axhspan(3.53,4.52,color='#EEF4F6')
        ax.grid(axis='x',color='#DEEAEB',lw=.83)
        ax.set_axisbelow(True)
        ax.tick_params(length=0,pad=7)
    axes[0].set_yticks(range(5),labels=labels,fontsize=11)
    for ax,title in zip(axes,['Gate opened','Site changed','Difference in best true value']):
        ax.set_title(title,pad=16,loc='left',fontweight='bold',fontsize=12)
    for ax in axes[:2]:
        ax.xaxis.set_major_formatter(PercentFormatter(xmax=1,decimals=0))
    axes[2].axvline(0,color=ink,lw=1.1,zorder=1)
    axes[2].xaxis.set_major_locator(MaxNLocator(nbins=5,symmetric=True))
    for j,(label,color)in enumerate(zip(NAMES,colors)):
        subset=[data[i*5+j]for i in range(5)]
        y=np.arange(5)+(j-2)*.15
        point=np.array([float(s['mean'])for s in subset])
        left=point-[float(s['low'])for s in subset]
        right=[float(s['high'])for s in subset]-point
        for col,field in enumerate(('gate_open','direct_changes')):
            rates=[int(r[field])/(int(r['starts'])*24)for r in subset]
            axes[col].scatter(rates,y,color=color,s=37,zorder=3,edgecolors='white',linewidths=.4)
        axes[2].errorbar(point,y,xerr=np.array([left,right]),fmt='o',capsize=2.5,ms=5.4,
            color=color,ecolor=color,elinewidth=1.5,zorder=3,label=label.replace('\n',', '))
    for ax in axes[:2]:
        _,end=ax.get_xlim()
        ax.set_xlim(-end*.05,end*1.05)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4,min_n_ticks=3))
        ax.set_xlabel('Share of adaptive decisions',labelpad=11)
    axes[2].set_xlabel('Gated minus composition (simulated S/cm)',labelpad=11)
    fig.legend(loc='center',bbox_to_anchor=(.50,.081),frameon=False,ncol=5,fontsize=10)
    fig.text(.025,.022,'Labels show model, warm-up and margin. J adds a phase-boundary bonus to S. Bars show 95% library bootstrap intervals. Positive values favor the gate.',fontsize=10)
    fig.savefig(D/'study.png',dpi=167,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    plot()