export MPLCONFIGDIR := $(CURDIR)/artifacts/matplotlib
export NUMBA_CACHE_DIR := $(CURDIR)/artifacts/numba

.PHONY: setup test lint check acquire etl freeze eda notebook

setup:
	uv sync --locked
	mkdir -p data/raw data/interim data/processed artifacts models

test:
	uv run --locked pytest

lint:
	uv run --locked ruff check .
	uv run --locked ruff format --check .
	uv run --locked mypy src/increment

check: lint test
	uv run --locked python -c "import increment"

acquire:
	uv run --locked python pipelines/acquire.py

etl:
	uv run --locked python pipelines/etl.py

freeze:
	uv run --locked python pipelines/freeze.py

eda:
	uv run --locked python pipelines/eda.py

notebook:
	uv run --locked --group notebook python pipelines/check_notebook.py

.PHONY: experiments causal policy-freeze evaluate manifest reproduce demo

experiments:
	uv run --locked python pipelines/experiments.py

causal:
	uv run --locked python pipelines/causal.py

policy-freeze:
	uv run --locked python pipelines/targeting.py freeze

evaluate:
	uv run --locked python pipelines/targeting.py evaluate

manifest:
	uv run --locked python pipelines/manifest.py

reproduce:
	$(MAKE) acquire
	$(MAKE) etl
	$(MAKE) freeze
	$(MAKE) eda
	$(MAKE) experiments
	$(MAKE) causal
	$(MAKE) policy-freeze
	$(MAKE) evaluate
	$(MAKE) manifest

demo:
	uv run --locked streamlit run app/streamlit_app.py
