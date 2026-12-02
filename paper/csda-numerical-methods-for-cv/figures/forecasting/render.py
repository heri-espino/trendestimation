"""Fixed rolling-origin illustration; no timing or Monte Carlo benchmark."""
from pathlib import Path
import csv, json
from math import comb
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
N, m, d, period, seed = 288, 96, 3, 48, 32
horizons = np.array([1, 4, 8])
t = np.arange(1, N+1)
signal = np.sin(2*np.pi*t/period)
y = signal + .4*np.random.default_rng(seed).normal(size=N)
val = np.arange(96,185)
test = np.arange(192,281)
assert val[-1]+max(horizons) <= test[0]
D = np.diff(np.eye(m), n=d, axis=0)
_, sigma, Vt = np.linalg.svd(D, full_matrices=False)
V, rho = Vt.T, sigma**2
B = V**2
S = np.linspace(0,1,201)
lam = np.empty(len(S)); lam[0]=0; lam[-1]=np.inf
weights = np.empty((len(S),len(rho)))
weights[0]=0; weights[-1]=1
for i,s in enumerate(S[1:-1],1):
    odds=s/(1-s)
    lam[i]=brentq(lambda x:np.mean(x*rho/(1+x*rho))-s,
                   odds/rho.max(),odds/rho.min(),xtol=1e-13)
    weights[i]=lam[i]*rho/(1+lam[i]*rho)
np.testing.assert_allclose(weights.mean(axis=1),S,atol=1e-10)
A = np.zeros((len(horizons),m))
for j,h in enumerate(horizons):
    for k in range(d):
        for l in range(k+1):
            A[j,-1-l]+=comb(int(h)+k-1,k)*(-1)**l*comb(k,l)
AV = A@V
v = weights.copy(); v[0]=rho
leverage_complement = v@B.T
nu = m-(m-d)*S

def origin(o):
    hist = y[o-m:o]
    z = Vt@hist
    e = (v*z)@V.T
    rss = np.sum((weights*z)**2,axis=1)
    cv = np.mean((e/leverage_complement)**2,axis=1)
    gcv = m*np.sum((v*z)**2,axis=1)/v.sum(axis=1)**2
    aicc = np.full(len(S),np.inf)
    ok=(m-nu>2)&(rss>0)
    aicc[ok]=np.log(rss[ok]/m)+(2*nu[ok]+1)/(m-nu[ok]-2)
    forecast = (A@hist)[None,:]-(weights*z)@AV.T
    np.testing.assert_allclose(forecast,(hist-(weights*z)@V.T)@A.T,atol=1e-10)
    return forecast,np.array([cv.argmin(),gcv.argmin(),aicc.argmin()])

Fval = np.array([origin(o)[0] for o in val])
Yval = y[val[:,None]+horizons-1]
validation = np.sqrt(np.mean((Fval-Yval[:,None,:])**2,axis=0))
chosen = validation.argmin(axis=0)
Ftest, selections = zip(*(origin(o) for o in test))
Ftest, selections = np.array(Ftest),np.array(selections)
Ytest = y[test[:,None]+horizons-1]
Ttest = signal[test[:,None]+horizons-1]
methods = ['Rolling CV','LOOCV','GCV','AICc','Persistence','Seasonal naive','Harmonic OLS']
pred = np.empty((len(test),len(methods),len(horizons)))
pred[:,0,:]=Ftest[:,chosen,np.arange(len(horizons))]
for k in range(3):
    pred[:,k+1,:]=Ftest[np.arange(len(test)),selections[:,k],:]
pred[:,4,:]=y[test-1,None]
pred[:,5,:]=y[test[:,None]+horizons-1-period]
X=np.column_stack([np.ones(N),np.sin(2*np.pi*t/period),np.cos(2*np.pi*t/period)])
for j,o in enumerate(test):
    beta=np.linalg.lstsq(X[o-m:o],y[o-m:o],rcond=None)[0]
    pred[j,6,:]=X[o+horizons-1]@beta
rmse=np.sqrt(np.mean((pred-Ytest[:,None,:])**2,axis=0))
latent=np.sqrt(np.mean((pred-Ttest[:,None,:])**2,axis=0))
np.testing.assert_allclose(S[chosen],[.935,.935,1.],atol=1e-12)
rows=[]
for k,name in enumerate(methods):
    for j,h in enumerate(horizons):
        rows.append(dict(method=name,horizon=int(h),
            test_rmse=float(rmse[k,j]),latent_rmse=float(latent[k,j]),
            smoothness=float(S[chosen[j]]) if k==0 else (float(np.mean(S[selections[:,k-1]])) if 1<=k<=3 else None)))
with (HERE/'results.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
with (HERE/'predictions.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['origin','target','horizon','method','forecast','observation','signal','smoothness'])
    for i,o in enumerate(test):
        for k,name in enumerate(methods):
            for j,h in enumerate(horizons):
                s=S[chosen[j]] if k==0 else (S[selections[i,k-1]] if 1<=k<=3 else '')
                writer.writerow([o,o+h,h,name,pred[i,k,j],Ytest[i,j],Ttest[i,j],s])
np.savetxt(HERE/'validation_profile.csv',np.column_stack([S,lam,validation]),delimiter=',',header='smoothness,lambda,rmse_h1,rmse_h4,rmse_h8',comments='')
np.savetxt(HERE/'series.csv',np.column_stack([t,signal,y]),delimiter=',',header='time,signal,observation',comments='')
lines=[r'\begin{tabular}{@{}lrrr@{}}',r'\toprule',r'Method & $h=1$ & $h=4$ & $h=8$\\',r'\midrule']
for k,name in enumerate(methods): lines.append(name+' & '+' & '.join(f'{v:.4f}' for v in rmse[k])+r'\\')
lines += [r'\bottomrule',r'\end{tabular}']
(HERE/'table.tex').write_text('\n'.join(lines)+'\n')
(HERE/'selected.tex').write_text(' & '.join(f'{S[i]:.3f}' for i in chosen))
meta=dict(N=N,window=m,d=d,mu=0,period=period,seed=seed,noise_sd=.4,horizons=horizons.tolist(),validation_origins=[int(val[0]),int(val[-1])],test_origins=[int(test[0]),int(test[-1])],grid_size=len(S),selected_s=S[chosen].tolist(),selected_lambda=[float(lam[i]) if np.isfinite(lam[i]) else None for i in chosen],results=rows,limitation='One illustrative realization; overlapping errors are dependent. Known period for seasonal baselines. No global or superiority claim.')
(HERE/'verification.json').write_text(json.dumps(meta,indent=2)+'\n')
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
fig,(ax,bx)=plt.subplots(1,2,figsize=(7.15,3.05),layout='constrained')
colors=['#0072B2','#D55E00','#009E73']
for j,h in enumerate(horizons):
    ax.plot(S,validation[:,j],color=colors[j],label=f'h = {h}')
    ax.scatter(S[chosen[j]],validation[chosen[j],j],color=colors[j],s=20,zorder=4)
ax.set(xlabel='Normalized smoothness $s$',ylabel='Validation RMSE',title='(a) Chronological selection',yscale='log')
ax.legend(frameon=False)
j=1; target=test+horizons[j]
bx.scatter(target,Ytest[:,j],s=9,color='#a3a9b3',label='Observations')
bx.plot(target,Ttest[:,j],ls='--',color='#30343b',label='True signal',lw=1.2)
for k,col in [(0,colors[0]),(1,colors[1]),(6,colors[2])]:
    bx.plot(target,pred[:,k,j],color=col,label=methods[k],lw=1.15)
bx.set(xlabel='Target time',ylabel='Value',title='(b) Test forecasts, $h=4$')
bx.legend(frameon=False,fontsize=6.5,ncol=2)
for a in (ax,bx): a.grid(alpha=.15,lw=.5)
for ext in ['pdf','png','svg']: fig.savefig(HERE/f'forecasting.{ext}',dpi=220)
plt.close(fig)
print(json.dumps(meta,indent=2))
