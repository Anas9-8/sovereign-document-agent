# Needs Python 3.11 or newer and Ollama (https://ollama.com)
PY = venv/bin/python

run: setup       ## install, read the sample documents, open http://localhost:8000
	$(PY) -m scripts.ingest_cli
	OPEN_BROWSER=yes $(PY) -m uvicorn api.main:app --host 127.0.0.1 --port 8000

setup:
	test -d venv || python3 -m venv venv
	$(PY) -m pip install -q -r requirements.txt
	ollama pull qwen2.5:3b
	ollama pull paraphrase-multilingual

test:            ## needs no Ollama
	python3 -m venv venv && $(PY) -m pip install -q -r requirements.txt
	$(PY) -m pytest -q
	$(PY) -m ruff check src api scripts tests

evaluate:        ## asks 14 questions, takes several minutes without a graphics card
	$(PY) -m scripts.evaluate answers.json

.PHONY: run setup test evaluate
