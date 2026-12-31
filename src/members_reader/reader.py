"""Functions that read members files."""

from __future__ import annotations

import csv
import os
from collections.abc import Iterable, Iterator
from typing import TextIO

from .models import REQUIRED_COLUMNS, Member

#: Anything :func:`read_members` accepts: a path, or an open text stream.
Source = str | os.PathLike[str] | TextIO | Iterable[str]

DEFAULT_DELIMITER = ";"
DEFAULT_ENCODING = "utf-8-sig"


class MembersFormatError(ValueError):
    """Raised when a members file does not have the expected structure.

    Attributes:
        line: 1-based line number in the file where the problem was found,
            or ``None`` when it concerns the file as a whole (e.g. a missing
            header).
    """

    def __init__(self, message: str, line: int | None = None) -> None:
        self.line = line
        super().__init__(f"line {line}: {message}" if line is not None else message)


def read_members(
    source: Source,
    *,
    delimiter: str = DEFAULT_DELIMITER,
    encoding: str = DEFAULT_ENCODING,
) -> Iterator[Member]:
    """Yield the members of a CSV file one by one.

    The file is read lazily, so even very large files use little memory.

    Args:
        source: A path to the file (``str`` or :class:`pathlib.Path`), or an
            already open text stream such as ``open(...)``, ``sys.stdin`` or
            :class:`io.StringIO`. A ``str`` is always treated as a *path*; to
            parse CSV text held in memory, wrap it in ``io.StringIO``.
            Streams are not closed by this function.
        delimiter: Field separator. Defaults to ``";"``.
        encoding: Text encoding, used only when ``source`` is a path. The
            default ``"utf-8-sig"`` reads plain UTF-8 and also UTF-8 files
            saved with a byte-order mark (as Excel does).

    Yields:
        One :class:`Member` per data row, in file order. Blank lines are skipped.

    Raises:
        FileNotFoundError: If ``source`` is a path that does not exist.
        MembersFormatError: If the header is missing a required column, a row
            has too few fields, or an ``id`` is not an integer. Rows before the
            faulty one have already been yielded.
    """
    if isinstance(source, (str, os.PathLike)):
        with open(source, newline="", encoding=encoding) as handle:
            yield from _parse(handle, delimiter)
    else:
        yield from _parse(source, delimiter)


def load_members(
    source: Source,
    *,
    delimiter: str = DEFAULT_DELIMITER,
    encoding: str = DEFAULT_ENCODING,
) -> list[Member]:
    """Read a whole members file into a list.

    Same arguments and errors as :func:`read_members`. Unlike it, either the
    whole file is valid and every member is returned, or an error is raised
    and nothing is returned.
    """
    return list(read_members(source, delimiter=delimiter, encoding=encoding))


def _parse(lines: Iterable[str], delimiter: str) -> Iterator[Member]:
    reader = csv.DictReader(lines, delimiter=delimiter)

    header = reader.fieldnames
    if not header:
        raise MembersFormatError("file is empty: expected a header row")

    header = [name.strip() for name in header]
    reader.fieldnames = header
    missing = [column for column in REQUIRED_COLUMNS if column not in header]
    if missing:
        hint = ""
        if len(header) == 1 and delimiter not in header[0]:
            hint = f" (is the delimiter really {delimiter!r}?)"
        raise MembersFormatError(
            f"missing column(s) {', '.join(missing)}; found {', '.join(header)}{hint}",
            line=1,
        )

    for row in reader:
        line = reader.line_num
        values = {column: row.get(column) for column in REQUIRED_COLUMNS}
        absent = [column for column, value in values.items() if value is None]
        if absent:
            raise MembersFormatError(
                f"row has too few fields (no value for {', '.join(absent)})", line=line
            )
        clean = {column: value.strip() for column, value in values.items()}  # type: ignore[union-attr]
        try:
            member_id = int(clean["id"])
        except ValueError:
            raise MembersFormatError(f"id {clean['id']!r} is not an integer", line=line) from None

        yield Member(
            id=member_id,
            first_name=clean["first_name"],
            last_name=clean["last_name"],
            email=clean["email"],
            gender=clean["gender"],
            ip_address=clean["ip_address"],
        )
