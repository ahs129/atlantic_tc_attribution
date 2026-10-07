import sys; sys.path.insert(0,'/sessions/magical-laughing-fermat/mnt/outputs/code')
from attrib import *
roni=pd.read_csv('/sessions/magical-laughing-fermat/mnt/outputs/data/roni_aso.csv') if False else None
def run(d,label,resp='ACE'):
    t=d.year.values.astype(float)
    b,tr,c,o=attribution(d,resp,'poisson',True)
    # single-predictor (total) effects
    bs=[poisson(np.column_stack([d[k].values,t-t.mean()]),d[resp].values.astype(float))[1] for k in ['RSST','RN34']]
    # mediation: RSST on RN34 (detrended)
    g=ols(detr(d.RN34.values,t)[:,None],detr(d.RSST.values,t))[1]
    ind=g*tr[1]  # RSST trend implied by RN34 trend
    print(f'{label:28s} beta={b.round(2)} trends/dec={(tr*10).round(3)} contrib%obs: RSST {100*c[0]/o:5.0f} RN34 {100*c[1]/o:5.0f} sum {100*c.sum()/o:5.0f} | single-pred beta={np.round(bs,2)} | gamma(RSST|RN34)={g:.2f} -> RSST trend via Pacific {ind*10:.3f}/dec ({100*ind/tr[0]:.0f}% of RSST trend)')
d=build(df)
for y0 in [1970,1975,1980,1985]:
    run(d[d.year>=y0].reset_index(drop=True),f'ASO trop20 {y0}-2025')
run(build(df,'JASO')[lambda x:x.year>=1980].reset_index(drop=True),'JASO trop20 1980')
run(build(df,'ASO','trop30')[lambda x:x.year>=1980].reset_index(drop=True),'ASO trop30 1980')
run(build(df,'ASO','trop20','satl')[lambda x:x.year>=1980].reset_index(drop=True),'ASO MDR-SATL 1980')
for r in ['TS','HU','MH']:
    run(d[d.year>=1980].reset_index(drop=True),f'{r} ASO 1980',r)
