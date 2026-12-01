# Spectral and structured algorithms for smoothness-indexed PLS selection

Independent theoretical manuscript, not submitted. Restored from the author-supplied 20-page unified manuscript (matching Git source at 6ec125ad955b549e135db12218ca8166d6f4b790, original main.tex blob b572204ca1f9a6388f2e281a6b81593e9d12be88). Only this numerical paper is revised. The Gaussian paper, unified paper and Springer manuscript remain unchanged.

## Scope
- Full deterministic PLS, difference-order interpretation, polynomial nullspace, direct SVD and Gram equivalence, shift-free reconstruction, normalized S and inverse, exact CV/GCV/AICc/residual BIC.
- Full structured algorithm comparison, selected-inverse recurrences, two landscape tables (method costs and reference provenance), amortized work and memory, stability and workload policy, fixed third-order worked example.
- New explicit derivations: concavity and inverse brackets, deletion identity, residual/trace reductions, interior score derivatives, four workload cases. These algebraic developments require coauthor review. No experiments, timing, implementation benchmark or Gaussian likelihood/precision section. Retained historic audits in provenance/ refer to the ORIGINAL unified manuscript, not the scope of this article. Existing prior numerical manuscript and figures are preserved in Git history (publication commit 6ec125ad955b549e135db12218ca8166d6f4b790) and original archives; not evidence in this theory paper.
- Existing bibliography files and CAS template retained verbatim.

## Build
From this directory: pdflatex -interaction=nonstopmode -halt-on-error main.tex; bibtex main; repeat pdflatex three times. Run python verify_layout.py main.log and python rotate_landscape_tables.py main.pdf (pypdf), then the latter with --check. ZIP includes modular sections, bibliographies, template and icons, PDF and logs. No experimental or numerical runner invoked; PC08 is used only for typesetting and packaging. Review rendered pages, source and declarations before submission.
