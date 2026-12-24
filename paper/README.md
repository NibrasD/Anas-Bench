# ANAS-Bench paper (arXiv preprint draft)

`main.tex` is the draft of the ANAS-Bench paper in the *ACL format
([acl-org/acl-style-files](https://github.com/acl-org/acl-style-files), commit `d5adc82`; `acl.sty` and
`acl_natbib.bst` are copied unchanged). `main.pdf` is the compiled draft.

## Build

```bash
python3 paper/make_tables.py      # tables/ and figures/ from reports/local and docs/assets
cd paper && latexmk -pdf main.tex  # pdfLaTeX, as arXiv requires
bash paper/build_arxiv.sh          # arXiv source bundle: paper/anas-bench-arxiv.tar.gz
```

arXiv compiles with pdfLaTeX, which cannot set Arabic script. The one Arabic example (Section 3.1) is therefore
typeset separately with XeLaTeX and the Amiri font into `arabic_example.pdf`, and included as a vector graphic:
`xelatex arabic_example.tex` (needs `texlive-xetex` and `fonts-hosny-amiri`). The main paper needs only
`texlive-latex-extra`, `texlive-fonts-recommended`, `texlive-bibtex-extra` and `latexmk`.

## Posting to arXiv

Upload `anas-bench-arxiv.tar.gz` as the source (it contains `main.bbl`, so arXiv does not need to run BibTeX).
`build_arxiv.sh` checks that the bundle compiles on its own with two pdfLaTeX passes.

Every number in `tables/` is generated from the committed analysis in `reports/local/`, the same source as
the README tables. Numbers in the prose were copied from those tables and from the README's R1–R7.

- `\usepackage[preprint]{acl}` gives the non-anonymous arXiv version.
- `\usepackage[review]{acl}` gives the anonymous, line-numbered version for peer review. For review, also
  replace the repository URL with an anonymised one.

## Checklist before posting (author)

- [x] Author block: Mostafa Lotfy, CEO, mehnalabs (`mostafalotfy@mehnalabs.com`), matching the arXiv account.
- [ ] Read the whole paper and confirm every statement. The "Use of AI assistants" paragraph states that the
      author reviewed the outputs, so this must be true before posting.
- [ ] Check Holm (1979) against the journal: it is the only `[NV]` entry left in `references.bib`. AgentDojo and
      the Granite model card were verified on 2026-12-20, and all other entries on 2026-12-17, against the arXiv
      API, the ACL Anthology, Crossref and Hugging Face.
- [ ] Optionally read MAMORI (IEEE IDAP 2026). The paper cites it by title only, because its full text could not be read.
- [x] Repository public at `github.com/NibrasD/Anas-Bench` (the availability URL in the paper).
- [x] Pre-posting review (2026-12-24): every number in the text checked against `reports/`, and the abstract cut
      to 1,835 characters to fit arXiv's 1,920-character limit. Paste `paper/arxiv-abstract.txt` into the arXiv
      abstract field.
- [ ] Submit from the author's arXiv account, following `paper/arxiv-submission.md` (cs.CL primary, cs.CR cross-list, CC BY 4.0, every metadata field). If arXiv asks for an endorsement, the steps are there too.
- [ ] Optional for v2: native-review sample, Arabic system-prompt condition, dialect extension, repetitions.
