# members-reader

[![CI](https://github.com/Turpin75/members-reader/actions/workflows/ci.yml/badge.svg)](https://github.com/Turpin75/members-reader/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

Read **semicolon-separated members files** into typed, immutable Python objects, from your code or
from the command line.

```text
id;first_name;last_name;email;gender;ip_address        →   Member(id=1, first_name='Ada', ...)
1;Ada;Martin;ada.martin@example.com;Female;192.0.2.10        member.full_name == "Ada Martin"
```

- **No dependencies.** Standard library only, so it adds nothing to your dependency tree.
- **Typed.** Ships a `py.typed` marker; works with mypy, Pyright and IDE autocompletion.
- **Streams large files.** `read_members()` yields one row at a time.
- **Clear errors.** Malformed files raise `MembersFormatError` with the line number.
- **CLI included.** `members-reader members.csv --format json`.

## Contents

- [Installation](#installation)
- [Quick start](#quick-start)
- [Input file format](#input-file-format)
- [Library usage](#library-usage)
- [Command-line usage](#command-line-usage)
- [Error handling](#error-handling)
- [Integration recipes](#integration-recipes)
- [API reference](docs/api.md)
- [Development](#development)
- [Versioning and changelog](#versioning-and-changelog)
- [License](#license)

## Installation

Requires Python 3.11 or newer.

```bash
# From PyPI (once published)
pip install members-reader

# Straight from GitHub, latest commit on main
pip install "git+https://github.com/Turpin75/members-reader.git"

# A specific released version from GitHub
pip install "git+https://github.com/Turpin75/members-reader.git@v1.0.0"
```

To declare it as a dependency of your own project:

```toml
# pyproject.toml
[project]
dependencies = ["members-reader>=1.0,<2"]
# or, before it is on PyPI:
# dependencies = ["members-reader @ git+https://github.com/Turpin75/members-reader.git@v1.0.0"]
```

```text
# requirements.txt
members-reader>=1.0,<2
```

With other tools: `uv add members-reader` or `poetry add members-reader`.

## Quick start

```python
from members_reader import load_members

members = load_members("members.csv")
for member in members:
    print(member.id, member.full_name, member.email)
```

```bash
members-reader members.csv            # one full name per line
members-reader members.csv -f json    # JSON array
```

A sample file is provided in [`examples/members.example.csv`](examples/members.example.csv), and
runnable examples in [`examples/basic_usage.py`](examples/basic_usage.py).

## Input file format

| Rule        | Details                                                                                    |
|-------------|--------------------------------------------------------------------------------------------|
| Delimiter   | `;` by default. Override with `delimiter=` / `--delimiter`.                                |
| Encoding    | UTF-8, with or without BOM (files saved by Excel work). Override with `encoding=`.         |
| Header      | Required, first line. Must contain the six columns below; order does not matter.           |
| Extra cols  | Allowed and ignored.                                                                       |
| Quoting     | Standard CSV quoting (`"Doe; Jr."`) is supported.                                          |
| Whitespace  | Leading/trailing spaces around every value are removed.                                    |
| Blank lines | Skipped.                                                                                   |

Required columns:

| Column       | Python type | Validation                                                            |
|--------------|-------------|-----------------------------------------------------------------------|
| `id`         | `int`       | Must be an integer, otherwise `MembersFormatError`.                   |
| `first_name` | `str`       | None. May be empty.                                                   |
| `last_name`  | `str`       | None. May be empty.                                                   |
| `email`      | `str`       | None. Validate it yourself if your application needs to.              |
| `gender`     | `str`       | None. Free text.                                                      |
| `ip_address` | `str`       | None at read time. `member.ip` returns a parsed address or `None`.    |

Example:

```text
id;first_name;last_name;email;gender;ip_address
1;Ada;Martin;ada.martin@example.com;Female;192.0.2.10
2;Bruno;Lefèvre;bruno.lefevre@example.org;Male;198.51.100.7
```

## Library usage

Everything you need is importable from the top-level package:

```python
from members_reader import Member, MembersFormatError, load_members, read_members, REQUIRED_COLUMNS
```

### Load a whole file

```python
members = load_members("members.csv")   # list[Member]
```

Use this when the file fits comfortably in memory. Either the whole file is valid and you get every
row, or an exception is raised.

### Stream a large file

```python
for member in read_members("huge.csv"):  # Iterator[Member]
    process(member)
```

Rows are parsed one by one. If row 50 000 is malformed, the 49 998 rows before it have already
been yielded when the exception is raised.

### Paths, `Path` objects, open files, strings in memory

```python
from pathlib import Path
import io, sys

load_members("members.csv")              # str: always treated as a path
load_members(Path("data") / "members.csv")
with open("members.csv", newline="", encoding="utf-8") as f:
    load_members(f)                      # open file, not closed for you
load_members(io.StringIO(csv_text))      # CSV text already in memory
load_members(sys.stdin)
```

### Other delimiters and encodings

```python
load_members("export.csv", delimiter=",")
load_members("legacy.csv", encoding="latin-1")
```

### Working with `Member`

```python
m = members[0]
m.id            # 1
m.full_name     # "Ada Martin" (no stray spaces if a part is empty)
m.ip            # IPv4Address('192.0.2.10'), or None if invalid
m.to_dict()     # {"id": 1, "first_name": "Ada", ...}

by_id = {m.id: m for m in members}       # Member is hashable
```

`Member` is a frozen dataclass: attributes cannot be reassigned. To derive a modified copy, use
`dataclasses.replace(m, email="new@example.com")`.

## Command-line usage

Installing the package adds a `members-reader` command. `python -m members_reader` is equivalent.

```text
usage: members-reader [-h] [-f {names,json,csv}] [-d DELIMITER] [--encoding ENCODING] [-V] file

positional arguments:
  file                  path to the members file, or "-" to read standard input

options:
  -f, --format {names,json,csv}
                        output format: one full name per line (default), a JSON array, or CSV
  -d, --delimiter DELIMITER
                        field separator of the input file (default: ';')
  --encoding ENCODING   text encoding of the input file (default: utf-8-sig)
  -V, --version         show program's version number and exit
```

Examples:

```bash
members-reader members.csv | sort | uniq -d          # find duplicate names
members-reader members.csv -f json | jq '.[] | select(.gender == "Female") | .email'
cat members.csv | members-reader - -f json > members.json
members-reader export.csv -d , -f csv > normalised.csv
```

Exit codes, for use in scripts and CI:

| Code | Meaning                                                 |
|------|---------------------------------------------------------|
| `0`  | Success.                                                |
| `1`  | File not found, or file malformed (message on stderr).  |
| `2`  | Invalid command-line arguments.                         |

## Error handling

| Exception            | When                                                                                 |
|----------------------|--------------------------------------------------------------------------------------|
| `FileNotFoundError`  | The path does not exist.                                                             |
| `MembersFormatError` | Empty file, missing required column, row with too few fields, or non-integer `id`. |
| `UnicodeDecodeError` | The file is not in the given encoding. Pass the right `encoding=`.                  |

`MembersFormatError` is a subclass of `ValueError` and has a `line` attribute (1-based line
number, or `None` for whole-file problems):

```python
try:
    members = load_members(path)
except MembersFormatError as error:
    log.warning("Rejected %s at line %s: %s", path, error.line, error)
```

When the header looks like a single column, the message suggests checking the delimiter, which
is the most common mistake (`missing column(s) ... (is the delimiter really ';'?)`).

## Integration recipes

**pandas**

```python
import pandas as pd
df = pd.DataFrame(m.to_dict() for m in read_members("members.csv"))
```

**JSON API (FastAPI)**

```python
from fastapi import FastAPI
from members_reader import load_members

app = FastAPI()
MEMBERS = {m.id: m for m in load_members("members.csv")}

@app.get("/members/{member_id}")
def get_member(member_id: int):
    return MEMBERS[member_id].to_dict()
```

**Validating an uploaded file (Flask)**

```python
import io
from members_reader import MembersFormatError, load_members

@app.post("/upload")
def upload():
    text = io.StringIO(request.files["file"].read().decode("utf-8-sig"))
    try:
        members = load_members(text)
    except MembersFormatError as error:
        return {"error": str(error), "line": error.line}, 400
    return {"imported": len(members)}
```

**SQLite**

```python
import sqlite3
with sqlite3.connect("members.db") as db:
    db.execute("CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY, first_name, last_name, email, gender, ip_address)")
    db.executemany(
        "INSERT OR REPLACE INTO members VALUES (:id, :first_name, :last_name, :email, :gender, :ip_address)",
        (m.to_dict() for m in read_members("members.csv")),
    )
```

## Development

```bash
git clone https://github.com/Turpin75/members-reader.git
cd members-reader
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

pytest                 # tests
pytest --cov           # tests with coverage
ruff check .           # lint
ruff format .          # format
mypy                   # type check (strict)
python -m build        # build wheel + sdist into dist/
```

Project layout:

```text
src/members_reader/
  __init__.py     public API (everything users should import)
  models.py       Member dataclass, REQUIRED_COLUMNS
  reader.py       read_members, load_members, MembersFormatError
  cli.py          command-line interface
tests/            pytest suite
examples/         sample data and usage script
docs/api.md       full API reference
```

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Versioning and changelog

This project follows [Semantic Versioning](https://semver.org/). The public API is what is
listed in `members_reader.__all__` plus the CLI options and exit codes; anything else
(e.g. `members_reader.reader._parse`) may change without notice. All changes are recorded in
[CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
