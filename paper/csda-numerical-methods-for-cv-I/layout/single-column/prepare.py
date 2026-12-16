"""Adapt only the table float wrappers; retain original table entries and figures."""
import argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--source",choices=("experiment027","experiment028"),default="experiment027");a=ap.parse_args()
    out=ROOT/"layout"/"single-column";out.mkdir(parents=True,exist_ok=True)
    for c in ("cv","gcv","sure"):
        src=ROOT/"experiments"/a.source/"presentation"/f"timing_{c}.tex"
        text=src.read_text(encoding="utf-8")
        result=text.replace(r"{table*}",r"{table}").replace(r"\begin{tabular*}{\textwidth}","\\resizebox{\\linewidth}{!}{%\n\\begin{tabular*}{\\textwidth}").replace(r"\end{tabular*}",r"\end{tabular*}}")
        assert result.replace(r"{table}",r"{table*}").replace("\\resizebox{\\linewidth}{!}{%\n","").replace(r"\end{tabular*}}",r"\end{tabular*}")==text
        (out/f"timing_{c}.tex").write_text(result,encoding="utf-8")
if __name__=="__main__":main()
