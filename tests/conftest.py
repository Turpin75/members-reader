from pathlib import Path

import pytest

EXAMPLE_FILE = Path(__file__).resolve().parent.parent / "examples" / "members.example.csv"


@pytest.fixture
def example_file() -> Path:
    return EXAMPLE_FILE


@pytest.fixture
def write_csv(tmp_path: Path):
    """Write text to a temporary CSV file and return its path."""

    def _write(content: str, encoding: str = "utf-8") -> Path:
        path = tmp_path / "members.csv"
        path.write_text(content, encoding=encoding, newline="")
        return path

    return _write
