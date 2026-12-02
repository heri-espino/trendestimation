"""Spectral diagnostics for the already published weighted sine illustration."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.linalg import eigh

HERE = Path(__file__).resolve().parent
# Reuse the exact archived weights and grid; no new observations.
source = HERE.parent/"weighted_sine"/"selected_fits.csv"
data = np.loadtxt(source, delimiter=",", skiprows=1)
x, omega = data[:,0], data[:,3]
n, d = len(x), 3
r = n-d
np.testing.assert_allclose(omega, np.where(x<np.pi,1.6,.4))
D = np.diff(np.eye(n),n=d,axis=0)
L = D/np.sqrt(omega)
_, sd, vdt = np.linalg.svd(D,full_matrices=False)
_, sl, vlt = np.linalg.svd(L,full_matrices=False)
Vd, Vl = vdt.T, vlt.T
rho_d, rho_l = sd**2,sl**2
C = Vd.T@(omega[:,None]*Vd)
off = C-np.diag(np.diag(C))
# Generalized eigenspectrum, the two Gram routes, and congruence.
Q = D.T@D
W = np.diag(omega)
rho_gen = eigh(Q,W,eigvals_only=True)[-r:][::-1]
rho_dual = np.linalg.eigvalsh(L@L.T)[::-1]
np.testing.assert_allclose(rho_l,rho_gen,rtol=5e-6,atol=1e-12)
np.testing.assert_allclose(rho_l,rho_dual,rtol=5e-6,atol=1e-12)
tol = 1e-12
assert np.all(rho_l >= rho_d/omega.max()-tol)
assert np.all(rho_l <= rho_d/omega.min()+tol)
X = Vl/np.sqrt(omega)[:,None]
np.testing.assert_allclose(X.T@W@X,np.eye(r),atol=1e-12)
np.testing.assert_allclose(X.T@Q@X,np.diag(rho_l),atol=1e-12)
assert np.linalg.norm(off,"fro") > 0.1
lam = np.geomspace(1e-4,1e9,900)
s = lambda rho: np.mean((lam[:,None]*rho)/(1+lam[:,None]*rho),axis=1)
sd_map, sl_map = s(rho_d),s(rho_l)
idx = np.arange(1,r+1)
fig, (ax,bx,cx) = plt.subplots(1,3,figsize=(7.15,2.75),layout="constrained")
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"pdf.fonttype":42,"ps.fonttype":42})
blue, orange = "#0072B2","#D55E00"
im = ax.imshow(np.abs(off),origin="lower",cmap="Blues",interpolation="nearest",
               extent=(.5,r+.5,.5,r+.5),vmin=0,aspect="equal")
fig.colorbar(im,ax=ax,shrink=.73,pad=.025).ax.tick_params(labelsize=6)
ax.set(xlabel="Mode index",ylabel="Mode index",title="(a) Fidelity coupling")
bx.semilogy(idx,rho_d,color=blue,label=r"$D_3$",lw=1.4)
bx.semilogy(idx,rho_l,color=orange,label=r"$L$",lw=1.4,ls="--")
bx.set(xlabel="Mode index",ylabel="Penalty eigenvalue",title="(b) Positive spectra")
cx.semilogx(lam,sd_map,color=blue,label=r"$W=I$",lw=1.4)
cx.semilogx(lam,sl_map,color=orange,label=r"Nonuniform $W$",lw=1.4,ls="--")
cx.set(xlabel=r"Penalty $\lambda$",ylabel="Normalized smoothness",title="(c) Smoothness maps",ylim=(0,1.02))
for a in (ax,bx,cx):
    a.tick_params(labelsize=7)
    a.xaxis.label.set_size(8); a.yaxis.label.set_size(8); a.title.set_size(8)
for a in (bx,cx):
    a.grid(alpha=.16,lw=.5)
    a.spines[["top","right"]].set_visible(False)
    a.legend(frameon=False,fontsize=7,loc="best")
for ext in ("pdf","png","svg"):
    fig.savefig(HERE/f"spectral_targets.{ext}",dpi=220)
plt.close(fig)
np.savetxt(HERE/"spectra.csv",np.column_stack([idx,rho_d,rho_l,rho_gen,rho_dual]),
    delimiter=",",header="mode,rho_D,rho_L,rho_generalized,rho_dual",comments="")
np.savetxt(HERE/"smoothness_maps.csv",np.column_stack([lam,sd_map,sl_map]),
    delimiter=",",header="lambda,S_unit,S_weighted",comments="")
np.savetxt(HERE/"fidelity_coupling.csv",C,delimiter=",")
meta=dict(n=n,d=d,omega_min=float(omega.min()),omega_max=float(omega.max()),
          coupling_offdiag_fro=float(np.linalg.norm(off,"fro")),
          coupling_relative_fro=float(np.linalg.norm(off,"fro")/np.linalg.norm(C,"fro")),
          kappa_D=float(sd[0]/sd[-1]),kappa_L=float(sl[0]/sl[-1]),
          kappa_gram_L=float((sl[0]/sl[-1])**2),
          note="Deterministic algebraic diagnostics; not a numerical-error or runtime comparison.")
(HERE/"verification.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
print(json.dumps(meta,indent=2))
