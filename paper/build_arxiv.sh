#!/usr/bin/env bash
# Build the arXiv source bundle (pdfLaTeX, with the compiled .bbl) and check that it compiles on its own.
#   bash paper/build_arxiv.sh   ->  paper/anas-bench-arxiv.tar.gz
set -euo pipefail
cd "$(dirname "$0")"
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex >/dev/null
OUT=$(mktemp -d)
mkdir -p "$OUT/figures" "$OUT/tables"
cp main.tex main.bbl acl.sty arabic_example.pdf "$OUT/"   # the .bbl replaces references.bib and the .bst on arXiv
for f in $(grep -o "figures/[A-Za-z0-9_]*\.png" main.tex | sort -u); do cp "$f" "$OUT/figures/"; done
cp tables/*.tex "$OUT/tables/"
# arXiv runs pdfLaTeX twice with the supplied .bbl; reproduce that here.
(cd "$OUT" && pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null && pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null \
  && ! grep -E "undefined|^!" main.log && rm -f main.aux main.log main.out main.pdf)
tar -czf anas-bench-arxiv.tar.gz -C "$OUT" .
rm -rf "$OUT"
echo "wrote paper/anas-bench-arxiv.tar.gz"
