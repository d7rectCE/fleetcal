"""Offline documentation checks, including Cyrillic paths and heading anchors."""

import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("check_docs", Path(__file__).parents[1] / "tools" / "check_docs.py")
check_docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_docs)


def test_cyrillic_spaces_and_duplicate_anchors(tmp_path):
    target = tmp_path / "Текст с пробелом.md"
    target.write_text("# Пример\n## Повтор\n## Повтор\n", encoding="utf-8")
    source = tmp_path / "README.md"
    source.write_text("[a](Текст%20с%20пробелом.md#повтор-1)\n[b](https://example.com/no-http)", encoding="utf-8")
    assert check_docs.check_file(source) == (1, [])


def test_missing_target_and_anchor_and_fenced_examples(tmp_path):
    source = tmp_path / "README.md"
    source.write_text("# Тест\n[x](missing.md)\n[y](#нет)\n```python\n[z](not-a-link.md)\n```", encoding="utf-8")
    count, errors = check_docs.check_file(source)
    assert count == 2
    assert len(errors) == 2


def test_explicit_html_anchor(tmp_path):
    source = tmp_path / "README.md"
    source.write_text('<a id="stable-anchor"></a>\n[a](#stable-anchor)', encoding="utf-8")
    assert check_docs.check_file(source) == (1, [])
