# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2026-12-30

### Added

- `read_members()` (streaming) and `load_members()` (list) to parse semicolon-separated members files.
- `Member` immutable dataclass with `full_name`, `ip` and `to_dict()`.
- `MembersFormatError` with line numbers for malformed files.
- `members-reader` command-line tool with `names`, `json` and `csv` output formats and stdin support.
- Type hints and `py.typed` marker.

[Unreleased]: https://github.com/Turpin75/members-reader/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Turpin75/members-reader/releases/tag/v1.0.0
