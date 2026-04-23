MSG ?=

export MSG

.PHONY: help test lint format type-check build clean \
        release-patch release-minor release-major

# ── Help ──────────────────────────────────────────────────────────────────
help:
	@echo ""
	@echo "  Development"
	@echo "    make test             Run the full test suite with coverage"
	@echo "    make lint             Check code style with ruff"
	@echo "    make format           Auto-format code with ruff"
	@echo "    make type-check       Run mypy type checker"
	@echo "    make build            Build wheel + sdist"
	@echo "    make clean            Remove build artefacts and caches"
	@echo ""
	@echo "  Release  (must be on main with a clean working tree)"
	@echo "    make release-patch [MSG='...']   x.y.Z  ->  x.y.Z+1"
	@echo "    make release-minor [MSG='...']   x.Y.z  ->  x.Y+1.0"
	@echo "    make release-major [MSG='...']   X.y.z  ->  X+1.0.0"
	@echo ""

# ── Development ───────────────────────────────────────────────────────────
test:
	pytest --cov=core --cov-report=term-missing

lint:
	ruff check core tests

format:
	ruff format core tests

type-check:
	mypy core

build:
	python -m build

clean:
	rm -rf dist/ build/ *.egg-info/ .pytest_cache/ .coverage \
	       htmlcov/ .ruff_cache/ .mypy_cache/ site/

# ── Release ───────────────────────────────────────────────────────────────
release-patch:
	@python3 scripts/release.py patch

release-minor:
	@python3 scripts/release.py minor

release-major:
	@python3 scripts/release.py major
