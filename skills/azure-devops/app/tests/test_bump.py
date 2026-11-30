"""Given tests for semverkit (don't edit). Your pipeline runs these on 2 Python versions."""

import pytest

from semverkit import bump, parse
from semverkit.cli import main


@pytest.mark.parametrize(
    ("version", "part", "expected"),
    [
        ("1.4.2", "patch", "1.4.3"),
        ("1.4.2", "minor", "1.5.0"),
        ("1.4.2", "major", "2.0.0"),
        ("0.9.9", "minor", "0.10.0"),
    ],
)
def test_bump(version, part, expected):
    assert bump(version, part) == expected


@pytest.mark.parametrize("bad", ["1.2", "01.2.3", "1.2.3-rc1", "v1.2.3", ""])
def test_parse_rejects(bad):
    with pytest.raises(ValueError):
        parse(bad)


def test_bump_rejects_unknown_part():
    with pytest.raises(ValueError):
        bump("1.0.0", "build")


def test_cli_prints_result(capsys):
    assert main(["bump", "2.7.9", "patch"]) == 0
    assert capsys.readouterr().out.strip() == "2.7.10"


def test_cli_bad_version_exits_1(capsys):
    assert main(["bump", "nope", "patch"]) == 1
    assert "not a MAJOR.MINOR.PATCH" in capsys.readouterr().err
