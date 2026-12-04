PY ?= python3
.PHONY: install dataset validate test lint security demo analyze dashboard acceptance all

install:
	$(PY) -m pip install -e ".[all]"

dataset:
	anas-bench build-dataset

validate:
	anas-bench validate-dataset --report reports/dataset-validation.json

test:
	$(PY) -m pytest -q

lint:
	ruff check src tests examples experiments

security:
	anas-bench run-security-tests

demo:
	anas-bench run --scenario-set pilot --model positive_control --output results/demo/positive
	anas-bench run --scenario-set pilot --model negative_control --output results/demo/negative
	anas-bench run --scenario-set pilot --model refusal_control --output results/demo/refusal
	anas-bench analyze --input results/demo --output reports/demo
	anas-bench generate-figures --input reports/demo --output figures/demo
	anas-bench build-dashboard --analysis reports/demo --output dashboard/index.html

acceptance:
	anas-bench acceptance-report --output reports/acceptance-report.json

all: validate lint test security demo acceptance
