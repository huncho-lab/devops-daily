import pytest

from cli.main import main


def test_count_words(capsys):
    assert main(["count", "a", "b", "c"]) == 0
    assert capsys.readouterr().out.strip() == "3"


def test_count_zero(capsys):
    assert main(["count"]) == 0
    assert capsys.readouterr().out.strip() == "0"


def test_no_command_exits_2():
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2
