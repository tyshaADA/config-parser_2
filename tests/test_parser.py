"""Модульные тесты для проверки всех конструкций языка варианта №2."""

from pathlib import Path
import pytest
import yaml

from src.cli import EXIT_ERROR, EXIT_SUCCESS, main
from src.parser import ConfigSyntaxError, transpile_to_yaml

EXPECTED_COMMENT_VAL = 16
EXPECTED_HEX = 255
EXPECTED_SUM = 15
EXPECTED_LEN = 3


def test_hex_numbers() -> None:
    """Проверяет разбор шестнадцатеричных чисел."""
    data = yaml.safe_load(transpile_to_yaml("0xFF"))
    assert data == EXPECTED_HEX


def test_comments_ignored() -> None:
    """Проверяет игнорирование однострочных и многострочных комментариев."""
    src = """
    -- Однострочный комментарий
    (comment
        Многострочный
        комментарий
    )
    0x10
    """
    assert yaml.safe_load(transpile_to_yaml(src)) == EXPECTED_COMMENT_VAL


def test_nested_arrays() -> None:
    """Проверяет вложенные массивы."""
    src = "{ 0x1. { 0x2. 0x3 }. 0x4 }"
    assert yaml.safe_load(transpile_to_yaml(src)) == [1, [2, 3], 4]


def test_constants_and_postfix_add() -> None:
    """Проверяет объявление констант и постфиксное сложение."""
    src = """
    def base := 0x0A;
    ?[base 0x05 +]
    """
    assert yaml.safe_load(transpile_to_yaml(src)) == EXPECTED_SUM


def test_postfix_sort_and_len() -> None:
    """Проверяет функции sort() и len() в постфиксных выражениях."""
    src = """
    def raw_arr := { 0x30. 0x10. 0x20 };
    { ?[raw_arr sort()]. ?[raw_arr len()] }
    """
    result = yaml.safe_load(transpile_to_yaml(src))
    assert result == [[16, 32, 48], EXPECTED_LEN]


def test_syntax_error_raised() -> None:
    """Проверяет выброс исключения при синтаксической ошибке."""
    with pytest.raises(ConfigSyntaxError):
        transpile_to_yaml("def 123invalid := 0x1;")


def test_unknown_constant_error() -> None:
    """Проверяет ошибку обращения к необъявленной константе."""
    with pytest.raises(ConfigSyntaxError):
        transpile_to_yaml("?[missing_var]")


def test_cli_execution(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """Проверяет работу интерфейса командной строки."""
    cfg_file = tmp_path / "test.cfg"
    cfg_file.write_text("0x0A", encoding="utf-8")
    code = main(["-i", str(cfg_file)])
    captured = capsys.readouterr()
    assert code == EXIT_SUCCESS
    assert "10" in captured.out


def test_cli_missing_file() -> None:
    """Проверяет код возврата при отсутствии входного файла."""
    assert main(["-i", "non_existent_file.cfg"]) == EXIT_ERROR