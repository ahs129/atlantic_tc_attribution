import sys; sys.path.insert(0,'/sessions/magical-laughing-fermat/mnt/outputs/code')
from attrib import *
r=pd.read_csv('/sessions/magical-laughing-fermat/mnt/outputs/data/cpc_roni_aso.csv')
d=build(df); d80=d[d.year>=1980].reset_index(drop=True)
print('corr(my RN34, CPC RONI)=%.3f'%np.corrcoef(d80.RN34,r.RONI_ASO)[0,1], ' RONI trend/dec %.3f'%(slope(r.RONI_ASO.values,d80.year.values)*10))
dr=d80.copy(); dr['RN34']=r.RONI_ASO.values
b,tr,c,o=attribution(dr,'ACE','poisson',True); print('with CPC RONI: contrib %', (100*c/o).round(0))
# bootstrap main configs
for lab,dd in [('MDR-trop20',d80),('MDR-SATL',build(df,'ASO','trop20','satl')[lambda x:x.year>=1980].reset_index(drop=True))]:
  for resp in ['ACE','HU','MH','TS']:
    c,ob=boot(dd,resp,'poisson',True,nb=2000)
    f=c/ob[:,None]
    q=lambda a: np.percentile(a,[5,50,95]).round(2)
    print(f'{lab:10s} {resp}: RSST contrib/dec {q(c[:,0]*10)} RN34 {q(c[:,1]*10)} obs {q(ob*10)}  P(RSST>RN34 contrib)={np.mean(c[:,0]>c[:,1]):.2f}  P(RN34 contrib>0)={np.mean(c[:,1]>0):.2f}')
