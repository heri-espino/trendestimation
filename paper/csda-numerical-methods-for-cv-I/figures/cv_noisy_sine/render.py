"""Fixed noisy-sine illustration; no timing or simulation campaign."""
from pathlib import Path
import json
import hashlib
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
n, d, seed, noise_sd = 64, 3, 32, 0.4
x = np.linspace(0, 2*np.pi, n)
signal = np.sin(x)
y = signal + noise_sd*np.random.default_rng(seed).normal(size=n)
D = np.diff(np.eye(n), n=d, axis=0)
Q = D.T @ D
U, sigma, Vt = np.linalg.svd(D, full_matrices=False)
V = Vt.T
rho = sigma**2
B = V**2
z = Vt @ y

def calc(t):
    w = 1/(1+np.exp(-t)/rho)
    dw = w*(1-w)
    e, a = V@(w*z), B@w
    de, da = V@(dw*z), B@dw
    q = e/a
    return w.mean(), np.sqrt(np.mean(q*q)), 2*np.mean(q*(de-q*da)/a)

def endpoint(v):
    return np.sqrt(np.mean(((V@(v*z))/(B@v))**2))

def direct_deletion(lam):
    residuals = []
    for i in range(n):
        mask = np.ones(n)
        mask[i] = 0.
        fit = np.linalg.solve(np.diag(mask)+lam*Q, mask*y)
        residuals.append(y[i]-fit[i])
    return np.sqrt(np.mean(np.square(residuals)))

def t_for_s(s):
    odds = s/(1-s)
    lo, hi = np.log(odds/rho.max()), np.log(odds/rho.min())
    return brentq(lambda t: calc(t)[0]-s, lo, hi, xtol=1e-13)

ts = np.linspace(-25,35,6001)
grads = np.array([calc(t)[2] for t in ts])
indices = np.flatnonzero(grads[:-1]*grads[1:] < 0)
assert len(indices) == 3, "Expected three sign-changing brackets on declared scan"
roots = []
fits = []
for i in indices:
    t = brentq(lambda t: calc(t)[2], ts[i],ts[i+1],xtol=1e-13)
    s, rmse, grad = calc(t)
    lam = np.exp(t)
    kind = "minimum" if grads[i] < 0 else "maximum"
    direct = direct_deletion(lam)
    # Large penalties amplify roundoff in the independent normal-equation solve.
    np.testing.assert_allclose(rmse,direct,atol=1e-8,rtol=1e-8)
    assert abs(grad) < 1e-10
    w = 1/(1+np.exp(-t)/rho)
    fits.append(y-V@(w*z))
    roots.append(dict(kind=kind,log_lambda=float(t),penalty=float(lam),
                      smoothness=float(s),cv_rmse=float(rmse),
                      direct_deletion_rmse=float(direct),
                      bracket=[float(ts[i]),float(ts[i+1])],
                      bracket_gradient=[float(grads[i]),float(grads[i+1])]))
assert [r["kind"] for r in roots] == ["minimum","maximum","minimum"]
np.testing.assert_allclose([r["smoothness"] for r in roots],
    [.3214462443,.6500915726,.9602277122],atol=1e-8)
np.testing.assert_allclose([r["cv_rmse"] for r in roots],
    [.4537767534,.4781087606,.4240420451],atol=1e-8)
ss = np.unique(np.r_[np.linspace(0,1,1201),[r["smoothness"] for r in roots]])
profile = []
for s in ss:
    if s == 0:
        profile.append((s,0.,endpoint(rho)))
    elif s == 1:
        profile.append((s,np.inf,endpoint(np.ones_like(rho))))
    else:
        t = t_for_s(s)
        profile.append((s,np.exp(t),calc(t)[1]))
profile = np.asarray(profile)
assert roots[2]["cv_rmse"] < min(roots[0]["cv_rmse"], profile[0,2], profile[-1,2])

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,
    "axes.labelsize":8,"xtick.labelsize":7,"ytick.labelsize":7,
    "legend.fontsize":7,"axes.spines.top":False,"axes.spines.right":False,
    "pdf.fonttype":42,"ps.fonttype":42,"figure.facecolor":"white"})
blue, orange, gray, ink = "#0072B2","#D55E00","#A3A9B3","#202B38"
fig, (ax,bx) = plt.subplots(1,2,figsize=(7.15,3.18),layout="constrained")
ax.scatter(x,y,s=12,color=gray,label="Observations",zorder=3)
ax.plot(x,signal,color=ink,ls="--",lw=1.1,label="Generating sine")
ax.plot(x,fits[0],color=orange,lw=1.3,label="First minimum fit")
ax.plot(x,fits[2],color=blue,lw=1.7,label="Second minimum fit")
ax.set(xlabel="$x$",ylabel="Value",title="(a) Data and competing fits")
ax.legend(loc="lower left",frameon=False,ncol=2)
bx.plot(profile[:,0],profile[:,2],color=ink,lw=1.45)
for idx,col,offset in [(0,orange,(0,-23)),(1,gray,(0,10)),(2,blue,(-5,14))]:
    r = roots[idx]
    s,v = r["smoothness"],r["cv_rmse"]
    bx.scatter([s],[v],s=25,color=col,zorder=5,edgecolor="white",linewidth=.5)
    bx.annotate(f"$S={s:.4f}$\n{v:.4f}",(s,v),
        xytext=offset,textcoords="offset points",
        ha="right" if idx==2 else "center",va="center",
        fontsize=7,color=ink)
bx.set(xlabel="Normalized smoothness $S$",ylabel="CV RMSE",
       title="(b) Two distinct local minima",xlim=(-.015,1.015),ylim=(.40,.635))
for a in (ax,bx):
    a.grid(alpha=.16,lw=.5)
for ext in ("pdf","png","svg"):
    fig.savefig(HERE/f"cv_noisy_sine.{ext}",dpi=220)
plt.close(fig)
np.savetxt(HERE/"cv_profile.csv",profile,delimiter=",",
    header="smoothness,lambda,cv_rmse",comments="",fmt="%.17g")
np.savetxt(HERE/"cv_series.csv",np.column_stack([x,signal,y,fits[0],fits[2]]),
    delimiter=",",header="x,signal,y,first_minimum_fit,second_minimum_fit",
    comments="",fmt="%.17g")
files=[HERE/f"cv_noisy_sine.{ext}" for ext in ("pdf","png","svg")]
files += [HERE/"cv_profile.csv",HERE/"cv_series.csv"]
metadata=dict(kind="selected deterministic noisy-sine illustration",
    n=n,d=d,mu=0,seed=seed,noise_sd=noise_sd,
    numpy_version=np.__version__,stationary_points=roots,
    scan=dict(log_lambda_min=-25,log_lambda_max=35,points=6001),
    endpoint_rmse=[float(profile[0,2]),float(profile[-1,2])],
    relative_rmse_reduction=float(1-roots[2]["cv_rmse"]/roots[0]["cv_rmse"]),
    limitation="Sign-changing roots detected on a finite scan; no exact global certificate or prevalence claim.",
    file_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/"cv_noisy_sine.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
print(json.dumps(metadata,indent=2))
