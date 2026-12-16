"""Create a self-contained, source-matched CSDA Part I manuscript ZIP."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re
import hashlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "csda-I-scholarly-rewrite.zip"
files = {"main.pdf", "main.tex", "cas-sc.cls", "cas-common.sty",
         "cas-model2-names.bst", "references.bib", "algorithmic_references.bib",
         "SOURCE_COMMIT.txt"}
seen = set()

def visit(rel):
    if rel in seen:
        return
    seen.add(rel)
    files.add(rel)
    source = (ROOT / rel).read_text(encoding="utf-8")
    source = re.sub(r"(?<!\\)%[^\n]*", "", source)
    for name in re.findall(r"\\(?:input|include)\{([^}]+)\}", source):
        path = name if Path(name).suffix else name + ".tex"
        visit(path)
    for name in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", source):
        path = name
        if not Path(name).suffix:
            path = next((name + ext for ext in (".pdf", ".png", ".jpg", ".eps") if (ROOT / (name + ext)).exists()), name)
        files.add(path)

visit("main.tex")
for name in sorted(files):
    if not (ROOT / name).is_file():
        raise FileNotFoundError(name)
with ZipFile(OUT, "w", ZIP_DEFLATED, compresslevel=9) as z:
    for name in sorted(files):
        z.write(ROOT / name, name)
    z.writestr("README.txt", "Revised CSDA Part I manuscript. Compile main.tex using pdfLaTeX, BibTeX, pdfLaTeX twice. The compiled main.pdf is included. SOURCE_COMMIT.txt identifies its source commit. For Overleaf, upload this ZIP as a new project and choose main.tex.")
with ZipFile(OUT) as z:
    assert z.testzip() is None
    assert z.read("main.pdf") == (ROOT / "main.pdf").read_bytes()
print(f"{OUT.name}: {len(files)+1} files, {OUT.stat().st_size} bytes; SHA256 {hashlib.sha256(OUT.read_bytes()).hexdigest()}")
