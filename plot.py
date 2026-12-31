"""Render paired wins, ties and losses without displaying any unqueried site outcomes."""
from pathlib import Path
import csv
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Patch

base=Path(__file__).resolve().parent/'outcomes'
with (base/'paired.csv').open(encoding='utf8')as stream:
    rows={(r['library'],r['price'],r['difference']):r for r in csv.DictReader(stream)}
names=['B','S','J','B_shift','S_shift','J_shift']
labels=['Boundary','Shared model','Both','Boundary · shifted','Shared · shifted','Both · shifted']
colors=('#13786e','#dce4eb','#c25232')
ink='#192e43'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink})
fig,axes=plt.subplots(2,2,figsize=(12,7.9),sharex=True,facecolor='white')
fig.subplots_adjust(left=.177,bottom=.137,top=.764,hspace=.44,right=.97,wspace=.12)
fig.text(.041,.937,'Did buying diffraction lead to a better conductor?',fontweight='bold',fontsize=19)
fig.text(.041,.89,'Best initial reading against composition only   /   20 matched starts per panel   /   30 credits, two reserved',fontsize=11)
fig.legend(handles=[Patch(color=c,label=n)for c,n in zip(colors,('Win','Tie','Loss'))],
           loc='upper left',bbox_to_anchor=(.034,.868),ncol=3,frameon=False)
for i,lib in enumerate(('HTEM6626','HTEM6650')):
    for j,price in enumerate(('bundle','extra')):
        ax=axes[i,j]
        ax.set_title(lib+'   ·   '+('Bundled XRD'if not j else 'Extra charge per scan'),loc='left',
                     fontsize=12,fontweight='bold',color=ink,pad=9)
        for pos,k in enumerate(names):
            line=rows[lib,price,k+'-C']
            left=0
            for idx,key in enumerate(('wins','ties','losses')):
                n=int(line[key])
                if n:
                    ax.barh(pos,n,left=left,color=colors[idx],height=.76)
                    ax.text(left+n/2,pos,str(n),va='center',ha='center',fontweight='bold',
                            color=ink if idx==1 else 'white',fontsize=10)
                left+=n
            assert left==20
        ax.axhline(2.5,c='#6782a1',lw=.7)
        ax.set_ylim(5.6,-.6)
        ax.set_xlim(0,20)
        ax.set_yticks(range(6),labels if not j else ['']*6)
        ax.set_xticks([])
        ax.tick_params(length=0,pad=9,labelcolor=ink)
        for sp in ax.spines.values():
            sp.set_visible(False)
fig.text(.042,.069,'Shifted controls reassign scans within paid blocks. Bundled arms search 28 sites. With a surcharge, XRD arms search 14.',fontsize=10)
fig.text(.042,.038,'Source: HTEM historical measurements. Independent repeat readings unavailable. Starts share the same sites in each library.',fontsize=9,color='#415a70')
fig.savefig(base/'comparison.png',dpi=159)
