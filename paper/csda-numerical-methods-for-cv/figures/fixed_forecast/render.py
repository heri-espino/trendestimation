"""One fixed historical CV selection, followed by an eight-step continuation."""
from pathlib import Path
from math import comb
import json
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
n,d,period,seed,horizon=288,3,48,32,8
mu=0.
t=np.arange(1,n+1)
signal=np.sin(2*np.pi*t/period)
y=signal+.4*np.random.default_rng(seed).normal(size=n)
D=np.diff(np.eye(n),n=d,axis=0)
_,sigma,Vt=np.linalg.svd(D,full_matrices=False)
V=Vt.T; rho=sigma**2; z=Vt@y; B=V**2
S=np.linspace(0,1,201)
lam=np.r_[0.,np.zeros(len(S)-2),np.inf]
w=np.empty((len(S),len(rho))); w[0]=0; w[-1]=1
for i,s in enumerate(S[1:-1],1):
    odds=s/(1-s)
    lam[i]=brentq(lambda x:np.mean(x*rho/(1+x*rho))-s,
                  odds/rho.max(),odds/rho.min(),xtol=1e-13)
    w[i]=lam[i]*rho/(1+lam[i]*rho)
np.testing.assert_allclose(w.mean(axis=1),S,atol=1e-10)
v=w.copy(); v[0]=rho
cv=np.sqrt(np.mean(((v*z)@V.T/(v@B.T))**2,axis=1))
i=int(cv.argmin()); s_star=float(S[i]); penalty=float(lam[i]); tau=y-V@(w[i]*z)
# The continuation uses only the last d fitted points. No future data or refit.
h=np.arange(1,horizon+1)
a=np.array([sum(comb(int(j)+k-1,k)*np.diff(tau,n=k)[-1]
                for k in range(d))+mu*comb(int(j)+d-1,d) for j in h])
# Independent check via the extended difference penalty.
full=np.r_[tau,a]; Dt=np.diff(np.eye(n+horizon),n=d,axis=0)
np.testing.assert_allclose((Dt@full)[-horizon:],mu,atol=1e-11)
assert 0<penalty<np.inf
Wext=np.diag(np.r_[np.ones(n),np.zeros(horizon)])
sol=np.linalg.solve(Wext+penalty*Dt.T@Dt,np.r_[y,np.zeros(horizon)])
np.testing.assert_allclose(sol,full,rtol=1e-6,atol=1e-6)
np.savetxt(HERE/'historical_fit.csv',np.column_stack([t,y,signal,tau]),delimiter=',',header='time,observation,signal,trend',comments='')
np.savetxt(HERE/'forecast.csv',np.column_stack([n+h,a]),delimiter=',',header='time,forecast',comments='')
np.savetxt(HERE/'cv_profile.csv',np.column_stack([S,lam,cv]),delimiter=',',header='smoothness,lambda,cv_rmse',comments='')
meta=dict(n=n,d=d,mu=mu,period=period,seed=seed,noise_sd=.4,weight_matrix='identity',grid_size=len(S),selection='historical LOOCV RMSE, minimum on declared grid',selected_s=s_star,selected_lambda=penalty,cv_rmse=float(cv[i]),forecast_horizon=horizon,forecast=a.tolist(),max_extended_solve_difference=float(np.max(np.abs(sol-full))),no_future_observations=True)
(HERE/'verification.json').write_text(json.dumps(meta,indent=2)+'\n')
(HERE/'selected.tex').write_text(r'\newcommand{\forecastS}{'+f'{s_star:.3f}'+r'}'+'\n'+r'\newcommand{\forecastLambda}{'+f'{penalty:.2f}'+r'}'+'\n'+r'\newcommand{\forecastCV}{'+f'{cv[i]:.4f}'+r'}'+'\n')
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42,'font.family':'DejaVu Sans'})
fig,(ax,bx)=plt.subplots(1,2,figsize=(7.15,3.0),layout='constrained',gridspec_kw={'width_ratios':[1.5,1]})
blue='#0072B2'; orange='#D55E00'; gray='#a3a9b3'
for panel,start in [(ax,1),(bx,241)]:
    ix=t>=start
    panel.axvspan(n,n+horizon+.5,color=orange,alpha=.07)
    panel.scatter(t[ix],y[ix],s=8,color=gray,alpha=.75,label='Observed data')
    panel.plot(t[ix],signal[ix],color='#333333',ls=':',lw=1.05,label='Historical signal')
    panel.plot(t[ix],tau[ix],color=blue,lw=1.7,label='PLS trend')
    panel.plot(np.r_[n,n+h],np.r_[tau[-1],a],color=orange,lw=1.7,ls='--',label='Forecast continuation')
    panel.axvline(n,color='#64748b',lw=.9,ls=':')
    panel.set(xlim=(start,n+horizon+1),xlabel='Time',ylabel='Value')
    panel.grid(alpha=.15,lw=.5)
ax.set_title('(a) Six observed cycles and forecast')
bx.set_title('(b) Final cycle and continuation')
ax.legend(loc='lower left',ncol=2,frameon=False,fontsize=6.5)
bx.annotate('Forecast origin',xy=(n,tau[-1]),xytext=(-6,22),textcoords='offset points',ha='right',fontsize=7,arrowprops=dict(arrowstyle='-',color='#64748b',lw=.7))
fig.suptitle(f'Historical CV selection: $s={s_star:.3f}$, $\\lambda={penalty:.2f}$',fontsize=9)
for ext in ('pdf','png','svg'): fig.savefig(HERE/f'fixed_forecast.{ext}',dpi=220)
plt.close(fig)
print(json.dumps(meta,indent=2))
