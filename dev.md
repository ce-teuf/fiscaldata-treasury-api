# Development Guide

## Prerequisites

- Python 3.8+
- Git
- GNU Make (`make --version`)

---

## Setup

```bash
git clone https://github.com/<your-username>/fiscaldata-treasury-api.git
cd fiscaldata-treasury-api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

---

## Project Structure

```
fiscaldata-treasury-api/
├── core/                   # Python package (importable as `core`)
│   ├── __init__.py         # Public API + __version__
│   ├── client.py           # TreasuryClient
│   ├── endpoints.py        # Endpoint registry (ENDPOINTS dict)
│   ├── exceptions.py       # Exception hierarchy
│   ├── filters.py          # FilterBuilder
│   ├── models.py           # Pydantic v2 models
│   └── response.py         # APIResponse dataclass
├── tests/
│   ├── conftest.py         # Shared fixtures and mock payloads
│   ├── test_client.py
│   ├── test_filters.py
│   └── test_models.py
├── examples/               # Runnable usage scripts
├── docs/                   # mkdocs source pages
├── .github/workflows/
│   ├── tests.yml           # CI: run tests on every push / PR
│   └── publish.yml         # CD: publish to PyPI on version tag
├── Makefile                # Developer tasks and release automation
├── pyproject.toml          # Package metadata, dependencies, tool config
├── mkdocs.yml              # Documentation site config
└── CHANGELOG.md
```

---

## Daily Development

### Run tests

```bash
make test
# or directly:
pytest --cov=core --cov-report=term-missing
```

### Lint

```bash
make lint           # ruff check
make format         # ruff format (auto-fix)
make type-check     # mypy
```

### Run a single example against the live API

```bash
python examples/basic_usage.py
python examples/debt_analysis.py 2023
python examples/auction_analysis.py 2024
```

---

## Adding a New Endpoint

1. **Register it** in `core/endpoints.py`:

```python
"my_endpoint": EndpointInfo(
    path="/v2/accounting/od/my_dataset",
    description="Short description of what this dataset contains.",
    version="v2",
),
```

2. **Add a Pydantic model** in `core/models.py` (optional but recommended):

```python
class MyRecord(BaseRecord):
    record_date: date
    some_field: Optional[float] = None
```

3. **Add a convenience method** in `core/client.py`:

```python
def get_my_data(self, *, start_date: Optional[str] = None, limit: int = 100) -> List[MyRecord]:
    f = FilterBuilder()
    if start_date:
        f.gte("record_date", start_date)
    resp = self.get("my_endpoint", filters=f if f else None, sort="-record_date", page_size=limit)
    return [MyRecord(**r) for r in resp.data]
```

4. **Export the model** in `core/__init__.py` if needed.

5. **Write tests** in `tests/test_client.py` and `tests/test_models.py`.

---

## Making a Release

The release flow is automated by `Makefile` + `scripts/release.py`. It:

1. Verifies you are on `main` with a clean working tree
2. Reads the current version from `pyproject.toml`
3. Computes the next version
4. Writes the new version to `pyproject.toml` and `core/__init__.py`
5. Creates a git commit with your message (or a default one)
6. Creates a `vX.Y.Z` tag
7. Pushes the commit and the tag — triggering the `publish.yml` CI workflow

### Prerequisites

- On the `main` branch with no uncommitted changes
- `origin` remote configured (`git remote -v`)

### Patch release — `x.y.Z → x.y.Z+1`

For bug fixes and minor corrections.

```bash
make release-patch
make release-patch MSG="fix: handle null exchange rate on missing quarters"
```

### Minor release — `x.Y.z → x.Y+1.0`

For new features that are backward-compatible.

```bash
make release-minor
make release-minor MSG="feat: add get_top_federal() convenience method"
```

### Major release — `X.y.z → X+1.0.0`

For breaking changes to the public API.

```bash
make release-major
make release-major MSG="feat!: rename FilterBuilder.in_ to in_values"
```

### Running the script directly

`scripts/release.py` can also be invoked without Make:

```bash
python3 scripts/release.py patch "fix: my message"
python3 scripts/release.py minor
MSG="feat: my message" python3 scripts/release.py minor
```

### What happens after you run `make release-*`

```
make release-patch MSG="fix: ..."
    |
    +-- reads current version from pyproject.toml
    +-- computes new version
    +-- writes new version to pyproject.toml + core/__init__.py
    +-- git commit -m "fix: ..."
    +-- git tag vX.Y.Z
    +-- git push
    +-- git push origin vX.Y.Z
              |
              +-- GitHub Actions: publish.yml triggers
                      |
                      +-- python -m build
                      +-- pypa/gh-action-pypi-publish  -->  PyPI
```

---

## PyPI Trusted Publishing Setup (one-time)

This project uses PyPI Trusted Publishing (OIDC) — no API token stored in GitHub secrets.

### On PyPI

1. Log in to https://pypi.org
2. Go to **Account Settings → Publishing → Add a new pending publisher**
3. Fill in:

| Field | Value |
|-------|-------|
| PyPI project name | `fiscaldata-treasury-api` |
| Owner | `<your-github-username>` |
| Repository name | `fiscaldata-treasury-api` |
| Workflow filename | `publish.yml` |
| Environment name | `pypi` |

### On GitHub

1. Go to your repo → **Settings → Environments → New environment**
2. Name it `pypi`, leave defaults, click **Save**

### Re-trigger after fixing the publisher config

```bash
git tag -d v0.1.0
git push origin :refs/tags/v0.1.0
git tag v0.1.0
git push origin v0.1.0
```

---

## Manual publish (fallback)

If you need to publish without GitHub Actions:

```bash
pip install build twine
make build
twine upload dist/*
```

---

## Building the documentation

```bash
pip install -e ".[docs]"
mkdocs serve          # live preview at http://127.0.0.1:8000
mkdocs build          # build static site into site/
```

---

## Versioning policy

This project follows [Semantic Versioning](https://semver.org/):

| Change | Version part | Make target |
|--------|-------------|-------------|
| Bug fix, docs, internal refactor | Patch (`Z`) | `make release-patch` |
| New endpoint, new method, new model | Minor (`Y`) | `make release-minor` |
| Breaking API change | Major (`X`) | `make release-major` |

Keep `CHANGELOG.md` updated before releasing. Add entries under `## [Unreleased]`; the release commit moves them under the new version heading.
