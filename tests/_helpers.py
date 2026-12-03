"""Общее для тестов BeRKN: пути, запуск rkn_scan.py и разбор его Markdown-вывода (--out)."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass

sys.dont_write_bytecode = True  # не оставлять scripts/__pycache__ в репозитории
for _stream in (sys.stdout, sys.stderr):  # кириллица в выводе unittest — UTF-8, как у самого скрипта
    try:
        _stream.reconfigure(encoding="utf-8", errors="backslashreplace")  # type: ignore[attr-defined]
    except Exception:  # noqa: BLE001
        pass

TESTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TESTS)
SCRIPT = os.path.join(ROOT, "scripts", "rkn_scan.py")
FIXTURES = os.path.join(TESTS, "fixtures")

if os.path.join(ROOT, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))

import rkn_scan  # noqa: E402  (после sys.path)

MARK = rkn_scan.KIND_MARK  # bad → ✗, review → !, info → i


@dataclass(frozen=True)
class Finding:
    id: str
    mark: str
    title: str
    where: str
    snippet: str


@dataclass
class Scan:
    md: str
    findings: list[Finding]
    summary: dict[tuple[str, str, str], int]  # (ID, знак, что) → мест, из таблицы «Сводка»
    stdout: str
    stderr: str
    code: int

    def find(self, fid: str | None = None, mark: str | None = None, title: str | None = None,
             where: str | None = None) -> list[Finding]:
        """Находки по ID, знаку, части заголовка и началу «где» (файл или адрес)."""
        return [f for f in self.findings
                if (fid is None or f.id == fid) and (mark is None or f.mark == mark)
                and (title is None or title in f.title) and (where is None or f.where.startswith(where))]

    def wheres(self, **kw) -> set[str]:
        return {f.where for f in self.find(**kw)}


SECTION_RX = re.compile(r"^### (\S+) ([✗!i]) (.+)$")
ITEM_RX = re.compile(r"^- `([^`]*)`(?: — `(.*)`)?$")
SUMMARY_RX = re.compile(r"^\| (\S+) \| ([✗!i]) \| (.+) \| (\d+) \|$")


def parse_md(md: str) -> tuple[list[Finding], dict[tuple[str, str, str], int]]:
    findings: list[Finding] = []
    summary: dict[tuple[str, str, str], int] = {}
    cur = None
    for line in md.splitlines():
        m = SUMMARY_RX.match(line)
        if m:
            summary[(m.group(1), m.group(2), m.group(3))] = int(m.group(4))
            continue
        m = SECTION_RX.match(line)
        if m:
            cur = m.groups()
            continue
        if line.startswith("## "):
            cur = None
            continue
        m = ITEM_RX.match(line)
        if cur and m:
            findings.append(Finding(cur[0], cur[1], cur[2], m.group(1), m.group(2) or ""))
    return findings, summary


def run_cli(*args: str, timeout: int = 120) -> Scan:
    """rkn_scan.py отдельным процессом, результат — из файла --out (Markdown)."""
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "scan.md")
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        proc = subprocess.run([sys.executable, SCRIPT, *args, "--out", out], capture_output=True, encoding="utf-8",
                              errors="replace", timeout=timeout, env=env)
        md = ""
        if os.path.exists(out):
            with open(out, encoding="utf-8") as fh:
                md = fh.read()
    findings, summary = parse_md(md)
    return Scan(md, findings, summary, proc.stdout, proc.stderr, proc.returncode)


def scan_fixture(name: str, *args: str) -> Scan:
    scan = run_cli(os.path.join(FIXTURES, name), *args)
    if scan.code != 0 or not scan.md:
        raise AssertionError(f"rkn_scan.py на {name}: код {scan.code}\n{scan.stderr}")
    return scan


def line_of(fixture: str, rel: str, needle: str) -> str:
    """«файл:строка» первой строки файла заготовки, где есть needle — чтобы не держать номера строк в тестах."""
    with open(os.path.join(FIXTURES, fixture, *rel.split("/")), encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if needle in line:
                return f"{rel}:{n}"
    raise AssertionError(f"нет «{needle}» в {fixture}/{rel}")
