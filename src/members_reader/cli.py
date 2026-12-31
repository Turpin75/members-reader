"""Command-line interface: ``members-reader`` (or ``python -m members_reader``)."""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys
from collections.abc import Sequence

from . import __version__
from .models import REQUIRED_COLUMNS
from .reader import DEFAULT_DELIMITER, DEFAULT_ENCODING, MembersFormatError, read_members

EXIT_OK = 0
EXIT_DATA_ERROR = 1  # missing file, malformed file
# argparse itself exits with 2 on invalid usage.


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="members-reader",
        description="Read a semicolon-separated members file and print its contents.",
        epilog="Exit status: 0 on success, 1 if the file is missing or malformed, "
        "2 on invalid arguments.",
    )
    parser.add_argument("file", help='path to the members file, or "-" to read standard input')
    parser.add_argument(
        "-f",
        "--format",
        choices=("names", "json", "csv"),
        default="names",
        help="output format: one full name per line (default), a JSON array, or CSV",
    )
    parser.add_argument(
        "-d",
        "--delimiter",
        default=DEFAULT_DELIMITER,
        help=f"field separator of the input file (default: {DEFAULT_DELIMITER!r})",
    )
    parser.add_argument(
        "--encoding",
        default=DEFAULT_ENCODING,
        help=f"text encoding of the input file (default: {DEFAULT_ENCODING})",
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return its exit status. ``argv`` defaults to ``sys.argv[1:]``."""
    args = build_parser().parse_args(argv)

    if args.file == "-":
        source = io.TextIOWrapper(sys.stdin.buffer, encoding=args.encoding, newline="")
    else:
        source = args.file

    try:
        members = read_members(source, delimiter=args.delimiter, encoding=args.encoding)
        if args.format == "names":
            for member in members:
                print(member.full_name)
        elif args.format == "json":
            json.dump([m.to_dict() for m in members], sys.stdout, ensure_ascii=False, indent=2)
            sys.stdout.write("\n")
        else:
            writer = csv.DictWriter(
                sys.stdout,
                fieldnames=REQUIRED_COLUMNS,
                delimiter=args.delimiter,
                lineterminator="\n",
            )
            writer.writeheader()
            for member in members:
                writer.writerow(member.to_dict())
    except FileNotFoundError:
        print(f"members-reader: no such file: {args.file}", file=sys.stderr)
        return EXIT_DATA_ERROR
    except MembersFormatError as error:
        print(f"members-reader: {args.file}: {error}", file=sys.stderr)
        return EXIT_DATA_ERROR
    except BrokenPipeError:
        # Output was piped into a command that stopped reading (e.g. `| head`).
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        return EXIT_OK
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
