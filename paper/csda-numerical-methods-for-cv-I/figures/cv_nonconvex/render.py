"""Deterministic CV counterexample, exact Sturm certificate and paper figure.

Run: python figures/cv_nonconvex/render.py
Dependencies: numpy, scipy, matplotlib. No benchmark or simulation.
"""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
Y = np.array([0., -3., 0., 2.])
D = np.diff(np.eye(len(Y)), axis=0)
Q = D.T @ D
U, SIGMA, VT = np.linalg.svd(D, full_matrices=False)
V = VT.T
RHO = SIGMA**2
B = V**2
Z = VT @ Y
# Descending exact integer coefficients of the derivative numerator.
P = [2052, 10314, 17361, 4896, -19657, -27618,
     -16900, -5652, -1074, -114, -6]

def weights(lam):
    if np.isinf(lam):
        return np.ones_like(RHO)
    return lam*RHO/(1+lam*RHO)

def score(lam):
    v = RHO if lam == 0 else weights(lam)
    return np.mean(((V @ (v*Z))/(B @ v))**2)

def gradient(lam):
    w = weights(lam)
    dw = RHO/(1+lam*RHO)**2
    e, a = V @ (w*Z), B @ w
    de, da = V @ (dw*Z), B @ dw
    q = e/a
    return 2*np.mean(q*(de-q*da)/a)

def direct_deletion(lam):
    errors = []
    for i in range(len(Y)):
        mask = np.ones(len(Y))
        mask[i] = 0
        fit = np.linalg.solve(np.diag(mask)+lam*Q, mask*Y)
        errors.append(Y[i]-fit[i])
    return np.mean(np.square(errors))

def rational_residuals(x):
    return [(x*x+9*x+3)/((x+1)*(3*x+1)),
            -(11*x*x+20*x+6)/(3*x*x+6*x+2),
            (x*x+1)/(3*x*x+6*x+2),
            (9*x+2)/(3*x+1)]

def exact_score(x):
    return sum(q*q for q in rational_residuals(x))/4

def exact_s(x):
    return 2*x*(6*x*x+10*x+3)/(3*(2*x+1)*(2*x*x+4*x+1))

def poly_eval(p, x):
    value = F(0)
    for coeff in p:
        value = value*x+coeff
    return value

def trim(p):
    while p and p[0] == 0:
        p.pop(0)
    return p

def remainder(p, q):
    p = p.copy()
    while p and len(p) >= len(q):
        factor = p[0]/q[0]
        for j, coeff in enumerate(q):
            p[j] -= factor*coeff
        trim(p)
    return p

def sign(x):
    return (x > 0) - (x < 0)

def variations(signs):
    nonzero = [x for x in signs if x]
    return sum(a != b for a,b in zip(nonzero, nonzero[1:]))

def sturm_certificate():
    p = list(map(F, P))
    q = [p[i]*(len(p)-1-i) for i in range(len(p)-1)]
    seq = [p, q]
    while len(seq[-1]) > 1:
        rem = [-x for x in remainder(seq[-2],seq[-1])]
        if not rem:
            raise AssertionError("Expected square-free P")
        # Positive rescaling preserves all signs.
        seq.append([x/abs(rem[0]) for x in rem])
    degrees = [len(p)-1 for p in seq]
    zero = [sign(p[-1]) for p in seq]
    inf = [sign(p[0]) for p in seq]
    assert degrees == list(range(10,-1,-1))
    assert zero == [-1,-1,1,1,-1,1,1,1,1,-1,-1]
    assert inf == [1,1,1,1,-1,-1,-1,1,1,-1,-1]
    assert variations(zero)-variations(inf) == 1
    lo, hi = F("1.23420283"), F("1.23420285")
    assert poly_eval(P,lo) < 0 < poly_eval(P,hi)
    # Exact Jensen witness, independent of any sampled curvature.
    x0, x1, x2 = F(1,16), F(1,8), F(1,4)
    s0,s1,s2 = map(exact_s,(x0,x1,x2))
    theta = (s1-s0)/(s2-s0)
    gap = exact_score(x1)-(1-theta)*exact_score(x0)-theta*exact_score(x2)
    assert gap > 0
    return {"degrees":degrees,"signs_at_zero":zero,
            "signs_at_infinity":inf,"variations_at_zero":variations(zero),
            "variations_at_infinity":variations(inf),
            "positive_roots":1,"rational_root_bracket":[str(lo),str(hi)],
            "jensen_penalties":[str(x0),str(x1),str(x2)],
            "jensen_smoothness":[str(s0),str(s1),str(s2)],
            "exact_cv_jensen_gap":str(gap)}

def lambda_for_s(s):
    if s == 0:
        return 0.
    if s == 1:
        return np.inf
    odds = s/(1-s)
    lo, hi = odds/RHO.max(), odds/RHO.min()
    return brentq(lambda x: weights(x).mean()-s,lo,hi,xtol=1e-13)

def render():
    cert = sturm_certificate()
    lam = brentq(gradient,1.,2.,xtol=1e-14)
    poly_root = brentq(lambda x: np.polyval(P,x),1.,2.,xtol=1e-14)
    np.testing.assert_allclose(lam,poly_root,rtol=1e-12)
    w = weights(lam)
    sstar = w.mean()
    rmse = np.sqrt(score(lam))
    trend = Y - V @ (w*Z)
    np.testing.assert_allclose(trend,np.linalg.solve(np.eye(4)+lam*Q,Y),
                               atol=1e-12)
    for x in [0.01, 0.0625, 0.125, 0.25, 1., lam, 2., 100.]:
        np.testing.assert_allclose(score(x),direct_deletion(x),rtol=1e-10)
        np.testing.assert_allclose(score(x),float(exact_score(F(str(x)))),rtol=1e-12)
        analytic = float(poly_eval(P,F(str(x))))/(2*(x+1)**3*(3*x+1)**3*(3*x*x+6*x+2)**3)
        np.testing.assert_allclose(gradient(x),analytic,atol=2e-12,rtol=1e-9)
    np.testing.assert_allclose([score(0),score(np.inf)],[89/16,17/3],atol=1e-12)
    ss = np.linspace(0,1,501)
    lams = np.array([lambda_for_s(s) for s in ss])
    rmses = np.sqrt([score(x) for x in lams])
    assert rmse < rmses[0] and rmse < rmses[-1]
    # Style follows the former two-panel code-and-figure example;
    # add a third magnified panel for the convexity witness.
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":8,
        "axes.labelsize":8,"xtick.labelsize":7,"ytick.labelsize":7,
        "legend.fontsize":7,"axes.spines.top":False,"axes.spines.right":False,
        "pdf.fonttype":42,"ps.fonttype":42,"figure.facecolor":"white"})
    blue, ink, gray, orange = "#0072B2","#202B38","#A3A9B3","#D55E00"
    fig, (top,mid,bottom) = plt.subplots(3,1,figsize=(3.48,6.05),
        gridspec_kw={"height_ratios":[1.0,1.16,1.05]})
    fig.subplots_adjust(left=.19,right=.98,top=.96,bottom=.08,hspace=.62)
    t = np.arange(1,5)
    top.scatter(t,Y,s=20,color=gray,label="Observations",zorder=3)
    top.plot(t,trend,color=blue,marker="o",ms=3,lw=1.6,label="Selected PLS fit")
    top.set(xlabel="Observation index",ylabel="Value",xticks=t,title="(a) Observations and selected fit")
    top.legend(frameon=False,loc="upper left")
    mid.plot(ss,rmses,color=blue,lw=1.6)
    mid.axvline(sstar,color=ink,ls="--",lw=.8)
    mid.scatter([sstar],[rmse],s=22,color=blue,zorder=5)
    mid.annotate(rf"$S^*={sstar:.4f}$"+"\n"+rf"$\lambda^*={lam:.4f}$",
        (sstar,rmse),xytext=(0,19),textcoords="offset points",
        ha="center",fontsize=7,color=ink)
    mid.set(xlim=(0,1),xlabel="Normalized smoothness $S$",ylabel="CV RMSE",
            title="(b) Complete selection profile")
    sa,sb,sc = [float(exact_s(x)) for x in [F(1,16),F(1,8),F(1,4)]]
    zoom_s = np.linspace(sa,sc,160)
    zoom_r = np.sqrt([score(lambda_for_s(s)) for s in zoom_s])
    chord = np.linspace(zoom_r[0],zoom_r[-1],len(zoom_r))
    bottom.plot(zoom_s,zoom_r,color=blue,lw=1.6,label="CV RMSE")
    bottom.plot(zoom_s,chord,color=orange,lw=1.1,ls="--",label="Chord")
    bottom.fill_between(zoom_s,chord,zoom_r,color=orange,alpha=.22)
    rb = np.sqrt(score(lambda_for_s(sb)))
    cb = np.interp(sb,zoom_s,chord)
    assert rb > cb
    bottom.plot([sb,sb],[cb,rb],color=orange,lw=1.2)
    bottom.scatter([sa,sb,sc],[zoom_r[0],rb,zoom_r[-1]],color=blue,s=11,zorder=3)
    bottom.set(xlabel="Normalized smoothness $S$",ylabel="CV RMSE",
               title="(c) Nonconvexity: curve above chord")
    bottom.legend(frameon=False,loc="upper right")
    for ax in (top,mid,bottom):
        ax.grid(alpha=.14,lw=.4)
    for ext in ("pdf","png","svg"):
        fig.savefig(HERE/f"cv_nonconvex.{ext}",dpi=220)
    plt.close(fig)
    np.savetxt(HERE/"cv_profile.csv",np.column_stack([ss,lams,rmses]),
        delimiter=",",header="smoothness,lambda,cv_rmse",comments="",fmt="%.16g")
    np.savetxt(HERE/"cv_series.csv",np.column_stack([t,Y,trend]),
        delimiter=",",header="index,y,selected_fit",comments="",fmt="%.16g")
    files = [HERE/f"cv_nonconvex.{ext}" for ext in ("pdf","png","svg")]
    files += [HERE/"cv_profile.csv",HERE/"cv_series.csv"]
    meta = {"kind":"deterministic algebraic illustration","n":4,"d":1,"mu":0,
            "y":Y.tolist(),"lambda_optimal":lam,"smoothness_optimal":sstar,
            "cv_rmse_optimal":rmse,"cv_mse_optimal":rmse**2,
            "endpoint_cv_mse":[89/16,17/3],
            "curvature_cv_at_s_zero_right":"-5/16",
            "stationary_polynomial_descending":P,
            "sturm":cert,"rmse_chord_gap":float(rb-cb),
            "validation":"SVD vs direct deletion and exact rational expression; analytic derivative vs polynomial",
            "file_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
    (HERE/"cv_nonconvex.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(meta,indent=2))

if __name__ == "__main__":
    render()
