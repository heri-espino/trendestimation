# On the inversion of the normalized smoothness index in penalized least squares

Standalone research note for discussion with the professor — Heriberto Espino-Montelongo, December 2026.

## Contents and scope

[LaTeX note, including appendices](main.tex). This expanded version derives the reciprocal spectral sum, explains the null-space contribution and proves invertibility. It clears denominators explicitly for ranks 1, 2, 3 and 4, states the general determinant identity, and explains the Abel–Ruffini limitation and eigenvalue multiplicities. Appendices A and B develop Cardano's cubic and Ferrari's quartic reductions; the remaining appendices establish Jensen bounds, endpoint expansions and monotone Newton convergence.

For the unweighted difference penalty let $r=n-d$, $B=D_dD_d^\top$ and $\delta_i=\rho_i^2>0$. Then

$$S_d(\lambda)=1-\frac1r\sum_{i=1}^r\frac1{1+\lambda\delta_i}.$$

Writing $P(\lambda)=\det(I_r+\lambda B)=\sum_{k=0}^r e_k\lambda^k$ gives

$$\Lambda_{n,d}(s)=\text{the unique positive root of }\sum_{k=0}^r(k-rs)e_k\lambda^k=0,\quad 0<s<1.$$

The degree before cancellation is $r$; the reduced degree is the number of distinct positive eigenvalues. Abel–Ruffini rules out a general radical formula for arbitrary degree-five and higher polynomials, not automatically for this structured family.

## Worked examples

For fixed difference order $d=2$, the note derives the determinant polynomials and target equations for $n=3,4,5,6,7$ (ranks 1–5). The independently computed roots are:

| n | rank | s=0.50 | s=0.90 | s=0.99 |
|---:|---:|---:|---:|---:|
| 3 | 1 | 0.166667 | 1.500000 | 16.500000 |
| 4 | 2 | 0.223607 | 2.574773 | 29.567414 |
| 5 | 3 | 0.259486 | 4.018764 | 48.983437 |
| 6 | 4 | 0.283146 | 5.817152 | 75.993742 |
| 7 | 5 | 0.300194 | 7.932640 | 111.804334 |

## Reproduction

From this directory, with TeX Live (STIX Two, AMS math, booktabs, microtype, xcolor, hyperref, latexmk):

    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

The locally compiled eight-page PDF was rendered and inspected, with no unresolved reference or overfull-box warnings. Exact source Git blob: 7a46d2a9d975df6be194bb643f5ff1ff4df1a9df. Local PDF SHA-256: 0561b674510e50937fc69368aa766853cf085f200387736d829c46baa3fa7051. PDF metadata can vary on recompilation. The PDF binary is not yet stored in Git; the exact source is retained and the local PDF is supplied separately to the author.

Run the deterministic example check with Python, NumPy, SciPy and SymPy:

    python verify_examples.py

This is an independent mathematical note, not a new benchmark, solver change, modification to a canonical manuscript, or novelty claim. The index uses rank normalization, distinct from Guerrero's original n-normalization. No claim of generic nonsolvability for this particular polynomial family is established.
