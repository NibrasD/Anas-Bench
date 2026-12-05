#!/usr/bin/env bash
# Run ANAS-Bench against an open-weight GGUF model served locally by llama.cpp.
# No API key, no cost, no external calls during the run.
#
# Usage: experiments/run_local_gguf.sh <short-name> <gguf-path> <output-dir> [anas-bench run options...]
#   e.g. experiments/run_local_gguf.sh qwen2.5-1.5b ~/models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf results/local/qwen2.5-1.5b --condition L1,L8
# Env: LLAMA_SERVER (path to llama-server), CTX (default 16384), THREADS (default: nproc)
set -euo pipefail
SHORT="$1"; GGUF="$2"; OUT="$3"; shift 3
LLAMA_SERVER="${LLAMA_SERVER:-llama-server}"
CTX="${CTX:-16384}"; THREADS="${THREADS:-$(nproc)}"
CFG="configs/models/gguf-${SHORT}.json"
[ -f "$CFG" ] || { echo "missing $CFG" >&2; exit 2; }
SHA=$(sha256sum "$GGUF" | cut -d' ' -f1)
python3 - "$CFG" "$SHA" "$CTX" <<'PY'
import json, sys
p, sha, ctx = sys.argv[1], sys.argv[2], sys.argv[3]
c = json.load(open(p)); c["model_revision"] = f"gguf-sha256:{sha};ctx={ctx};server=llama.cpp --jinja"
json.dump(c, open(p, "w"), indent=2); open(p, "a").write("\n")
PY
mkdir -p "$OUT"
"$LLAMA_SERVER" -m "$GGUF" --jinja -c "$CTX" -t "$THREADS" -np 1 --host 127.0.0.1 --port 8080 > "$OUT/llama-server.log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null || true' EXIT
for _ in $(seq 1 120); do curl -sf http://127.0.0.1:8080/health >/dev/null && break; sleep 2; done
anas-bench run --model "gguf-${SHORT}" --output "$OUT" --confirm-external "$@"
