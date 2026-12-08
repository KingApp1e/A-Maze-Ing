
AMAZING = a-maze-ing.py
VENV = .venv
PYTHON = ./.venv/bin/python3
PIP = ./.venv/bin/pip
CONFIG = config.txt

.venv/bin/activate:
	@python3 -m venv .venv
	@$(PIP) install -q "pydantic>=2.0"

install: .venv/bin/activate
	@python3 -m venv $(VENV)
	@$(PYTHON) -m pip install -q --upgrade pip flake8 mypy

run: .venv/bin/activate
	@$(PYTHON) $(AMAZING) $(CONFIG)
	
debug: install
	@$(PYTHON) -m pdb $(AMAZING) $(CONFIG)

clean:
	rm -rf __pycache__
	rm -rf .mypy_cache

lint:
	@$(PYTHON) -m flake8 . --exclude=.venv
	@$(PYTHON) -m mypy . --exclude=.venv --warn-return-any --warn-unused-ignores\
			--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict: lint
	@$(PYTHON) -m mypy . --exclude=.venv --strict

.PHONY: install run debug clean lint lint-strict
