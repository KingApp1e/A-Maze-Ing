
VENV = .venv
PYTHON = ./.venv/bin/python3
PIP = ./.venv/bin/pip
CONFIG = config.txt

.venv/bin/activate:
	python3 -m venv .venv
	$(PIP) install "pydantic>=2.0"

install:
	pyhton3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip falke8 mypy

run: install
	$(PYTHON) a_maze_ing.py $(CONFIG)
	
debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	rm -rf __pycache__
	rm -rf .mypy_cache

lint:
	$(PYTHON) -m flake8 . --exclude=.venv
	$(PYTHON) -m mypy . --exclude=.venv --warn-return-any --warn-unused-ignores
			--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict: lint
	$(PYTHON) python3 -m mypy . --exculde=.venv --strict

.PHONY: install run debug clean lint lint-strict
