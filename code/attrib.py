import numpy as np, pandas as pd
D='/sessions/magical-laughing-fermat/mnt/outputs/data/'
s=pd.read_csv(D+'ersst5_seasonal.csv'); tc=pd.read_csv(D+'atlantic_tc.csv')
df=s.merge(tc,on='year')
def build(df,seas='ASO',trop='trop20',ref='trop'):
    d=pd.DataFrame({'year':df.year})
    base=df[f'{trop}_{seas}'] if ref=='trop' else df[f'satl_{seas}']
    d['RSST']=df[f'mdr_{seas}']-base
    d['RN34']=df[f'n34_{seas}']-df[f'{trop}_{seas}']
    for k in ['ACE','TS','HU','MH']: d[k]=df[k]
    return d
def ols(X,y):
    X1=np.column_stack([np.ones(len(y)),X]); b,*_=np.linalg.lstsq(X1,y,rcond=None); return b
def poisson(X,y,it=50):
    X1=np.column_stack([np.ones(len(y)),X]); b=np.zeros(X1.shape[1]); b[0]=np.log(y.mean())
    for _ in range(it):
        mu=np.exp(X1@b); W=mu; z=X1@b+(y-mu)/mu
        b=np.linalg.solve(X1.T@(W[:,None]*X1),X1.T@(W*z))
    return b
def detr(v,t):
    p=np.polyfit(t,v,1); return v-np.polyval(p,t)
def slope(v,t): return np.polyfit(t,v,1)[0]
def attribution(d,resp,model='poisson',detrend=True):
    t=d.year.values.astype(float); X=d[['RSST','RN34']].values; y=d[resp].values.astype(float)
    if model=='poisson':
        # log-link: sensitivities in dlnY/dx. Detrended version: include time as covariate => partial-out trend
        Xf=np.column_stack([X,t-t.mean()]) if detrend else X
        b=poisson(Xf,y); beta=b[1:3]
        obs=slope(np.log(np.maximum(y,0.5)),t)  # crude; better: poisson trend
        obs=poisson((t-t.mean())[:,None],y)[1]
    else:
        if detrend:
            Xd=np.column_stack([detr(X[:,0],t),detr(X[:,1],t)]); beta=ols(Xd,detr(y,t))[1:]
        else: beta=ols(X,y)[1:]
        obs=slope(y,t)
    tr=np.array([slope(X[:,0],t),slope(X[:,1],t)])
    contrib=beta*tr
    return beta,tr,contrib,obs
def boot(d,resp,model,detrend,nb=2000,L=5,seed=0):
    rng=np.random.default_rng(seed); n=len(d); out=[]
    for _ in range(nb):
        idx=np.concatenate([np.arange(s,s+L) for s in rng.integers(0,n-L+1,int(np.ceil(n/L)))])[:n]
        dd=d.iloc[idx].copy(); dd['year']=d.year.values[np.sort(idx)] if False else d.year.values[idx]
        try: out.append(attribution(dd,resp,model,detrend)[2:])
        except Exception: pass
    c=np.array([o[0] for o in out]); ob=np.array([o[1] for o in out])
    return c,ob
