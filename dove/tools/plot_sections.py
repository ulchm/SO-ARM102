import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arm_sections import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
P={'stock':(asm('wristholder'),'k',1.4),'roll servo':(asm('wristservo'),'tab:blue',.8),'roll horn':(asm('wristhorn'),'tab:purple',.8),'conn':(asm('wconn'),'tab:cyan',.8),'flex servo':(asm('fservo'),'tab:orange',.8),'flex horn':(asm('fhorn'),'tab:red',.8),'fconn':(asm('fconn'),'gold',.8),'uL':(asm('uarmL'),'tab:green',.7),'uR':(asm('uarmR'),'olive',.7),'cam arm':(armf('arm'),'magenta',1)}
def plot(secs,out,lim):
    f,a=plt.subplots(2,2,figsize=(20,15));
    for (ax,c),q in zip(secs,a.ravel()):
        for n,(T,co,w) in P.items():
            s=segs(T,ax,c)
            if len(s): q.add_collection(LineCollection(s,colors=co,linewidths=w,label=n))
        l=lim[ax];q.set_xlim(l[0]);q.set_ylim(l[1]);q.set_aspect('equal');q.set_title(f'{"xyz"[ax]}={c}');q.grid(alpha=.35);q.xaxis.set_major_locator(plt.MultipleLocator(5));q.yaxis.set_major_locator(plt.MultipleLocator(5));q.tick_params(labelsize=7)
    a[0][0].legend(fontsize=8,loc='lower left');f.tight_layout();f.savefig(out,dpi=75)
S=(sys.argv[1] if len(sys.argv)>1 else '.')+'/'
lim={1:((-72,30),(-38,38)),2:((-72,30),(-22,22)),0:((-22,22),(-32,38))}
plot([(1,0),(1,10.25),(1,-10.25),(1,14)],S+'sy.png',lim)
plot([(2,8.3),(2,0),(2,14),(2,-22)],S+'sz.png',lim)
plot([(0,-57),(0,-59),(0,-22),(0,-62)],S+'sx.png',lim)
