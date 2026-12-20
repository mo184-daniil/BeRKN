"""rkn_scan.py on code: small fixture projects in tests/fixtures/, run as a separate process, the --out file is checked."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

from _helpers import FIXTURES, SCRIPT, line_of, run_cli, scan_fixture

FOREIGN_LOGIN = "Вход через иностранный сервис"
HIDDEN = "кнопка в разметке, но спрятана"
GATED = "но сервер выбирает способы входа по домену или стране"


class Counters(unittest.TestCase):
    """Metrica and GA; «function Ym(» is not a counter; «7. Файлы cookie» in the policy is not a banner."""

    @classmethod
    def setUpClass(cls):
        cls.s = scan_fixture("counters")

    def test_metrika_is_review(self):
        self.assertEqual(self.s.wheres(fid="Р7", mark="!", title="Российский счётчик"),
                         {line_of("counters", "index.html", "mc.yandex.ru"),
                          line_of("counters", "index.html", "ym(12345678")})

    def test_bundle_function_Ym_is_not_counter(self):
        self.assertEqual(self.s.find(where="static/bundle.js"), [])

    def test_google_analytics_is_bad(self):
        where = self.s.wheres(fid="З6", mark="✗")
        self.assertIn(line_of("counters", "index.html", "googletagmanager.com"), where)
        self.assertIn(line_of("counters", "index.html", "gtag('config'"), where)
        self.assertIn(("З6", "✗", "Зарубежный счётчик или пиксель (Google Analytics, Meta и т. п.)"), self.s.summary)

    def test_cookie_banner_only_on_real_banner(self):
        self.assertEqual(self.s.wheres(fid="Р7", mark="i", title="Баннер cookie"),
                         {line_of("counters", "index.html", "cookie-note")})
        self.assertEqual(self.s.find(where="public/privacy.html"), [])  # «7. Файлы cookie» in the policy text

    def test_doc_page_counted(self):
        self.assertIn("Страницы документов (файлы страниц и маршруты): 1 (public/privacy.html)", self.s.md)
        self.assertEqual(self.s.find(fid="Р2"), [])  # the link /privacy.html leads to an existing page


class Forms(unittest.TestCase):
    """A request form without a checkbox is «!»; with a checkbox, password login and search are not findings."""

    @classmethod
    def setUpClass(cls):
        cls.s = scan_fixture("forms")

    def test_forms_without_consent(self):
        self.assertEqual(self.s.wheres(fid="Р5", mark="!", title="галочки согласия рядом нет"),
                         {line_of("forms", "contact.html", 'name="name"'),
                          line_of("forms", "components/LeadBox.jsx", 'name="phone"')})

    def test_consent_login_and_search_are_not_findings(self):
        for rel in ("signup.html", "account.html", "search.html", "components/LoginBox.jsx"):
            with self.subTest(rel=rel):
                self.assertEqual(self.s.find(where=rel), [])

    def test_prechecked_box(self):
        self.assertEqual(self.s.wheres(fid="Р5", title="Галочка, отмеченная заранее"),
                         {line_of("forms", "subscribe.html", 'name="ads" checked')})
        self.assertEqual(self.s.find(where="subscribe.html", title="галочки согласия рядом нет"), [])


class Login(unittest.TestCase):
    """A visible Google/Telegram button is ✗; a hidden one (class="hide", hidden, display:none) is «!»."""

    @classmethod
    def setUpClass(cls):
        cls.s = scan_fixture("login")

    def test_visible_buttons_are_bad(self):
        self.assertEqual(self.s.wheres(fid="В1", mark="✗"),
                         {line_of("login", "public/index.html", "/auth/google"),
                          line_of("login", "public/mixed.html", "?v=2")})  # the line also has a visible button
        self.assertEqual(self.s.wheres(fid="В3", mark="✗"),
                         {line_of("login", "public/index.html", "telegram-widget.js")})

    def test_hidden_buttons_are_review(self):
        self.assertEqual(self.s.wheres(fid="В1", mark="!", title=HIDDEN),
                         {line_of("login", "public/hidden.html", 'class="btn hide"'),
                          line_of("login", "public/hidden.html", "display:none")})
        self.assertEqual(self.s.wheres(fid="В3", mark="!", title=HIDDEN),
                         {line_of("login", "public/hidden.html", "telegram-widget.js")})
        self.assertEqual(self.s.find(mark="✗", where="public/hidden.html"), [])


class Gates(unittest.TestCase):
    """A domain condition on login lowers only the login; a condition on the database does not touch login or crypto."""

    def test_login_gate_downgrades_only_login(self):
        s = scan_fixture("gates")
        self.assertEqual(s.find(fid="В1", mark="✗"), [])
        self.assertEqual(s.wheres(fid="В1", mark="!", title=GATED),
                         {line_of("gates", "server/auth.ts", "import GoogleProvider"),
                          line_of("gates", "server/auth.ts", "list.push(GoogleProvider")})
        self.assertIn(line_of("gates", "server/auth.ts", 'endsWith(".ru")'),
                      s.wheres(fid="В1", mark="i", title="Условия по домену или стране у входа"))
        self.assertEqual(s.wheres(fid="З1", mark="i", title="Условия по региону у базы"),
                         {line_of("gates", "server/db.ts", 'country === "ru"')})
        self.assertEqual(s.wheres(fid="О6", mark="✗"), {line_of("gates", "server/crypto.ts", "nowpayments")})
        self.assertIn("не у оплаты", s.md)  # why crypto stayed ✗

    def test_db_gate_elsewhere_keeps_login_bad(self):
        s = scan_fixture("gate_db_only")
        self.assertEqual(s.wheres(fid="В1", mark="✗"), {line_of("gate_db_only", "oauth.py", "social_core")})
        self.assertEqual(s.find(fid="В1", mark="!"), [])
        self.assertIn("но не у входа", s.md)
        self.assertEqual(s.wheres(fid="З1", mark="i"), {line_of("gate_db_only", "db.py", 'region == "ru"')})

    def test_gate_near_in_same_file(self):
        s = scan_fixture("gate_near")  # what the condition is about cannot be told from neighbouring lines, but it is within 30 lines of the button
        self.assertEqual(s.find(fid="В1", mark="✗"), [])
        self.assertEqual(s.wheres(fid="В1", mark="!", title=GATED),
                         {line_of("gate_near", "app.js", "accounts.google.com")})


class Abroad(unittest.TestCase):
    """Foreign recipients and false matches that were already fixed."""

    @classmethod
    def setUpClass(cls):
        cls.s = scan_fixture("abroad")

    def test_foreign_recipients(self):
        cloud = self.s.wheres(fid="З3", mark="!", title="Зарубежное облако")
        self.assertIn(line_of("abroad", "worker.py", "import boto3"), cloud)
        self.assertIn(line_of("abroad", "deploy.ts", "api.vercel.com"), cloud)
        self.assertEqual(self.s.wheres(fid="ИИ1", mark="!"), {line_of("abroad", "stt.py", "deepgram")})
        self.assertEqual(self.s.wheres(fid="З3", title="Шрифты"),
                         {line_of("abroad", "index.html", "fonts.googleapis.com")})
        self.assertEqual(self.s.wheres(fid="З3", mark="!", title="через SMTP"),
                         {line_of("abroad", "mailer.py", "import smtplib")})

    def test_false_positives_stay_fixed(self):
        self.assertEqual(self.s.find(where="ui.js"), [])  # scrollbar is not rollbar
        self.assertEqual(self.s.find(title="сервис ошибок"), [])
        self.assertEqual(self.s.find(where="prompts.py"), [])  # the word WhatsApp in a prompt is not a send
        self.assertEqual(self.s.find(title="мессенджер"), [])

    def test_notify_bot_is_not_product_bot(self):
        self.assertEqual(self.s.wheres(fid="З7", mark="i"), {line_of("abroad", "notify.py", "api.telegram.org")})
        self.assertEqual(self.s.find(fid="Т1"), [])

    def test_secret_file_not_opened(self):
        self.assertEqual(self.s.find(where="secret_settings.py"), [])
        self.assertIn("секретных файлов пропущено (не открывались): 1", self.s.md)


class OutsideCode(unittest.TestCase):
    """З8: a foreign service form is ✗; a spreadsheet, drive or CRM is «!»; names in text and a Google Doc are not findings."""

    FORM, TABLE = "Форма зарубежного сервиса", "Зарубежная таблица, диск или CRM"

    @classmethod
    def setUpClass(cls):
        cls.s = scan_fixture("outside_code")

    def test_foreign_forms_are_bad(self):
        self.assertEqual(self.s.wheres(fid="З8", mark="✗", title=self.FORM),
                         {line_of("outside_code", "index.html", "docs.google.com/forms"),
                          line_of("outside_code", "index.html", "formspree.io")})

    def test_tables_and_crm_are_review(self):
        self.assertEqual(self.s.wheres(fid="З8", mark="!", title=self.TABLE),
                         {line_of("outside_code", "leads.js", "auth/spreadsheets"),
                          line_of("outside_code", "leads.js", "google.sheets("),
                          line_of("outside_code", "crm.py", "import gspread"),
                          line_of("outside_code", "crm.py", "api.hubapi.com")})  # a comment line about Zapier is not a finding

    def test_names_docs_and_maps_are_not_findings(self):
        self.assertEqual(self.s.find(fid="З8", where="clean.html"), [])


class DocPages(unittest.TestCase):
    """Document pages at Russian-style addresses: /konfidencialnost, /soglasie, /oferta."""

    @classmethod
    def setUpClass(cls):
        cls.s = scan_fixture("docs_ru")

    def test_russian_doc_pages_found(self):
        self.assertIn("Страницы документов (файлы страниц и маршруты): 3", self.s.md)
        for rel in ("pravo/konfidencialnost.html", "soglasie.html", "oferta.html"):
            self.assertIn(rel, self.s.md)

    def test_only_missing_link_reported(self):
        self.assertIn("Ссылок на документы в коде: 4, из них ведут в никуда: /vozvrat", self.s.md)
        missing = self.s.find(fid="Р2", mark="!", title="страницу, которой нет в коде")
        self.assertEqual([f.snippet for f in missing], ["/vozvrat"])


class Cli(unittest.TestCase):
    def test_json_matches_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "scan.json")
            proc = subprocess.run([sys.executable, SCRIPT, os.path.join(FIXTURES, "abroad"), "--json", "--out", out],
                                  capture_output=True, encoding="utf-8", errors="replace", timeout=120,
                                  env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(out, encoding="utf-8") as fh:
                data = json.load(fh)
        md = scan_fixture("abroad")
        self.assertEqual(len(data["findings"]), sum(md.summary.values()))
        self.assertEqual(data["stats"]["skipped_secret"], 1)
        self.assertIn(f"находок: {len(data['findings'])}", proc.stdout)

    def test_page_without_url_is_usage_error(self):
        proc = run_cli(os.path.join(FIXTURES, "abroad"), "--page", "/login")
        self.assertEqual(proc.code, 2)
        self.assertEqual(proc.md, "")

    def test_findings_are_not_an_error(self):
        self.assertEqual(scan_fixture("login").code, 0)  # there are findings, the exit code is 0


if __name__ == "__main__":
    unittest.main()
