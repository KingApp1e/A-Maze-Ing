
PYTHON = ./.venv/bin/python3
PIP = ./.venv/bin/pip

.venv/bin/activate: "pydantic>=2.0"
	python3 -m venv .venv
	$(PIP) install -r "pydantic>=2.0"

.venv: .venv/bin/activate

install: .venv


run: install
	$(PYTHON) a_maze_ing.py config.txt
	
debug:

clean:
	rm -rf __pycache__
	rm -rf .mypy_cache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict: lint
	mypy . --strict

.PHONY: install run debug clean lint lint-strict
