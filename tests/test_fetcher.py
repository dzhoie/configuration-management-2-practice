"""Тесты модуля fetcher."""

import io
import tarfile
import unittest

from src.depviz.fetcher import FetchError, parse_apkindex


def _make_apkindex(content: str) -> bytes:
    """Создать tar.gz с указанным содержимым APKINDEX в памяти."""
    raw = content.encode("utf-8")
    tar_buf = io.BytesIO()
    with tarfile.open(fileobj=tar_buf, mode="w:gz") as tar:
        info = tarfile.TarInfo(name="APKINDEX")
        info.size = len(raw)
        tar.addfile(info, io.BytesIO(raw))
    return tar_buf.getvalue()


class ParseApkIndexTests(unittest.TestCase):
    """Проверки parse_apkindex."""

    def test_single_package(self) -> None:
        """Пакет с зависимостями парсится корректно."""
        data = _make_apkindex(
            "P:foo\nV:1.0.0\nD:bar baz\n\n"
        )
        packages = parse_apkindex(data)
        self.assertIn("foo", packages)
        self.assertEqual(packages["foo"]["deps"], ["bar", "baz"])

    def test_package_without_deps(self) -> None:
        """Пакет без зависимостей даёт пустой список."""
        data = _make_apkindex("P:foo\nV:1.0.0\n\n")
        packages = parse_apkindex(data)
        self.assertEqual(packages["foo"]["deps"], [])

    def test_missing_index_file(self) -> None:
        """Архив без APKINDEX вызывает FetchError."""
        tar_buf = io.BytesIO()
        with tarfile.open(fileobj=tar_buf, mode="w:gz") as tar:
            info = tarfile.TarInfo(name="other.txt")
            info.size = 0
            tar.addfile(info, io.BytesIO(b""))
        with self.assertRaises(FetchError):
            parse_apkindex(tar_buf.getvalue())
