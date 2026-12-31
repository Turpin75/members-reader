import io
import json
import os
import subprocess
import sys

import pytest

from members_reader import __version__
from members_reader.cli import main


def test_names_is_default_format(example_file, capsys):
    assert main([str(example_file)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "Ada Martin"
    assert len(lines) == 5


def test_json_format(example_file, capsys):
    assert main([str(example_file), "--format", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data[2] == {
        "id": 3,
        "first_name": "Chloé",
        "last_name": "Dubois",
        "email": "chloe.dubois@example.net",
        "gender": "Female",
        "ip_address": "2001:db8::1",
    }


def test_csv_format_round_trips(example_file, capsys):
    assert main([str(example_file), "-f", "csv"]) == 0
    assert capsys.readouterr().out == example_file.read_text(encoding="utf-8")


def test_reads_stdin(example_file, capsys, monkeypatch):
    stdin = io.TextIOWrapper(io.BytesIO(example_file.read_bytes()))
    monkeypatch.setattr(sys, "stdin", stdin)
    assert main(["-"]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "Emma Nguyen"


def test_missing_file_exits_1(tmp_path, capsys):
    assert main([str(tmp_path / "nope.csv")]) == 1
    assert "no such file" in capsys.readouterr().err


def test_malformed_file_exits_1(example_file, capsys):
    assert main([str(example_file), "--delimiter", ","]) == 1
    assert "missing column" in capsys.readouterr().err


def test_bad_arguments_exit_2(capsys):
    with pytest.raises(SystemExit) as info:
        main(["--format", "xml", "file.csv"])
    assert info.value.code == 2


def test_version(capsys):
    with pytest.raises(SystemExit):
        main(["--version"])
    assert __version__ in capsys.readouterr().out


def test_python_dash_m(example_file):
    result = subprocess.run(
        [sys.executable, "-m", "members_reader", str(example_file)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        check=True,
    )
    assert result.stdout.splitlines()[0] == "Ada Martin"
