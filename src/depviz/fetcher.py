"""Модуль получения данных о зависимостях из репозитория Alpine."""

from __future__ import annotations

import io
import tarfile
import urllib.request
from typing import Dict, List, Optional, Tuple


class FetchError(Exception):
    """Ошибка при получении или парсинге данных."""


def download_apkindex(url: str) -> bytes:
    """Скачать файл APKINDEX.tar.gz по указанному URL."""
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.read()
    except Exception as exc:
        raise FetchError(f"Не удалось скачать {url}: {exc}") from exc


def parse_apkindex(data: bytes) -> Dict[str, Dict[str, List[str]]]:
    """Распарсить APKINDEX.tar.gz и вернуть словарь пакетов."""
    packages: Dict[str, Dict[str, List[str]]] = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            index_file = tar.extractfile("APKINDEX")
            if index_file is None:
                raise FetchError("В архиве нет файла APKINDEX")
            content = index_file.read().decode("utf-8")
    except FetchError:
        raise
    except Exception as exc:
        raise FetchError(f"Ошибка чтения архива: {exc}") from exc

    blocks = content.split("\n\n")
    for block in blocks:
        if not block.strip():
            continue
        fields = {}
        for line in block.split("\n"):
            if len(line) > 2 and line[1] == ":":
                fields[line[0]] = line[2:]
        
        name = fields.get("P")
        if name:
            deps_raw = fields.get("D", "")
            deps = deps_raw.split() if deps_raw else []
            packages[name] = {
                "name": [name],
                "version": [fields.get("V", "")],
                "deps": deps,
            }

    return packages


def _add_package(
    packages: Dict[str, Dict[str, List[str]]],
    fields: Dict[str, str],
) -> None:
    """Добавить один пакет из полей APKINDEX."""
    name = fields.get("P")
    if not name:
        return
    deps_raw = fields.get("D", "")
    deps = deps_raw.split() if deps_raw else []
    packages[name] = {
        "name": [name],
        "version": [fields.get("V", "")],
        "deps": deps,
    }


def get_dependencies(
    index_url: str,
    package_name: str,
    package_version: str,
) -> List[str]:
    """Получить прямые зависимости для пакета указанной версии."""
    data = download_apkindex(index_url)
    packages = parse_apkindex(data)

    if package_name not in packages:
        raise FetchError(f"Пакет '{package_name}' не найден в репозитории")

    pkg = packages[package_name]
    if pkg["version"] and pkg["version"][0] != package_version:
        raise FetchError(
            f"Версия {package_version} не найдена, "
            f"доступна {pkg['version'][0]}"
        )

    return pkg["deps"]
