"""Run python curve.py /path/to/zips to reproduce the fixed-location diagnostic."""
from verify import *
import matplotlib.pyplot as plt
qgrid=np.arange(170,280.01,.05)
fig,ax=plt.subplots(1,2,figsize=(10,3.65),layout='constrained')
for j,omit in enumerate([False,True]):
    v=a[(a.Year==2019)&(~flag if omit else True)]
    x,y=xy(v)
    w=np.maximum(0,x+y.clip(-100,100))
    u0=np.maximum(0,y-100)
    d=w+u0
    opt=np.quantile(w,899/900,method='inverted_cdf')
    def cost(q):
        return 3*q+300*d.mean()+2700*(u0+np.maximum(0,w-q)).mean()
    print('omit',omit,'optimum',opt,'cost',cost(opt),'counts',[(q,(w>q).sum()) for q in [188.21,191.91,212.41,240.83,245.09,264.90]])
    ax[j].plot(qgrid,[cost(q)-cost(opt) for q in qgrid],color='#19384e',lw=2)
    ax[j].scatter(opt,0,c='k',s=24)
    ax[j].annotate(f'{opt:.2f} MW',(opt,0),xytext=(0,-16),textcoords='offset points',ha='center')
    for label,qs,col in [('Full',[240.8322,245.0891,264.9],'#00796b'),('Screened',[188.2125,191.9126,212.41],'#b65b0b')]:
        for l,q,offset in zip('UCJ',qs,[-9,6,0]):
            ax[j].scatter(q,cost(q)-cost(opt),color=col,zorder=3)
            ax[j].annotate(l,(q,cost(q)-cost(opt)),xytext=(offset,8),textcoords='offset points',color=col,ha='center',weight='bold')
    ax[j].set(title=['All evaluation hours','Screened evaluation hours'][j],xlabel='DK1 capacity (MW)',ylim=(-15,135))
    ax[j].spines[['right','top']].set_visible(False)
    ax[j].grid(alpha=.2)
ax[0].set_ylabel('Cost above minimum (DKK/h)')
fig.savefig('curve.pdf')
