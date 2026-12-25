"""Render publication-scope figures/tables from frozen records; never runs benchmarks."""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,json,re,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator, NullFormatter, ScalarFormatter
HERE=Path(__file__).resolve().parent;OUT=HERE/"outputs"
OLD=HERE.parent/"experiment005";OLD_OUT=OLD/"outputs"
EXP7=HERE.parent/"experiment007";EXP7_OUT=EXP7/"outputs"
PUBLISH_NS=(64,128,256,512);ALL_NS=(64,128,256,512,1024,2048)
sys.path.insert(0,str(OLD));import run as old
spec=importlib.util.spec_from_file_location("experiment006_run",HERE/"run.py")
exp6=importlib.util.module_from_spec(spec);sys.modules[spec.name]=exp6;spec.loader.exec_module(exp6)
def read(path):
    with path.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(folder,names=None):
    m=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    selected=names if names is not None else tuple(m["hashes"])
    for name in selected:
        h=m["hashes"][name]
        q=folder/name
        if not q.is_file() or digest(q)!=h:raise SystemExit(f"Frozen hash mismatch: {name}")
    return m
def write_csv(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def update(folder,m,extra):
    m["hashes"]={q.name:digest(q) for q in sorted(folder.iterdir()) if q.is_file() and q.name!="manifest.json"}
    m.update(extra);(folder/"manifest.json").write_text(json.dumps(m,indent=2)+"\n",encoding="utf-8")
def render_old():
    rows=read(OLD_OUT/"raw_timings.csv")
    replay40=read(EXP7_OUT/"banded_failures40.csv")
    if len(rows)!=144 or {int(r["n"]) for r in rows}!=set(ALL_NS):raise SystemExit("Experiment005 raw archive mismatch")
    if len(replay40)!=12:raise SystemExit("Experiment007 must contain 12 publication-scope Banded replays")
    rows=[r for r in rows if int(r["n"]) in PUBLISH_NS]
    def vals(n,c,m,k):
        if m=="Banded" and n in (256,512):
            field="elapsed_until_failure_ms" if k=="total_ms" else "first_ms"
            return [float(r[field]) for r in replay40 if int(r["n"])==n and r["criterion"]==c]
        return [float(r[k]) for r in rows if int(r["n"])==n and r["criterion"]==c and r["method"]==m and r["status"]=="ok" and r[k] not in ("",None)]
    old.style()
    fig,axes=plt.subplots(2,2,figsize=(7.15,5.2),layout="constrained")
    for ax,(c,k) in zip(axes.flat,[(c,k) for c in ("cv","gcv") for k in ("first_ms","total_ms")]):
        for m,col in zip(old.METHODS,old.COLORS):
            v=[vals(n,c,m,k) for n in PUBLISH_NS]
            medians=[np.median(z) if len(z)==3 else np.nan for z in v]
            ax.plot(PUBLISH_NS,medians,marker="o",label=m,color=col)
            if m=="Banded" and k=="total_ms":
                for n in (256,512):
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
    old.save(fig,"timing")
    fig,axes=plt.subplots(2,2,figsize=(7.15,4.55),layout="constrained")
    for n,ax in zip(PUBLISH_NS,axes.flat):
        for j,m in enumerate(old.METHODS):
            for k,c in enumerate(("cv","gcv")):
                v=np.asarray(vals(n,c,m,"total_ms"))
                if not len(v):continue
                x=j+(-.18 if k==0 else .18);z=np.log10(v);col=old.COLORS[0 if k==0 else 3]
                if len(v)>1 and np.ptp(z)>1e-12:
                    vio=ax.violinplot(z,positions=[x],widths=.30,showextrema=False)
                    for body in vio["bodies"]:body.set_facecolor(col);body.set_alpha(.25)
                q=np.quantile(v,[.25,.5,.75])
                ax.bxp([dict(q1=np.log10(q[0]),med=np.log10(q[1]),q3=np.log10(q[2]),whislo=z.min(),whishi=z.max(),fliers=[])],positions=[x],widths=.11,showfliers=False,manage_ticks=False)
                ax.scatter(x+np.linspace(-.04,.04,len(z)),z,s=9,color=col)
                if m=="Banded" and n in (256,512):
                    ax.annotate("*",(x,np.log10(np.median(v))),xytext=(4,5),textcoords="offset points",fontsize=9)
        ax.set(title=f"$n={n}$",xticks=range(4),xticklabels=["SVD","Right","Gram","Band"],ylabel="Time (ms, log scale)")
        from matplotlib.ticker import FuncFormatter
        ax.yaxis.set_major_formatter(FuncFormatter(lambda t,_:f"{10**t:.3g}"))
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=old.COLORS[0],label="CV"),Patch(color=old.COLORS[3],label="GCV")],loc="outside upper center",ncol=2,frameon=False)
    old.save(fig,"timing_violin_boxplot")
    m=json.loads((OLD_OUT/"manifest.json").read_text(encoding="utf-8"))
    update(OLD_OUT,m,{"publication_sample_sizes":list(PUBLISH_NS),"publication_excluded_sample_sizes":[1024,2048],
      "publication_note":"Paper figures/tables use n<=512; raw experiment records retain all six sizes.",
      "banded_replay40_timing_sha256":digest(EXP7_OUT/"banded_failures40.csv"),
      "banded_replay40_timing_source":"Experiment007 instrumented replay; partial times to KKT termination."})
def render_kkt(replay40):
    raw=read(OUT/"raw_timings.csv")
    failures1000=[r for r in raw if int(r["n"]) in (256,512) and r["method"]=="Banded" and r["status"]=="failed"]
    replay40=[r for r in replay40 if int(r["n"]) in (256,512)]
    write_csv(OUT/"banded_replay40_publication.csv",replay40)
    def make_table(title,records,grid_label,time_key):
        lines=[r"\begin{table}[htbp]",r"\centering\footnotesize",
          r"\caption{"+title+r"}",r"\begin{tabular}{@{}rrcrrrr@{}}",r"\toprule",
          r"$n$ & Seed & Criterion & Partial ms & Failure index & Completed & KKT backward error\\",r"\midrule"]
        for n in (256,512):
            for seed in (101,102,103):
                for criterion in ("cv","gcv"):
                    row=next(x for x in records if int(x["n"])==n and int(x["seed"])==seed and x["criterion"]==criterion)
                    if row.get("kkt_backward_error","") not in ("",None):
                        error=float(row["kkt_backward_error"])
                    else:
                        match=re.search(r"backward_error=([0-9.eE+-]+)",row["error"])
                        if match is None:raise SystemExit("Missing KKT backward error")
                        error=float(match.group(1))
                    lines.append(" & ".join([str(n),str(seed),criterion.upper(),f"{float(row[time_key]):.2f}",f"{row['failure_index']}/{grid_label}",str(row["completed"]),f"{error:.3e}"])+r"\\")
        lines += [r"\bottomrule",r"\end{tabular}",r"\end{table}"]
        return lines
    lines=[]
    lines += make_table("Experiment005 40-candidate Banded runs: instrumented elapsed time to KKT termination (partial, not a complete-search runtime).",
        replay40,"40","elapsed_until_failure_ms")
    lines += make_table("Experiment006 1000-candidate Banded runs: recorded elapsed time to KKT termination (partial, not a complete-search runtime).",
        failures1000,"1000","elapsed_until_failure_ms")
    (OUT/"kkt_failures.tex").write_bytes(("\n".join(lines)+"\n").encode("utf-8"))
def render_new():
    rows=read(OUT/"raw_timings.csv")
    replay40=read(EXP7_OUT/"banded_failures40.csv")
    if len(rows)!=144 or {int(r["n"]) for r in rows}!=set(ALL_NS):raise SystemExit("Experiment006 raw archive mismatch")
    if len(replay40)!=12:raise SystemExit("Experiment007 replay archive must contain 12 records")
    # CSV fields are strings; convert timed quantities before median aggregation.
    for row in rows:
        for key in ("matrix_ms","gram_ms","decomp_ms","projection_ms","setup_ms","first_ms","scoring_ms","fit_ms","total_ms","elapsed_until_failure_ms","max_score_error","fit_error"):
            if row.get(key,"") not in ("",None):
                row[key]=float(row[key])
    exp6.old.style();exp6.summary(rows,replay40);exp6.figure_tables(replay40);exp6.stage_table(rows);render_kkt(replay40)
    m=json.loads((OUT/"manifest.json").read_text(encoding="utf-8"));pub=[r for r in rows if int(r["n"]) in PUBLISH_NS]
    update(OUT,m,{"publication_sample_sizes":list(PUBLISH_NS),"publication_excluded_sample_sizes":[1024,2048],
      "publication_searches":len(pub),"publication_planned_candidate_evaluations":len(pub)*1000,
      "publication_attempted_candidate_evaluations":sum(int(r["attempted"]) for r in pub),
      "publication_completed_candidate_evaluations":sum(int(r["completed"]) for r in pub),
      "publication_completed_searches":sum(r["total_ms"]!="" for r in pub),
      "publication_valid_searches":sum(r["status"]=="ok" for r in pub),
      "banded_replay40_timing_sha256":digest(EXP7_OUT/"banded_failures40.csv"),
      "publication_note":"All six sizes remain in raw CSV files; paper-facing figures and tables use n<=512. Starred Banded times are partial elapsed times to KKT termination."})
def check():
    m5=verify(OLD_OUT);m6=verify(OUT);m7=verify(EXP7_OUT)
    if len(read(EXP7_OUT/"banded_failures40.csv"))!=12:raise SystemExit("Experiment007 replay record count mismatch")
    if m5.get("banded_replay40_timing_sha256")!=digest(EXP7_OUT/"banded_failures40.csv"):raise SystemExit("Experiment005 replay timing provenance mismatch")
    if m6.get("banded_replay40_timing_sha256")!=digest(EXP7_OUT/"banded_failures40.csv"):raise SystemExit("Experiment006 replay timing provenance mismatch")
    if m5.get("publication_sample_sizes")!=list(PUBLISH_NS) or m6.get("publication_sample_sizes")!=list(PUBLISH_NS):raise SystemExit("Publication scope metadata missing")
    for folder,names in ((OLD_OUT,("benchmark_table.tex","benchmark_findings.tex")),(OUT,("table1000.tex","counts1000.tex","findings1000.tex","stages_cv.tex","stages_gcv.tex","violin_cv.tex","violin_gcv.tex","kkt_failures.tex","banded_replay40_publication.csv"))):
        for name in names:
            if re.search(r"(?m)^(1024|2048)\s*&",(folder/name).read_text(encoding="utf-8")):raise SystemExit(f"Out-of-scope row in {name}")
    if len(read(OLD_OUT/"raw_timings.csv"))!=144 or len(read(OUT/"raw_timings.csv"))!=144:raise SystemExit("Full raw archives were not preserved")
    print("Verified n=64,128,256,512 publication figures/tables; all six-size raw records remain intact.")
def main():
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--write",action="store_true");g.add_argument("--check",action="store_true");a=ap.parse_args()
    if a.write:
        verify(OUT,('raw_timings.csv','candidate_scores.csv','banded_replay40.csv'))
        verify(EXP7_OUT,('banded_failures40.csv',))
        if len(read(OLD_OUT/"raw_timings.csv"))!=144:raise SystemExit("Experiment005 raw archive incomplete")
        render_old();render_new()
    check()
if __name__=="__main__":main()
