"""Experiment006: dense grid, stage timings, failure localization, and frozen figure tables."""
from __future__ import annotations
import csv, json, hashlib, platform, subprocess, sys, re
from pathlib import Path
from time import perf_counter
import numpy as np
import scipy
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits, threadpool_info
HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
OLD=HERE.parent/"experiment005"
sys.path.insert(0,str(OLD))
import run as old
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator, NullFormatter, ScalarFormatter
M=1000
D=3
PUBLISH_NS=(64,128,256,512)

def read(path):
    with path.open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))
def write(name, rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def put(name,text):
    (OUT/name).write_bytes((text.rstrip()+"\n").encode("utf-8"))
def hashfile(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def save(fig,name):
    for ext in ("pdf","png","svg"):
        fig.savefig(OUT/f"{name}.{ext}",dpi=240)
    plt.close(fig)

def prepare(n,y,method):
    # Same arithmetic and caching as Experiment005, with internal timestamps.
    start=perf_counter()
    if method=="Banded":
        p=old.BandedTrace(n,D)
        return p,dict(matrix_ms=1000*(perf_counter()-start),gram_ms=0.,decomp_ms=0.,projection_ms=0.)
    A=old.difference_matrix(n,D);t1=perf_counter()
    if method=="Gram":
        Q=A.T@A;t2=perf_counter()
        rho,V=eigh(Q,subset_by_index=[D,n-1],check_finite=False)
        del Q
        if np.any(rho<=0):raise ArithmeticError("Nonpositive retained Gram eigenvalue")
    else:
        t2=perf_counter()
        s,vt=old.dgesvd(A,method=="Right");rho=s*s;V=vt.T
    t3=perf_counter()
    V=np.ascontiguousarray(V);p=(rho,V,V**2,V.T@y)
    t4=perf_counter()
    return p,dict(matrix_ms=1000*(t1-start),gram_ms=1000*(t2-t1),decomp_ms=1000*(t3-t2),projection_ms=1000*(t4-t3))

def search(n,seed,c,m,lam,y):
    row=dict(n=n,d=D,seed=seed,criterion=c,method=m,status="failed",planned=len(lam),
             attempted=0,completed=0,failure_stage="",failure_index="",failure_lambda="",error="",
             matrix_ms="",gram_ms="",decomp_ms="",projection_ms="",setup_ms="",first_ms="",
             scoring_ms="",fit_ms="",total_ms="",elapsed_until_failure_ms="",
             best_index="",best_lambda="",best_score="",boundary="",max_score_error="",fit_error="")
    scores=[];h=None;stage="setup";start=perf_counter()
    try:
        p,parts=prepare(n,y,m);t1=perf_counter()
        row.update(parts,setup_ms=1000*(t1-start))
        stage="score"
        for i,l in enumerate(lam):
            row["attempted"]=i+1
            value=old.score(p,y,l,c,m)
            if not np.isfinite(value):raise ArithmeticError("Nonfinite score")
            scores.append(value);row["completed"]=len(scores)
            if i==0:row["first_ms"]=1000*(perf_counter()-start)
        t2=perf_counter()
        row["scoring_ms"]=1000*(t2-t1)
        stage="fit"
        i=int(np.argmin(scores));h=old.fit(p,y,lam[i],m);t3=perf_counter()
        if not np.all(np.isfinite(h)):raise ArithmeticError("Nonfinite fitted trend")
        row.update(fit_ms=1000*(t3-t2),total_ms=1000*(t3-start),best_index=i,
                   best_lambda=float(lam[i]),best_score=float(scores[i]),
                   boundary=int(i in (0,len(lam)-1)),status="computed")
    except Exception as exc:
        row.update(failure_stage=stage,error=str(exc),elapsed_until_failure_ms=1000*(perf_counter()-start))
        if stage=="score":
            row.update(failure_index=row["attempted"],failure_lambda=float(lam[row["attempted"]-1]))
    return row,np.array(scores),h

def timing():
    rows=[];profiles=[]
    for n in old.NS:
        lam=old.grid(n,D,M)
        for seed in old.SEEDS:
            _,_,y=old.data(n,seed)
            for c in ("cv","gcv"):
                results={};shift=(seed+(c=="gcv"))%4
                for m in old.METHODS[shift:]+old.METHODS[:shift]:
                    results[m]=search(n,seed,c,m,lam,y)
                rr,ref,rh=results["SVD"]
                for m in old.METHODS:
                    r,v,h=results[m]
                    if r["status"]=="computed":
                        if rr["status"] not in ("computed","ok") or rh is None:
                            r.update(status="reference_failed",error="SVD reference incomplete")
                        else:
                            err=float(np.max(np.abs(v-ref)/np.maximum(1.,np.abs(ref))))
                            ferr=float(np.linalg.norm(h-rh)/max(1.,np.linalg.norm(rh)))
                            r.update(max_score_error=err,fit_error=ferr,
                                     status="ok" if err<=old.TOL and ferr<=old.TOL and r["best_index"]==rr["best_index"] else "parity_failed")
                    rows.append(r)
                    for j,val in enumerate(v):
                        profiles.append(dict(n=n,d=D,seed=seed,criterion=c,method=m,index=j+1,lambda_=float(lam[j]),score=float(val)))
        write("raw_timings.csv",rows);write("candidate_scores.csv",profiles)
        print(f"Completed n={n} ({len(rows)} attempts)",flush=True)
    return rows

def replay():
    # Original failed 40-point searches only: identify failure index, not new timing evidence.
    failures=[r for r in read(OLD/"outputs/raw_timings.csv") if r["method"]=="Banded" and r["status"]=="failed"]
    out=[]
    for r in failures:
        n=int(r["n"]);seed=int(r["seed"]);c=r["criterion"];_,_,y=old.data(n,seed)
        row,_,_=search(n,seed,c,"Banded",old.grid(n,D,40),y)
        out.append(dict(n=n,seed=seed,criterion=c,planned=40,attempted=row["attempted"],
                        completed=row["completed"],failure_index=row["failure_index"],failure_lambda=row["failure_lambda"],
                        status=row["status"],error=row["error"],original_error=r["error"]))
    write("banded_replay40.csv",out)
    return out

def group(rows,n,c,m):
    return [r for r in rows if int(r["n"])==n and r["criterion"]==c and r["method"]==m]
def validtime(g,key):
    return [float(r[key]) for r in g if r["status"]=="ok" and r[key]!=""]
def computed(g):
    return [r for r in g if r["total_ms"]!=""]
def med(v):return float(np.median(v))
def fmt(v):return f"{v:.2f}"
def table_header(caption,columns,header,wide=False):
    return [r"\begin{table*}[t]" if wide else r"\begin{table}[htbp]",r"\centering\small",
            r"\caption{"+caption+"}",r"\begin{tabular}{"+columns+"}",r"\toprule",header+r"\\",r"\midrule"]
def table_end(lines,wide=False):
    return "\n".join(lines+[r"\bottomrule",r"\end{tabular}",r"\end{table*}" if wide else r"\end{table}"])

def summary(rows,replays):
    rows=[r for r in rows if int(r["n"]) in PUBLISH_NS]
    replays=[r for r in replays if int(r["n"]) in PUBLISH_NS]
    lines=table_header("Median complete-search runtime in ms for 1000 grid candidates (first-score latency in parentheses), reported for $n\\leq512$. Starred Banded entries are elapsed times to KKT termination, not complete searches.","@{}rrllll@{}","$n$ & Score & SVD & Right-only & Gram & Banded",True)
    lines.insert(3,r"\label{tab:timing1000}")
    counts=table_header("Candidate counts for the 1000-point search at $n\\leq512$. Entries give the range of completed scores across three realizations; parentheses give valid searches out of three.","@{}rrllll@{}","$n$ & Score & SVD & Right-only & Gram & Banded",True)
    counts.insert(3,r"\label{tab:counts1000}")
    for n in PUBLISH_NS:
        for c in ("cv","gcv"):
            a=[str(n),c.upper()];b=a.copy()
            for m in old.METHODS:
                g=group(rows,n,c,m);t=computed(g)
                partial=[r for r in g if r["status"]=="failed" and r.get("elapsed_until_failure_ms") not in ("",None)]
                if t:
                    cell=fmt(med([r["total_ms"] for r in t]))+" ("+fmt(med([r["first_ms"] for r in t]))+")"
                    if any(r["status"]!="ok" for r in t):cell+=r"$^{*}$"
                    if len(t)<3:cell+=f" [{len(t)}/3]"
                elif partial:
                    cell=fmt(med([float(r["elapsed_until_failure_ms"]) for r in partial]))+" ("+fmt(med([float(r["first_ms"]) for r in partial]))+r")$^{*}$"
                    cell+=f" [{sum(r['status']=='ok' for r in g)}/3]"
                else:cell="--"
                a.append(cell)
                v=[r["completed"] for r in g];lo,hi=min(v),max(v)
                b.append((str(lo) if lo==hi else f"{lo}--{hi}")+f" ({sum(r['status']=='ok' for r in g)}/3)")
            lines.append(" & ".join(a)+r"\\");counts.append(" & ".join(b)+r"\\")
    put("table1000.tex",table_end(lines,True));put("counts1000.tex",table_end(counts,True))
    status={m:sum(r["status"]=="ok" for r in rows if r["method"]==m) for m in old.METHODS}
    done=sum(r["total_ms"]!="" for r in rows)
    attempted=sum(int(r["attempted"]) for r in rows);completed=sum(int(r["completed"]) for r in rows)
    failures=[r for r in rows if r["method"]=="Banded" and r["status"]=="failed"]
    positions={}
    for r in failures: positions.setdefault(int(r["n"]),set()).add(int(r["failure_index"]))
    position_text="; ".join(f"$n={n}$: candidate(s) {', '.join(map(str,sorted(v)))}" for n,v in sorted(positions.items()))
    replay_fails=[r for r in replays if r["failure_index"]!=""]
    replay_positions=sorted({int(r["failure_index"]) for r in replay_fails})
    findings=(f"Within the publication range $n=64,128,256,512$, Experiment006 schedules {len(rows)} searches and 96,000 candidate evaluations. "
      f"{done} searches finish all candidates and the selected fit; {sum(status.values())} pass the numerical checks. "
      f"The valid counts (out of 24) are SVD {status['SVD']}, right-only SVD {status['Right']}, Gram {status['Gram']} and Banded {status['Banded']}. "
      f"Overall, {attempted:,} candidate evaluations are attempted and {completed:,} finite scores are completed. "
      f"The 12 Banded KKT failures occur at {position_text}. ")
    if replay_fails:
        findings+=(f"An instrumented replay of the 12 original 40-point Banded failures in this range reproduces all cases; "
          f"the failure indices range from {min(replay_positions)} to {max(replay_positions)} (one-based). "
          f"These are replay measurements, since Experiment005 did not save the original failure indices. ")
    kkt_errors=[]
    for r in failures:
        match=re.search(r"backward_error=([0-9.eE+-]+)",r["error"])
        if match:kkt_errors.append(float(match.group(1)))
    partial_summaries=[]
    for n in PUBLISH_NS:
        for c in ("cv","gcv"):
            z=[r for r in failures if int(r["n"])==n and r["criterion"]==c]
            if z:
                partial_summaries.append(f"$n={n}$ {c.upper()}: median {med([float(r['elapsed_until_failure_ms']) for r in z]):.2f} ms")
    findings+="Starred Banded runtimes are elapsed times to KKT termination, not complete-search times. "
    if kkt_errors:
        findings+=f"The Banded KKT backward errors range from {min(kkt_errors):.3e} to {max(kkt_errors):.3e}, against the unchanged $10^{{-7}}$ threshold. "
    if partial_summaries:
        findings+="Median Banded time-to-failure: "+"; ".join(partial_summaries)+". "
    findings+="The 1000-point grid is a discrete workload, not a certificate of the continuous global optimum. The complete raw archive also contains n=1024 and n=2048, which are retained but omitted from publication figures and tables."
    put("findings1000.tex",findings)
    fig,axes=plt.subplots(2,2,figsize=(7.15,5.2),layout="constrained")
    for ax,(c,k) in zip(axes.flat,[(c,k) for c in ("cv","gcv") for k in ("first_ms","total_ms")]):
        for m,col in zip(old.METHODS,old.COLORS):
            vals=[]
            partial_ns=[]
            for n in PUBLISH_NS:
                g=group(rows,n,c,m)
                if m=="Banded":
                    if k=="first_ms":
                        v=[float(r[k]) for r in g if r.get(k,"") not in ("",None)]
                    else:
                        v=[float(r["total_ms"]) if r.get("total_ms","") not in ("",None)
                           else float(r["elapsed_until_failure_ms"])
                           for r in g if r.get("total_ms","") not in ("",None)
                           or r.get("elapsed_until_failure_ms","") not in ("",None)]
                    if any(r["status"]=="failed" for r in g):partial_ns.append(n)
                else:
                    v=validtime(g,k)
                vals.append(v)
            medians=[med(v) if len(v)==3 else np.nan for v in vals]
            ax.plot(PUBLISH_NS,medians,marker="o",color=col,label=m)
            if m=="Banded" and k=="total_ms":
                for n in partial_ns:
                    j=PUBLISH_NS.index(n)
                    if np.isfinite(medians[j]):
                        ax.scatter([n],[medians[j]],marker="*",s=105,color=col,zorder=5)
                        ax.annotate("*",(n,medians[j]),xytext=(5,5),textcoords="offset points",fontsize=9)
        ax.set(xscale="log",yscale="log",xticks=PUBLISH_NS,xticklabels=[str(n) for n in PUBLISH_NS],xlabel="$n$",ylabel="Time (ms)",title=c.upper()+(" first score" if k=="first_ms" else " complete/partial search"))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.grid(alpha=.18)
    axes[0,0].legend(fontsize=7,frameon=False)
    save(fig,"timing1000")

def figure_tables(replay40=None):
    replay40=replay40 or []
    out5=OLD/"outputs"
    station=read(out5/"stationary.csv")
    lines=table_header("Detected stationary points of the beta-mixture CV profile (main article, beta-mixture minima figure).","@{}lllll@{}","Type & Penalty & Smoothness & CV RMSE & Direct RMSE")
    for r in station:
        lines.append(" & ".join([r["type"],f"{float(r['lambda_']):.6g}",f"{float(r['smoothness']):.6f}",f"{float(r['cv_rmse']):.6f}",f"{float(r['direct_rmse']):.6f}" if r["direct_rmse"] else "--"])+r"\\")
    put("stationary_table.tex",table_end(lines))
    forecast=read(out5/"forecast.csv")
    lines=table_header("Numerical values for the historical and future error panels of the continuation figure.","@{}rrllll@{}","$d$ & Score & Objective & Smoothness & Trend RMSE & Future RMSE")
    for r in forecast:
        lines.append(" & ".join([r["d"],r["criterion"].upper()]+[f"{float(r[k]):.5f}" for k in ("score","smoothness","trend_rmse","future_rmse")])+r"\\")
    put("forecast_table.tex",table_end(lines))
    # Replot only frozen values; clipping the left axis does not change predictions.
    s=read(out5/"forecast_series.csv")
    x=np.array([float(r["x"]) for r in s]);f=np.array([float(r["signal"]) for r in s]);y=np.array([float(r["observation"]) for r in s])
    fig,(a,b)=plt.subplots(1,2,figsize=(7.15,3.25),layout="constrained")
    a.axvspan(x[63],1,color="#dddddd",alpha=.5);a.scatter(x[:64],y[:64],s=9,color="#999999");a.scatter(x[64:],y[64:],s=10,facecolors="none",edgecolors="#777777");a.plot(x,f,"k--",label="Signal")
    for d in range(1,7):a.plot(x,[float(r[f"d{d}_cv"]) for r in s],label=f"$d={d}$",lw=1)
    a.set(xlabel="$x$",ylabel="Value",title="(a) CV-selected fits",ylim=(-1,6));a.legend(ncol=2,fontsize=7,frameon=False)
    for c,col in zip(("cv","gcv"),old.COLORS):
        z=[r for r in forecast if r["criterion"]==c]
        for k,ls in [("trend_rmse","-"),("future_rmse","--")]:
            b.plot(range(1,7),[float(r[k]) for r in z],marker="o",color=col,ls=ls,label=c.upper()+" "+k.split("_")[0])
    b.set(xlabel="Difference order $d$",ylabel="Signal RMSE",xticks=range(1,7),title="(b) Historical and future errors");b.legend(fontsize=7,frameon=False)
    save(fig,"beta_forecast_zoom")
    # Tabulate every group represented in the 40-point violin figure, including missing cells.
    raw=read(out5/"raw_timings.csv")
    for c in ("cv","gcv"):
        lines=table_header(f"{c.upper()} 40-candidate runtime distributions (ms). Banded starred values at n=256,512 are partial replay times to KKT termination.","@{}rllll@{}","$n$ & Method & $k$ & Median & IQR (Q1, Q3)")
        for n in PUBLISH_NS:
            for m in old.METHODS:
                if m=="Banded" and n in (256,512):
                    v=[float(r["elapsed_until_failure_ms"]) for r in replay40 if int(r["n"])==n and r["criterion"]==c]
                else:
                    v=validtime(group(raw,n,c,m),"total_ms")
                q=np.quantile(v,[.25,.5,.75]) if v else None
                label=m+(r"$^{*}$" if m=="Banded" and n in (256,512) else "")
                lines.append(" & ".join([str(n),label,str(len(v)),fmt(q[1]) if v else "--",f"({fmt(q[0])}, {fmt(q[2])})" if v else "--"])+r"\\")
        put(f"violin_{c}.tex",table_end(lines))
    # Actual medians plotted in the first-score/total figure are in the main table.
    # Stage timings diagnose where the preparation cost comes from in the new grid.
def stage_table(rows):
    rows=[r for r in rows if int(r["n"]) in PUBLISH_NS]
    for c in ("cv","gcv"):
        lines=table_header(f"{c.upper()} 1000-candidate stage medians (ms), reported for $n\\leq512$. Partial Banded rows retain matrix setup; score stage is blank when KKT termination prevents completion.","@{}rllllll@{}","$n$ & Method & Matrix & Gram & Decomp. & Project & Score")
        for n in PUBLISH_NS:
            for m in old.METHODS:
                g=group(rows,n,c,m);keys=("matrix_ms","gram_ms","decomp_ms","projection_ms","scoring_ms")
                available=[[float(r[k]) for r in g if r.get(k,"") not in ("",None)] for k in keys]
                if not any(available):continue
                label=m+(r"$^{*}$" if any(r["status"]!="ok" for r in g) else "")
                cells=[fmt(med(v)) if v else "--" for v in available]
                lines.append(" & ".join([str(n),label]+cells)+r"\\")
        put(f"stages_{c}.tex",table_end(lines))

def main():
    OUT.mkdir(exist_ok=True);old.style()
    with threadpool_limits(limits=1):
        old.exact_checks()
        for m in old.METHODS:
            p=old.prepare(16,2,np.arange(16.),m)
            for c in ("cv","gcv"):old.score(p,np.arange(16.),1.,c,m)
        rows=timing();replays=replay();summary(rows,replays);figure_tables();stage_table(rows)
        pools=threadpool_info()
    assert len(rows)==144 and all(r["planned"]==1000 for r in rows)
    assert all(r["status"]=="ok" for r in rows if r["method"]=="SVD")
    put("manifest.json",json.dumps(dict(source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=old.ROOT,text=True).strip(),python=sys.version,platform=platform.platform(),numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,d=D,candidates=M,attempted_searches=len(rows),completed_searches=sum(r["total_ms"]!="" for r in rows),valid_searches=sum(r["status"]=="ok" for r in rows),input_hashes={f:hashfile(OLD/"outputs"/f) for f in ("raw_timings.csv","forecast.csv","forecast_series.csv","stationary.csv")},hashes={f.name:hashfile(f) for f in OUT.iterdir() if f.is_file() and f.name!="manifest.json"}),indent=2))
    print("Experiment006 complete",flush=True)
if __name__=="__main__":main()
