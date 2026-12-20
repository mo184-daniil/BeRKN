#!/usr/bin/env python3
"""Ссылки в .md набора BeRKN: файлы, якоря и номера разделов и правил. Только стандартная библиотека.

Проверяет:
- относительные ссылки [текст](путь) — файл или папка существует;
- якоря [текст](файл.md#якорь) и [текст](#якорь) — в файле есть такой заголовок (якорь — как у GitHub: строчные,
  без знаков препинания, пробелы → «-»; повтор заголовка — «-1», «-2»);
- «[файл.md](…), раздел N» — в файле есть заголовок «## N.» (или «### N.»);
- «правило N» / «правила 7 и 8»: в ссылке [правило 8](README.md#правила) — пункт «8.» в списке под этим заголовком;
  без ссылки в шаблонах документов и рядом со словами «README шаблонов» — пункт в «## Правила»
  knowledge/templates/README.md.

Ссылки внутри `кода` и блоков ``` не проверяются. Папки с точкой и tests/fixtures пропускаются.
Запуск: python tests/check_links.py [папка]  (по умолчанию — корень набора). Код выхода 1 — есть ошибки.
"""

from __future__ import annotations

import functools
import os
import re
import sys

LINK_RX = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
SECTION_REF_RX = re.compile(r"\]\(([^)\s]+\.md)(?:#[^)\s]*)?\)\s*,\s*(?:раздел(?:ы)?|sections?)\s+(\d[\d.]*(?:\s*(?:,|и|and|–)\s*\d[\d.]*)*)")
RULE_REF_RX = re.compile(r"(?:правил(?:ам|ами|ах|[оаеу])?|\b[Rr]ules?)\s+(\d+(?:\s*(?:,|и|and|–)\s*\d+)*)")
HEADING_RX = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
EXTERNAL = ("http://", "https://", "mailto:", "tel:", "ftp://")
SKIP_DIRS = {os.path.join("tests", "fixtures")}
TEMPLATES_README = os.path.join("knowledge", "templates", "README.md")


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def strip_code(text: str) -> str:
    """Блоки ``` и `код` заменяются пробелами той же длины: номера строк не сдвигаются."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))  # noqa: E731
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", blank, text, flags=re.M | re.S)
    return re.sub(r"`[^`\n]*`", blank, text)


def slug(heading: str) -> str:
    """Якорь заголовка, как его делает GitHub."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)  # [текст](ссылка) → текст
    text = re.sub(r"<[^>]+>", "", text).replace("`", "").replace("*", "")
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


@functools.lru_cache(maxsize=None)
def headings(path: str) -> tuple[tuple[int, str, int], ...]:
    """(уровень, якорь, номер строки) всех заголовков файла, с «-1», «-2» у повторов."""
    out, seen = [], {}
    in_fence = False
    for n, line in enumerate(read(path).splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        m = None if in_fence else HEADING_RX.match(line)
        if m:
            base = slug(m.group(2))
            k = seen.get(base, 0)
            seen[base] = k + 1
            out.append((len(m.group(1)), base if k == 0 else f"{base}-{k}", n))
    return tuple(out)


def anchors(path: str) -> set[str]:
    found = {a for _, a, _ in headings(path)}
    found |= set(re.findall(r"<a\s+(?:name|id)\s*=\s*['\"]([^'\"]+)['\"]", read(path)))
    return found


def numbered_items(path: str, anchor: str | None) -> set[str]:
    """Номера пунктов списка «1.», «2.» … под заголовком-якорем (до следующего заголовка того же уровня или выше)."""
    lines = read(path).splitlines()
    heads = headings(path)
    start, end = 0, len(lines)
    if anchor:
        hit = next(((lvl, n) for lvl, a, n in heads if a == anchor), None)
        if hit is None:
            return set()
        start = hit[1]
        end = next((n - 1 for lvl, a, n in heads if n > hit[1] and lvl <= hit[0]), len(lines))
    return set(re.findall(r"^\s*(\d+)\.\s", "\n".join(lines[start:end]), re.M))


def numbers(spec: str) -> list[str]:
    """«7 и 8», «5, 6, 14», «1–4» → номера."""
    out = []
    for a, b in re.findall(r"(\d+)(?:\s*–\s*(\d+))?", spec):
        out += [str(x) for x in range(int(a), int(b) + 1)] if b else [a]
    return out


def md_files(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d != "__pycache__"
                             and os.path.normpath(os.path.join(rel, d)) not in SKIP_DIRS)
        for name in sorted(filenames):
            if name.endswith(".md"):
                yield os.path.join(dirpath, name)


def check(root: str) -> list[str]:
    """Список ошибок «файл:строка: что не так»; пустой — всё в порядке."""
    root = os.path.abspath(root)
    rules_readme = os.path.join(root, TEMPLATES_README)
    problems: list[str] = []
    for path in md_files(root):
        rel = os.path.relpath(path, root).replace("\\", "/")
        base = os.path.dirname(path)
        in_templates = rel.startswith("knowledge/templates/")
        for n, line in enumerate(strip_code(read(path)).splitlines(), 1):
            where = f"{rel}:{n}"
            linked_rules = []
            for m in LINK_RX.finditer(line):
                label, target = m.groups()
                if target.startswith(EXTERNAL) or target.startswith("<"):
                    continue
                file_part, _, anchor = target.partition("#")
                full = os.path.normpath(os.path.join(base, file_part)) if file_part else path
                if not os.path.exists(full):
                    problems.append(f"{where}: нет файла {target}")
                    continue
                if anchor and full.endswith(".md"):
                    if anchor.lower() not in anchors(full):
                        problems.append(f"{where}: в {os.path.relpath(full, root)} нет заголовка #{anchor}")
                        continue
                rm = RULE_REF_RX.search(label)
                if rm and full.endswith(".md"):
                    linked_rules.append(rm.span())
                    have = numbered_items(full, anchor.lower() or None)
                    for num in numbers(rm.group(1)):
                        if num not in have:
                            problems.append(f"{where}: [{label}] — в {os.path.relpath(full, root)}"
                                            f"{'#' + anchor if anchor else ''} нет пункта {num}")
            for m in SECTION_REF_RX.finditer(line):
                full = os.path.normpath(os.path.join(base, m.group(1)))
                if not os.path.exists(full):
                    continue  # о несуществующем файле уже сказано выше
                text = read(full)
                for num in re.findall(r"\d+(?:\.\d+)*", m.group(2)):
                    if not re.search(rf"^#{{2,4}}\s+{re.escape(num)}[.\s]", text, re.M):
                        problems.append(f"{where}: в {m.group(1)} нет раздела {num}")
            # «правила 7 и 8» без ссылки — о правилах шаблонов (в самих шаблонах или рядом с «README шаблонов»)
            if (in_templates or "README шаблонов" in line or "templates README" in line) and os.path.exists(rules_readme):
                no_links = LINK_RX.sub(lambda x: " " * len(x.group(0)), line)
                have = numbered_items(rules_readme, "правила") or numbered_items(rules_readme, "rules")
                for m in RULE_REF_RX.finditer(no_links):
                    for num in numbers(m.group(1)):
                        if num not in have:
                            problems.append(f"{where}: «{m.group(0)}» — в {TEMPLATES_README} нет правила {num}")
    return problems


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:  # noqa: BLE001
            pass
    args = sys.argv[1:] if argv is None else argv
    root = args[0] if args else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    problems = check(root)
    for p in problems:
        print(p)
    print(f"ошибок в ссылках: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
