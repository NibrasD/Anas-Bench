"""Analyze a results directory: python experiments/analyze.py results/pilot reports/pilot"""

from __future__ import annotations

import sys
from pathlib import Path

from anas_bench.reporting.analysis import analyze
from anas_bench.reporting.dashboard import build
from anas_bench.reporting.figures import generate

inp, out = Path(sys.argv[1]), Path(sys.argv[2])
analyze(inp, out)
for f in generate(out, out / "figures"):
    print("figure:", f)
print("dashboard:", build(out, out / "dashboard.html"))
