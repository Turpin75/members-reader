# API reference

Everything below is importable from `members_reader`. Names not listed here are private.

```python
from members_reader import (
    Member,
    MembersFormatError,
    REQUIRED_COLUMNS,
    load_members,
    read_members,
    __version__,
)
```

---

## `read_members(source, *, delimiter=";", encoding="utf-8-sig") -> Iterator[Member]`

Yield the members of a CSV file one by one, lazily.

| Parameter   | Type                                         | Description                                                                                       |
|-------------|----------------------------------------------|---------------------------------------------------------------------------------------------------|
| `source`    | `str`, `os.PathLike`, `TextIO`, `Iterable[str]` | A path, or an open text stream. **A `str` is always a path**; wrap CSV text in `io.StringIO`. |
| `delimiter` | `str`, keyword-only                          | Field separator. Default `";"`.                                                                   |
| `encoding`  | `str`, keyword-only                          | Used only when `source` is a path. Default `"utf-8-sig"` (UTF-8, BOM tolerated).                 |

**Yields** one `Member` per non-blank data row, in file order.

**Raises**

- `FileNotFoundError`: path does not exist (raised on the first `next()`, not at call time, since
  this is a generator).
- `MembersFormatError`: see below. Rows before the faulty one have already been yielded.
- `UnicodeDecodeError`: file does not match `encoding`.

**Notes**

- Streams you pass in are not closed.
- When passing your own file object, open it with `newline=""` as recommended by the `csv`
  module, so that quoted fields containing line breaks are read correctly.
- The function is a generator: nothing is read until you iterate.

---

## `load_members(source, *, delimiter=";", encoding="utf-8-sig") -> list[Member]`

Same as `list(read_members(...))`. All-or-nothing: either every row is returned or an exception is
raised.

---

## `class Member`

Frozen, slotted dataclass. Immutable and hashable; equality compares all fields.

```python
Member(id: int, first_name: str, last_name: str, email: str, gender: str, ip_address: str)
```

| Attribute    | Type  | Source column | Notes                            |
|--------------|-------|---------------|----------------------------------|
| `id`         | `int` | `id`          | Parsed with `int()`.             |
| `first_name` | `str` | `first_name`  | Whitespace stripped.             |
| `last_name`  | `str` | `last_name`   | Whitespace stripped.             |
| `email`      | `str` | `email`       | Not validated.                   |
| `gender`     | `str` | `gender`      | Free text.                       |
| `ip_address` | `str` | `ip_address`  | Raw text; see `ip`.              |

### `Member.full_name -> str` (property)

`first_name` and `last_name` separated by one space. Empty parts are left out, so
`Member(1, "Ada", "", ...).full_name == "Ada"`.

### `Member.ip -> IPv4Address | IPv6Address | None` (property)

`ip_address` parsed with `ipaddress.ip_address()`. Returns `None` if the value is empty or invalid,
never raises.

### `Member.to_dict() -> dict[str, int | str]`

Plain dict keyed by column name, in `REQUIRED_COLUMNS` order. Suitable for `json.dumps`,
`csv.DictWriter`, pandas or database drivers.

---

## `class MembersFormatError(ValueError)`

Raised when the file structure is wrong.

| Attribute | Type          | Description                                                 |
|-----------|---------------|-------------------------------------------------------------|
| `line`    | `int \| None` | 1-based line number, `None` for whole-file problems.        |

`str(error)` is prefixed with `line N: ` when `line` is set.

| Situation                             | `line` | Message starts with                                   |
|---------------------------------------|--------|-------------------------------------------------------|
| Empty file                            | `None` | `file is empty: expected a header row`                |
| Header lacks a required column        | `1`    | `line 1: missing column(s) ...`                       |
| Data row has fewer fields than header | `N`    | `line N: row has too few fields (no value for ...)`   |
| `id` is not an integer                | `N`    | `line N: id 'abc' is not an integer`                  |

Because it subclasses `ValueError`, existing `except ValueError` handlers also catch it.

---

## `REQUIRED_COLUMNS: tuple[str, ...]`

`("id", "first_name", "last_name", "email", "gender", "ip_address")`. Useful to write files in the
expected format:

```python
import csv
from members_reader import REQUIRED_COLUMNS

with open("out.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=REQUIRED_COLUMNS, delimiter=";")
    writer.writeheader()
    writer.writerows(m.to_dict() for m in members)
```

---

## `__version__: str`

The installed package version, e.g. `"1.0.0"`.

---

## CLI: `members_reader.cli.main(argv=None) -> int`

Entry point of the `members-reader` command. Returns the exit status instead of exiting, so it can
be called from tests or other Python code:

```python
from members_reader.cli import main
status = main(["members.csv", "--format", "json"])
```

See the README for options and exit codes.
