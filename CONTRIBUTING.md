# Contributing

Thanks for helping improve members-reader! Bug reports, documentation fixes and pull requests are
all welcome.

## Reporting a bug

Open an issue with:

- the version (`members-reader --version`) and Python version (`python --version`);
- a **minimal** CSV sample that reproduces the problem (use made-up data, never real personal data);
- the command or code you ran, what you expected, and what happened (full traceback if any).

## Setting up

```bash
git clone https://github.com/Turpin75/members-reader.git
cd members-reader
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Before opening a pull request

All of these must pass; CI runs the same checks on Linux, macOS and Windows:

```bash
ruff format .
ruff check .
mypy
pytest
```

Guidelines:

- Add or update tests for every behaviour change.
- Keep the package dependency-free (standard library only).
- Public API = `members_reader.__all__` + CLI options + exit codes. Changing or removing any of it is
  a breaking change and needs a major version bump; discuss it in an issue first.
- Document user-visible changes in the `Unreleased` section of [CHANGELOG.md](CHANGELOG.md), and
  update [README.md](README.md) / [docs/api.md](docs/api.md) if needed.
- Write docstrings for public functions (Google style, as in the existing code).

## Releasing (maintainers)

1. Move the `Unreleased` entries in `CHANGELOG.md` under a new version heading.
2. Bump `version` in `pyproject.toml`.
3. Commit, then tag and push: `git tag v1.2.3 && git push origin v1.2.3`.
4. The `release` workflow builds the package, publishes it to PyPI and creates a GitHub release.
