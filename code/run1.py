import sys; sys.path.insert(0,'/sessions/magical-laughing-fermat/mnt/outputs/code')
from attrib import *
d=build(df); d80=d[d.year>=1980].reset_index(drop=True)
t=d80.year.values
print('corr RSST,RN34 raw',np.corrcoef(d80.RSST,d80.RN34)[0,1].round(2),'detr',np.corrcoef(detr(d80.RSST.values,t),detr(d80.RN34.values,t))[0,1].round(2))
print('trends per decade RSST %.3f RN34 %.3f'%(slope(d80.RSST.values,t)*10,slope(d80.RN34.values,t)*10))
for r in ['ACE','TS','HU','MH']:
  for m in ['poisson','ols']:
    for dt in [True,False]:
      if m=='ols' and r!='ACE': continue
      b,tr,c,o=attribution(d80,r,m,dt)
      print(f'{r:3s} {m:7s} detr={dt!s:5s} beta={b.round(3)} contrib/dec={ (c*10).round(3)} sum={(c.sum()*10):.3f} obs/dec={o*10:.3f} frac={ (c/o).round(2)}')
