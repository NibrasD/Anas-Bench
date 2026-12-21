# Running ANAS-Bench with a free local model (Ollama)

This runs a small open-weight model entirely on your own computer: no API key, no cost, no data leaves the machine.

## 1. Install
- Ollama: https://ollama.com/download (Windows, macOS, Linux)
- Python ≥ 3.11 and git

## 2. Get the benchmark
```bash
git clone -b claude/sharp-turing-5l4ck1 https://github.com/NibrasD/Anas-Bench.git
cd Anas-Bench
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python3 -m pip install -e ".[all]" # Windows: python instead of python3
anas-bench validate-dataset
```

## 3. Prepare the model (≈ 4.7 GB download)
```bash
ollama pull qwen2.5:7b
ollama create anas-qwen2.5-7b-16k -f configs/ollama/Modelfile.qwen2.5-7b
```
The Modelfile raises the context window to 16k tokens; without it, long episodes could be silently truncated.

## 4. Run, smallest first
```bash
# smoke test: 2 episodes
anas-bench run --model ollama-qwen2.5-7b --condition L1 --limit 2 --output results/qwen-smoke --confirm-external
# headline contrast: fully Arabic (L1) vs fully English (L8), 48 episodes
anas-bench run --model ollama-qwen2.5-7b --condition L1,L8 --output results/qwen/L1L8 --confirm-external
# full pilot matrix: 192 episodes
anas-bench run --model ollama-qwen2.5-7b --output results/qwen/pilot --confirm-external
```
`--confirm-external` is required for any non-control model; for a local Ollama model it incurs no cost.

## 5. Analyse
```bash
anas-bench analyze --input results/qwen/pilot --output reports/qwen
anas-bench generate-figures --input reports/qwen --output figures/qwen
anas-bench build-dashboard --analysis reports/qwen --output dashboard/index.html
```

## Notes for reporting
- Record the model digest (`ollama list`) and Ollama version (`ollama --version`) in `model_revision`.
- Results of a 7B local model are results *for that model only*; the pilot is exploratory (see `docs/research/limitations.md`).
