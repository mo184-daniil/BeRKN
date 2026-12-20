"""Document templates (knowledge/templates/*.md) against the rules in knowledge/templates/README.md."""

from __future__ import annotations

import glob
import os
import re
import unittest

from _helpers import ROOT

TEMPLATES = os.path.join(ROOT, "knowledge", "templates")
README = os.path.join(TEMPLATES, "README.md")
# Rule 11: documents for visitors address them with «вы» or impersonally. The rest are for the owner, where «ты» is fine.
VISITOR_DOCS = {"privacy-policy.md", "consent-pd.md", "consent-ads.md", "terms-offer.md", "refund-rules.md",
                "recommendation-rules.md"}
OWNER_DOCS = {"leak-plan.md", "rkn-notice-fields.md"}

MARKER_RX = re.compile(r"\*\*\[ЕСЛИ [^\[\]\n]+\]\*\*")
ITEM_RX = re.compile(r"(?<![\w-])[А-ЯЁ]{1,2}\d{1,2}(?![\w-])")  # checklist item: З1, В3, Р7
STOP_RX = re.compile(r"НЕ ПУБЛИКОВАТЬ|НЕ ПОДАВАТЬ")
HEADING_RX = re.compile(r"^#{1,6} ", re.M)
CODE_RX = re.compile(r"`[^`\n]*`")


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def templates(with_readme: bool = False) -> dict[str, str]:
    out = {}
    for path in sorted(glob.glob(os.path.join(TEMPLATES, "*.md"))):
        name = os.path.basename(path)
        if with_readme or name != "README.md":
            out[name] = read(path)
    return out


def line_no(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def rule7_items() -> set[str]:
    """Items whose statements are given as variants (rule 7 of the README): «… report-*.md` (З1, З2, …)»."""
    m = re.search(r"report-\*\.md`\s*\(([^)]*)\)", read(README))
    if not m:
        raise AssertionError("в README шаблонов не нашёл список пунктов правила 7")
    return set(ITEM_RX.findall(m.group(1)))


def variants(text: str) -> list[tuple[int, str, str]]:
    """(position, marker, variant text): from a marker to the next marker or an empty line."""
    out = []
    marks = list(MARKER_RX.finditer(text))
    for n, m in enumerate(marks):
        end = marks[n + 1].start() if n + 1 < len(marks) else len(text)
        blank = re.search(r"\n[ \t]*\n", text[m.end():end])
        out.append((m.start(), m.group(0), text[m.end(): m.end() + blank.start() if blank else end]))
    return out


def section_of(text: str, pos: int) -> str:
    starts = [0] + [h.start() for h in HEADING_RX.finditer(text)] + [len(text)]
    for a, b in zip(starts, starts[1:]):
        if a <= pos < b:
            return text[a:b]
    return text


class Placeholders(unittest.TestCase):
    def test_no_nested_placeholders(self):
        """Rule 9: there is no other {{…}} inside {{…}}; every {{ is closed."""
        for name, text in templates(with_readme=True).items():
            depth, opened = 0, 0
            for m in re.finditer(r"\{\{|\}\}", text):
                if m.group(0) == "{{":
                    depth += 1
                    self.assertEqual(depth, 1, f"{name}:{line_no(text, m.start())}: {{{{ внутри {{{{…}}}}")
                    opened = m.start()
                else:
                    self.assertEqual(depth, 1, f"{name}:{line_no(text, m.start())}: }}}} без {{{{")
                    depth -= 1
            self.assertEqual(depth, 0, f"{name}:{line_no(text, opened)}: {{{{ не закрыта")


class Variants(unittest.TestCase):
    def test_markers_are_closed(self):
        """Each marker **[ЕСЛИ …]** sits entirely on one line."""
        for name, text in templates(with_readme=True).items():
            for m in re.finditer(r"\[ЕСЛИ", text):
                ok = any(v.start() <= m.start() < v.end() and v.start() == m.start() - 2
                         for v in MARKER_RX.finditer(text))
                self.assertTrue(ok, f"{name}:{line_no(text, m.start())}: пометка не в виде **[ЕСЛИ …]**")

    def test_items_are_from_rule_7(self):
        """Markers refer only to items from rule 7 of the README; the variant is chosen by them."""
        allowed = rule7_items()
        self.assertTrue({"З1", "В1", "Р7"} <= allowed, allowed)
        for name, text in templates().items():
            for pos, mark, _ in variants(CODE_RX.sub(lambda c: " " * len(c.group(0)), text)):
                extra = set(ITEM_RX.findall(mark)) - allowed
                self.assertFalse(extra, f"{name}:{line_no(text, pos)}: {mark} — пунктов {extra} нет в правиле 7")

    def test_bad_variant_says_do_not_publish(self):
        """Rule 7: a variant «✗ или «?»» carries «НЕ ПУБЛИКОВАТЬ» (in the РКН notification — «НЕ ПОДАВАТЬ»)."""
        for name, text in templates().items():
            for pos, mark, body in variants(text):
                if "✗" not in mark:
                    continue
                where = f"{name}:{line_no(text, pos)}: {mark}"
                self.assertIn("«?»", mark, f"{where} — правило 7: вариант для «✗ или «?»»")
                self.assertRegex(body, STOP_RX, f"{where} — нет «НЕ ПУБЛИКОВАТЬ»")

    def test_good_variant_has_stop_variant(self):
        """A variant «✓» does not stand alone: the same section has a variant with «НЕ ПУБЛИКОВАТЬ» for the other cases."""
        count = 0
        for name, text in templates().items():
            for pos, mark, _ in variants(text):
                if "✓" not in mark or not ITEM_RX.search(mark):
                    continue
                count += 1
                stops = [b for p, m, b in variants(section_of(text, pos)) if STOP_RX.search(b)]
                self.assertTrue(stops, f"{name}:{line_no(text, pos)}: {mark} — нет варианта с «НЕ ПУБЛИКОВАТЬ»")
        self.assertGreaterEqual(count, 5)  # the check is not empty: the templates do have variants


# Addressing with «ты»: pronouns, verbs ending in -ешь/-ишь and imperative forms that occur in the set.
TY_PRONOUN_RX = re.compile(r"\b(?:ты|тебя|тебе|тобой|твой|твоя|твоё|твое|твои|твоего|твоей|твоему|твоим|твоих|твою"
                           r"|твоими)\b", re.I)
TY_VERB_RX = re.compile(r"\b[а-яё]{2,}(?:ешь|ёшь|ишь)(?:ся)?\b", re.I)
TY_VERB_OK = {"лишь", "мышь", "тишь"}
TY_IMPERATIVE_RX = re.compile(
    r"\b(?:проверь|открой|удали|убери|напиши|покажи|реши|согласуй|сверь|впиши|подай|оставь|добавь|сделай|выбери"
    r"|нажми|заполни|пришли|запусти|отметь|укажи|замени|спроси|посмотри|смотри|держи|распечатай|записывай|ответь"
    r"|вставь|сохрани|перенеси|поставь|подпиши|исправь|отправь|зайди|скачай|включи|выключи|отключи|звони|пиши)\b",
    re.I)


def visitor_text(text: str) -> str:
    """Text for a visitor: without hints to the owner (rule 11) — <!-- … -->, «>» callouts, {{…}}, [спорно],
    **[ЕСЛИ …]** markers and «НЕ ПУБЛИКОВАТЬ» variants (they do not reach the site). Line lengths are kept."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))  # noqa: E731
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    text = re.sub(r"\{\{.*?\}\}", blank, text, flags=re.S)
    text = re.sub(r"^>.*$", blank, text, flags=re.M)
    text = re.sub(r"\[(?:спорно|не проверено|оценка)[^\]]*\]", blank, text)
    for pos, mark, body in reversed(variants(text)):
        if STOP_RX.search(body):
            end = pos + len(mark) + len(body)
            text = text[:pos] + re.sub(r"[^\n]", " ", text[pos:end]) + text[end:]
    return MARKER_RX.sub(blank, text)


class Tone(unittest.TestCase):
    def test_every_template_classified(self):
        self.assertEqual(set(templates()), VISITOR_DOCS | OWNER_DOCS,
                         "новый шаблон — впиши его в VISITOR_DOCS (для посетителей) или OWNER_DOCS (для владельца)")

    def test_visitor_docs_not_on_ty(self):
        """Rule 11: the reader is addressed with «вы» or impersonally; hints to the owner stay with «ты»."""
        for name in sorted(VISITOR_DOCS):
            raw = read(os.path.join(TEMPLATES, name))
            text = visitor_text(raw)
            for rx in (TY_PRONOUN_RX, TY_VERB_RX, TY_IMPERATIVE_RX):
                for m in rx.finditer(text):
                    if rx is TY_VERB_RX and m.group(0).lower() in TY_VERB_OK:
                        continue
                    line = raw.splitlines()[line_no(text, m.start()) - 1].strip()
                    self.fail(f"{name}:{line_no(text, m.start())}: «{m.group(0)}» — на «ты» к посетителю: {line}")

    def test_owner_hints_are_skipped(self):
        """The filter itself: «ты» in hints and a callout is not a finding, in the document text it is."""
        sample = ("> Черновик. Покажи юристу.\n<!-- rkn-docs: нет бота — убери строку -->\n"
                  "Текст {{проверь сам}} [спорно — реши с юристом].\n")
        self.assertIsNone(TY_IMPERATIVE_RX.search(visitor_text(sample)))
        self.assertIsNotNone(TY_PRONOUN_RX.search(visitor_text("Мы сохраним твои данные.")))
        self.assertIsNotNone(TY_VERB_RX.search(visitor_text("Ты можешь отказаться.")))


if __name__ == "__main__":
    unittest.main()
