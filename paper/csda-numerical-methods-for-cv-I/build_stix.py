"""Build both Part I PDFs with STIX figures in a fresh, isolated directory."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
ILLUSTRATIONS = Path("experiments/experiment031/outputs")
TIMINGS = Path("experiments/experiment033/outputs")


def stage(dest):
    # Copy inputs only. No old PDF, aux, bbl or log can satisfy this build.
    dest.mkdir(parents=True, exist_ok=False)
    for pattern in ("main.tex", "supplement.tex", "*.cls", "*.sty", "*.bib",
                    "*.bst", "sections/*.tex", "thumbnails/*.jpeg",
                    str(TIMINGS / "timing_*.tex")):
        for src in ROOT.glob(pattern):
            target = dest / src.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
    (dest / ILLUSTRATIONS).mkdir(parents=True)


def render(dest, source):
    from experiments.experiment033 import render as dashboards

    index = dashboards.verify(source)
    dashboards.OUT = dest / TIMINGS
    dashboards.render(index, log_only=True)
    plots = dashboards.prev
    plots.OUT = dest / ILLUSTRATIONS
    beta = source / "results/published/cv_nonconvexity/beta_illustration.pdf"
    if hashlib.sha256(beta.read_bytes()).hexdigest() != "72a5510bb9abfbb7e05c36b3c80ab98f7fd0d3f8bee3b37eb98b1cef2f13b999":
        raise ValueError("Unexpected observed-reference Figure 1")
    shutil.copyfile(beta, plots.OUT / beta.name)
    plots.forecast_figure()
    print(f"Validated {len(index)} timing cells and archived illustration inputs.")


def verify_figures(dest):
    paths = [dest / ILLUSTRATIONS / name for name in ("beta_illustration.pdf", "linear_forecast.pdf")]
    paths += [dest / TIMINGS / f"{metric}_log_d{order}.pdf"
              for order in (1, 2, 3) for metric in ("first_score", "total_elapsed")]
    for path in paths:
        pdf = PdfReader(path)
        fonts = pdf.pages[0]["/Resources"]["/Font"]
        names = set()
        for ref in fonts.values():
            font = ref.get_object()
            names.add(str(font["/BaseFont"]).split("+")[-1].lstrip("/"))
            if "/DescendantFonts" in font:
                font = font["/DescendantFonts"][0].get_object()
            if "/FontFile2" not in font["/FontDescriptor"]:
                raise RuntimeError(f"{path}: expected embedded TrueType font")
        if not any(n.startswith("STIXGeneral") for n in names) or any(
                not n.startswith("STIX") for n in names):
            raise RuntimeError(f"{path}: unexpected fonts {names}")
        print(path.name, sorted(names))
    return paths


def compile_paper(dest, name):
    def run(*args):
        print(*args, flush=True)
        with (dest / f"{name}-build.txt").open("ab") as log:
            subprocess.run(args, cwd=dest, stdout=log, stderr=subprocess.STDOUT, check=True)

    latex = ("pdflatex", "-interaction=nonstopmode", "-halt-on-error",
             "-file-line-error", f"{name}.tex")
    run(*latex)
    if name == "main":
        run("bibtex", "main")
        run(*latex)
    run(*latex)
    run(*latex)
    log = dest / f"{name}.log"
    run(sys.executable, str(ROOT / "verify_layout.py"), log.name)
    if re.search(r"undefined (references|citations)|multiply defined|Rerun to get",
                 log.read_text(errors="replace"), re.I):
        raise RuntimeError(f"Unresolved LaTeX references in {log}")
    pdf = dest / f"{name}.pdf"
    print(name, len(PdfReader(pdf).pages), "pages")
    return pdf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="spectral-pls-reproducibility checkout")
    parser.add_argument("--output", required=True, type=Path, help="new directory outside the repository")
    args = parser.parse_args()
    dest = args.output.resolve()
    if dest.is_relative_to(ROOT.parents[1]) or dest.is_relative_to(args.source.resolve()):
        parser.error("Choose an output location outside both source trees")
    if not __debug__:
        parser.error("Run without -O so all frozen-data assertions are enabled")
    stage(dest)
    render(dest, args.source.resolve())
    files = verify_figures(dest)
    # Compile against this run's figures at the same paths used by the paper.
    published = dest / "figures/stix"
    published.mkdir(parents=True)
    for figure in files:
        shutil.copyfile(figure, published / figure.name)
    for name in ("main", "supplement"):
        files.append(compile_paper(dest, name))
    hashes = {p.relative_to(dest).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in files}
    (dest / "verified.json").write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
