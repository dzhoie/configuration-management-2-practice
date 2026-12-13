"""CLI приложения: разбор аргументов, валидация, вывод."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from .config import Config
from .fetcher import FetchError, get_dependencies
from .validation import (
    ValidationError,
    validate_depth,
    validate_filter,
    validate_package,
    validate_repo,
    validate_version,
)

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_FETCH_ERROR = 3


def build_parser() -> argparse.ArgumentParser:
    """Собрать парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="depviz",
        description="Визуализация графа зависимостей (этап 2).",
    )
    parser.add_argument("--package", required=False,
                        help="Имя анализируемого пакета")
    parser.add_argument("--repo", required=False,
                        help="URL репозитория или путь к файлу")
    parser.add_argument("--test-mode", action="store_true",
                        help="Режим работы с тестовым репозиторием")
    parser.add_argument("--version", required=False,
                        help="Версия пакета")
    parser.add_argument("--ascii-tree", action="store_true",
                        help="Вывод зависимостей ASCII-деревом")
    parser.add_argument("--max-depth", type=int, required=False,
                        help="Максимальная глубина анализа")
    parser.add_argument("--filter", dest="filter_substring",
                        required=False,
                        help="Подстрока для фильтрации пакетов")
    return parser


def parse_args(argv: Sequence[str]) -> Config:
    """Разобрать argv и получить валидированную конфигурацию."""
    parser = build_parser()
    ns = parser.parse_args(argv)
    config = Config(
        package=validate_package(ns.package),
        repo=validate_repo(ns.repo, ns.test_mode),
        test_mode=bool(ns.test_mode),
        version=validate_version(ns.version),
        ascii_tree=bool(ns.ascii_tree),
        max_depth=validate_depth(ns.max_depth),
        filter_substring=validate_filter(ns.filter_substring),
    )
    return config


def print_key_value(config: Config) -> None:
    """Напечатать параметры в формате ключ-значение."""
    for key, value in config.as_key_value().items():
        print(f"{key}={value}")


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входа CLI."""
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        config = parse_args(args)
    except ValidationError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_USAGE

    if not config.test_mode:
        try:
            deps = get_dependencies(
                config.repo, config.package, config.version
            )
            config.dependencies = deps
        except FetchError as exc:
            print(f"Ошибка получения данных: {exc}", file=sys.stderr)
            return EXIT_FETCH_ERROR

    print_key_value(config)
    if config.dependencies:
        print("dependencies:")
        for dep in config.dependencies:
            print(f"  - {dep}")

    return EXIT_OK
