import sys; sys.path.insert(0,'code')
from attrib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=build(df); d80=d[d.year>=1980].reset_index(drop=True); t=d80.year.values
ds=build(df,'ASO','trop20','satl')[lambda x:x.year>=1980].reset_index(drop=True)
fig,ax=plt.subplots(1,2,figsize=(13,4.6),gridspec_kw={'width_ratios':[1.5,1]})
a=ax[0]; a.bar(t,d80.ACE,color='0.8',label='ACE'); a.set_ylabel('ACE (10$^4$ kt$^2$)')
a2=a.twinx(); a2.plot(t,d80.RSST-d80.RSST.mean(),'r-o',ms=3,label='MDR − tropical mean SST')
a2.plot(t,d80.RN34-d80.RN34.mean(),'b-s',ms=3,label='Niño3.4 − tropical mean SST')
for v,c in [(d80.RSST,'r'),(d80.RN34,'b')]:
    p=np.polyfit(t,v-v.mean(),1); a2.plot(t,np.polyval(p,t),c+'--',lw=1)
a2.set_ylabel('ASO SST anomaly (K)'); a2.legend(loc='upper left',fontsize=8); a.set_title('Atlantic ACE and relative SST predictors (ASO, ERSSTv5)')
a=ax[1]; labs=[]; xs=0
for lab,dd in [('MDR−trop. mean',d80),('MDR−S. Atlantic',ds)]:
    c,ob=boot(dd,'ACE','poisson',True,nb=2000)
    bpt,tr,cp,o=attribution(dd,'ACE','poisson',True)
    vals=[cp[0],cp[1],o]; lo=[np.percentile(c[:,0],5),np.percentile(c[:,1],5),np.percentile(ob,5)]; hi=[np.percentile(c[:,0],95),np.percentile(c[:,1],95),np.percentile(ob,95)]
    for i,(v,l,h,col) in enumerate(zip(vals,lo,hi,['r','b','k'])):
        a.bar(xs+i,100*v*10/1,color=col,alpha=.7); a.errorbar(xs+i,100*v*10,yerr=[[100*10*(v-l)],[100*10*(h-v)]],color='k',capsize=3)
    labs+= [(xs+1,lab)]; xs+=4
a.set_xticks([0,1,2,4,5,6]); a.set_xticklabels(['Atl. rel.\nSST','Pacific\n(RN34)','Observed']*2,fontsize=8)
for x,l in labs: a.text(x,-9,l,ha='center',fontsize=9)
a.axhline(0,color='k',lw=.5); a.set_ylabel('Trend in ln(ACE), % per decade'); a.set_title('Attributed vs. observed ACE trend, 1980–2025\n(5–95% block bootstrap)')
a.set_ylim(-12,32)
plt.tight_layout(); plt.savefig('fig_attribution.png',dpi=150)
