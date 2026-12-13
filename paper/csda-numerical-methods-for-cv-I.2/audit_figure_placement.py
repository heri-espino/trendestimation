"""Postprocessing audit: check narrative anchors, caption placement and numerical claims.
No benchmarking. Run after final TeX pass. The aux records physical page numbers."""
from pathlib import Path
import re,json,csv,collections,hashlib
P=Path(__file__).resolve().parent
aux=(P/"main.aux").read_text(encoding="utf-8",errors="replace")
labels={k:int(p) for k,p in re.findall(r"\\newlabel\{([^}]+)\}\{\{[^}]*\}\{(\d+)\}",aux)}
pairs={"pilot-data-noise":"pilot-data","qualification-dashboard":"qualification","objective-topography":"objective",
"pilot-grid-runtime-wireframe-cv":"grid-landscape","time-quality":"time-quality",
"pilot-noise-landscape-cv-log-lambda":"runtime-noise","evaluation-workload":"workload",
"pilot-paired-scatter":"paired","pilot-noise-landscape-cv-ratio":"coordinate-ratio",
"coordinate-equal-time":"equality","crossover-coordinate-cv-S-log-lambda":"coordinate-crossover",
"crossover-optimizer-cv-log-lambda":"optimizer-crossover"}
result=[]
for f,n in pairs.items():
    fp=labels["fig:"+f];np=labels["narr:"+n]
    result.append(dict(figure=f,caption_page=fp,narrative_page=np,page_distance=abs(fp-np)))
    assert abs(fp-np)<=2,(f,fp,np)
assert max(x["caption_page"] for x in result)<=labels["sec:discussion"],"Results figure after discussion start"
src=P/"experiments/experiment011/outputs";m=json.loads((src/"manifest.json").read_text())
raw=(src/"raw.csv").read_bytes();lf=raw.replace(b"\r\n",b"\n")
assert any(hashlib.sha256(z).hexdigest()==m["hashes"]["raw.csv"] for z in (raw,lf,lf.replace(b"\n",b"\r\n")))
with (src/"raw.csv").open(newline="",encoding="utf-8") as f:r=list(csv.DictReader(f))
assert len(r)==7680
assert collections.Counter(x["status"] for x in r)=={"ok":6521,"partial_domain":912,"parity_failed":247}
assert sum(int(x["quality_pass"]) for x in r)==4632
assert {x["backend"] for x in r if x["status"]=="parity_failed"}=={"Gram"}
assert {x["n"] for x in r if x["status"]=="parity_failed"}=={"512"}
assert {x["backend"] for x in r if x["status"]=="partial_domain"}=={"Banded"}
assert {t:sum(x["boundary"]=="1" and x["trend"]==t for x in r) for t in ("linear","beta")}=={"linear":3110,"beta":61}
for o,k in {"Grid-10":384,"Grid-50":547,"Grid-100":776,"Brent-bounded":975,"Brent-root":975,"Newton":975}.items():
    assert sum(int(x["quality_pass"]) for x in r if x["optimizer"]==o)==k
with (P/"experiments/experiment011/crossover_figures/paired_ratios.csv").open(newline="",encoding="utf-8") as f:rr=list(csv.DictReader(f))
for kind,n,neg in [("coordinate",239,0),("backend",362,2),("optimizer",340,71)]:
    g=[x for x in rr if x["kind"]==kind and x["joint_qualified"]=="2"]
    assert len(g)==n and sum(float(x["log2_median"])<0 for x in g)==neg
(P/"figure_placement_audit.json").write_text(json.dumps({"figures":result,"discussion_page":labels["sec:discussion"],"raw_claims_verified":True},indent=2)+"\n",encoding="utf-8")
print("Verified figure proximity and key numerical counts:",result)
