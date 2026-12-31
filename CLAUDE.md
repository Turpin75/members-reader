# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

`members-reader`: a dependency-free Python package (src layout, hatchling) that parses semicolon-separated members files into frozen `Member` dataclasses, plus a `members-reader` CLI. Python >= 3.11.

- `src/members_reader/reader.py`: `read_members` (generator), `load_members` (list), `MembersFormatError` (has `.line`).
- `src/members_reader/models.py`: `Member`, `REQUIRED_COLUMNS`.
- `src/members_reader/cli.py`: argparse CLI; `main(argv) -> int` returns the exit code (0 ok, 1 data error, 2 usage).
- Public API = `members_reader.__all__` + CLI options + exit codes (SemVer). Keep README.md, docs/api.md and CHANGELOG.md (`Unreleased`) in sync with any change to it.

## Commands

```bash
pip install -e ".[dev]"
pytest                       # single test: pytest tests/test_reader.py::test_full_name
ruff check . && ruff format --check .
mypy                         # strict, src/ only
python -m build
```

CI (`.github/workflows/ci.yml`) runs the same on Linux/macOS/Windows × Python 3.11–3.14. Pushing a `v*` tag runs `release.yml` (PyPI trusted publishing + GitHub release).

## Data notes

- Input is **semicolon-delimited**, columns `id;first_name;last_name;email;gender;ip_address`, default encoding `utf-8-sig`.
- The root `members.csv` (1000 rows, personal-looking emails/IPs) is local only and git-ignored: never commit it or send it to external services. Tests and docs use `examples/members.example.csv` (fake data, documentation-range IPs).
- `read_members.py` is the original script, kept for reference; `members-reader members.csv` produces identical output.
