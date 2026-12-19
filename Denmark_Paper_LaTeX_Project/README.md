# Spatial dependence and the cost of electricity reserve procurement (Denmark)

Two-column journal-style manuscript (44 pages, 84 tables, 17 figures, 50 Harvard references).

## Build
    pdflatex main.tex   # run three times; the reference list is a hand-built thebibliography (no BibTeX)

## Layout
- `main.tex` – preamble, front page (article info and abstract), section inputs, appendices
- `sections/` – s01 introduction ... s10 appendices; `sections/orig/` holds text carried over from the preprint
- `tables/` – T01–T70 (archive Tables 1–70), G01–G05 (GIS tables), X01 (cost components and break-even prices)
- `figures/` – 17 figures (f01–f17, fcurve, fG1, fG2)
- `references.tex`, `refs_keys.txt` – 50 references; `scripts/make_refs.py` regenerates the list
- `scripts/build_tables.py <archive_dir> tables` – rebuilds the LaTeX tables from the archived CSV outputs
- `scripts/gis_analysis.py` – GIS statistics and maps (Figures G1, G2) from the PyPSA-Eur extract
- `scripts/check_citations.py .` – checks that every citation is in the list and every reference is cited
- `scripts/verify.py`, `curve.py`, `inputs.sha256` – original preprint verification, cost-curve code and input digests

Table numbers in the paper follow order of appearance; each table caption cites the archive table it comes from.
The scripts rebuild tables and figures from archived outputs; they do not repeat downloads, simulations or bootstrap draws.
