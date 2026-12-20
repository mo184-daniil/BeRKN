"""Links in the .md files of the set: files, anchors, sections and rule numbers (the logic is in tests/check_links.py)."""

from __future__ import annotations

import os
import tempfile
import unittest

import check_links
from _helpers import ROOT

GOOD = """# Б

## Раздел один

## 1. Первый раздел

## Правила

1. Первое.
2. Второе.
"""
BAD = """Ссылки: [нет файла](missing.md), [нет якоря](b.md#нет-такого), [есть](b.md#раздел-один),
[правило 3](b.md#правила), [правило 2](b.md#правила), [b.md](b.md), раздел 5, [b.md](b.md), раздел 1.
В коде не проверяется: `[c](nope.md)`.

```
[d](nope.md)
```
"""


def write(root: str, rel: str, text: str) -> None:
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


class Links(unittest.TestCase):
    def test_repo_links(self):
        self.assertEqual(check_links.check(ROOT), [])

    def test_checker_catches_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "b.md", GOOD)
            write(tmp, "a.md", BAD)
            write(tmp, "knowledge/templates/README.md", "## Правила\n\n1. Одно.\n")
            write(tmp, "knowledge/templates/doc.md", "Вариант — по правилам 1 и 4.\n")
            write(tmp, "tests/fixtures/x/page.md", "[битая](nope.md)\n")  # test fixtures are not checked
            check_links.headings.cache_clear()
            problems = check_links.check(tmp)
        self.assertEqual(len(problems), 5, "\n".join(problems))
        text = "\n".join(problems)
        for part in ("a.md:1: нет файла missing.md", "нет заголовка #нет-такого", "нет пункта 3",
                     "в b.md нет раздела 5", "knowledge/templates/doc.md:1: «правилам 1 и 4»"):
            self.assertIn(part, text)

    def test_github_slug(self):
        self.assertEqual(check_links.slug("Р6 · Согласие на рекламные рассылки · важно"),
                         "р6--согласие-на-рекламные-рассылки--важно")
        self.assertEqual(check_links.slug("state.md"), "statemd")
        self.assertEqual(check_links.slug("Реклама — КоАП 14.3 и 14.33"), "реклама--коап-143-и-1433")
        self.assertEqual(check_links.slug("У1 · Нет открытых дампов, `.env`, `.git` · критично"),
                         "у1--нет-открытых-дампов-env-git--критично")


if __name__ == "__main__":
    unittest.main()
