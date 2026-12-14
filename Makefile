PYTHON = python3
CONFIG = config.json

.PHONY: install run debug test clean lint lint-strict

install:
	uv sync

run:
	uv run $(PYTHON) pac-man.py $(CONFIG)

debug:
	uv run $(PYTHON) -m pdb pac-man.py $(CONFIG)

test:
	uv run $(PYTHON) -m unittest discover -v

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .mypy_cache
	rm -rf highscores.json
	rm -rf .venv
	rm -rf mazegenerator

lint:
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict
