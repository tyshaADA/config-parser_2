"""Интерфейс командной строки для транслятора конфигурации."""

import argparse
from pathlib import Path
import sys

from src.parser import ConfigSyntaxError, transpile_to_yaml


EXIT_SUCCESS = 0
EXIT_ERROR = 1


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в YAML."
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=Path,
        help="Путь к входному файлу конфигурации.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения."""
    args = parse_args(argv)
    if not args.input.is_file():
        print(f"Ошибка: файл '{args.input}' не найден.", file=sys.stderr)
        return EXIT_ERROR
    try:
        source_text = args.input.read_text(encoding="utf-8")
        yaml_output = transpile_to_yaml(source_text)
        sys.stdout.write(yaml_output)
        return EXIT_SUCCESS
    except ConfigSyntaxError as exc:
        print(f"Ошибка трансляции: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())