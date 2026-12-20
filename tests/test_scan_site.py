"""rkn_scan.py with a site: a local http.server at 127.0.0.1 in a thread; the tests do not go online.

The script is imported, not run as a process: pauses between requests (0.3 s) are removed, and the wait for a response
is cut to CLIENT_TIMEOUT — otherwise one site run would take ~10 s, and a slow page another 10 s.
"""

from __future__ import annotations

import contextlib
import io
import os
import threading
import time
import types
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from tempfile import TemporaryDirectory
from unittest import mock

from _helpers import Scan, parse_md, rkn_scan

# A proxy from the environment or Windows settings must not intercept requests to 127.0.0.1.
os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"

CLIENT_TIMEOUT = 2.0  # how long the script waits for a response in tests (in real use — 10 s); less means a risk of false failures in CI
SLOW = 5.0  # a slow page answers later than the script waits

HIDDEN_HOME = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Сервис</title></head><body>
<header>
  <a class="btn" href="/auth/vk">Войти через VK ID</a>
  <a class="btn hide" id="google-btn" href="/auth/google">Войти через Google</a>
  <div hidden id="tg-box">
    <script async src="https://telegram.org/js/telegram-widget.js?22" data-telegram-login="demo_bot"></script>
  </div>
</header>
<main><p>Сервис для проверки BeRKN. Текст главной страницы, чтобы она не выглядела пустой заготовкой SPA.</p></main>
<footer><a href="/privacy">Политика конфиденциальности</a> <a href="/terms">Соглашение</a></footer>
</body></html>"""
VISIBLE = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Вход</title></head><body>
<a class="btn" href="/auth/google">Войти через Google</a>
</body></html>"""
DOC = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Документ</title></head>
<body><h1>Документ</h1></body></html>"""
SECOND_HOME = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Второй сайт</title></head><body>
<p>Второй домен того же сервиса.</p><footer><a href="/oferta">Оферта</a></footer></body></html>"""
METHODS = '{"methods": ["vk", "yandex"]}'


def site(routes: dict[str, dict]) -> ThreadingHTTPServer:
    """Server on a free port. Route: body, type, status, head_status (response to HEAD), delay (s)."""

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silence in the test output
            pass

        def _answer(self, head: bool):
            route = routes.get(urllib.parse.urlsplit(self.path).path)
            if route is None:
                status, body, ctype = 404, b"not found", "text/plain"
            else:
                status = route.get("head_status", route.get("status", 200)) if head else route.get("status", 200)
                body = route.get("body", "").encode("utf-8")
                ctype = route.get("type", "text/html; charset=utf-8")
                if route.get("delay"):
                    time.sleep(route["delay"])
            try:
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if not head:
                    self.wfile.write(body)
            except OSError:  # the script no longer waits (timeout) and closed the connection
                pass

        def do_GET(self):
            self._answer(head=False)

        def do_HEAD(self):
            self._answer(head=True)

    class Server(ThreadingHTTPServer):
        daemon_threads = True
        block_on_close = False  # do not wait for the slow page on shutdown

        def handle_error(self, request, client_address):
            pass

    srv = Server(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def url(srv: ThreadingHTTPServer) -> str:
    return f"http://127.0.0.1:{srv.server_port}"


@contextlib.contextmanager
def fast_site():
    """No 0.3 s pauses between requests and a short wait for a response."""
    orig = rkn_scan.Site.http

    def http(self, u, **kw):
        kw["timeout"] = min(kw.get("timeout", CLIENT_TIMEOUT), CLIENT_TIMEOUT)
        return orig(self, u, **kw)

    with mock.patch.object(rkn_scan.Site, "http", http), \
            mock.patch.object(rkn_scan, "time", types.SimpleNamespace(sleep=lambda s: None)):
        yield


def run_main(*args: str) -> Scan:
    with TemporaryDirectory() as tmp, fast_site():
        out = os.path.join(tmp, "scan.md")
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = rkn_scan.main([*args, "--out", out])
        with open(out, encoding="utf-8") as fh:
            md = fh.read()
    findings, summary = parse_md(md)
    return Scan(md, findings, summary, stdout.getvalue(), stderr.getvalue(), code)


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = site({
            "/": {"body": HIDDEN_HOME},
            "/privacy": {"body": DOC, "head_status": 405},  # does not accept HEAD (FastAPI answers like this, for example)
            "/terms": {"body": DOC, "delay": SLOW},  # does not answer in time
            "/visible": {"body": VISIBLE},
            "/api/auth/methods": {"body": METHODS, "type": "application/json"},
        })
        cls.b = site({"/": {"body": SECOND_HOME}, "/oferta": {"body": DOC}})
        cls.A, cls.B = url(cls.a), url(cls.b)
        cls.s = run_main("--url", cls.A, "--page", "/visible", "--page", "/api/auth/methods")

    @classmethod
    def tearDownClass(cls):
        for srv in (cls.a, cls.b):
            srv.shutdown()
            srv.server_close()

    def test_http_localhost_accepted(self):
        self.assertEqual(self.s.code, 0)
        self.assertIn(f"Сайт: {self.A} (", self.s.md)
        self.assertEqual(self.s.find(title="Сайт не открылся"), [])
        self.assertEqual(self.s.find(title="отвечает 200 на любой"), [])  # 404 on a random address means it is not an SPA catch-all

    def test_hidden_buttons_are_review_not_bad(self):
        home = self.A + "/"
        self.assertEqual(self.s.wheres(fid="В1", mark="!", title="кнопка в разметке, но спрятана"), {home})
        self.assertEqual(self.s.wheres(fid="В3", mark="!", title="кнопка в разметке, но спрятана"), {home})
        self.assertNotIn(home, self.s.wheres(mark="✗"))

    def test_doc_head_405_get_200_is_found(self):
        found = self.s.find(fid="Р2", mark="i", title="Страница документа отвечает", where=self.A + "/privacy")
        self.assertEqual(len(found), 1)
        self.assertIn("HEAD не принят — проверил GET", found[0].snippet)
        self.assertEqual(self.s.find(title="Ни один адрес документа"), [])

    def test_slow_doc_is_silent_not_missing(self):
        silent = self.s.find(fid="Р2", mark="!", title="не ответили")
        self.assertEqual(len(silent), 1)
        self.assertIn("/terms", silent[0].snippet)
        self.assertEqual(self.s.find(where=self.A + "/terms"), [])  # neither «отвечает» nor anything else
        self.assertEqual(self.s.find(title="Ни один адрес документа"), [])
        self.assertEqual(self.s.find(title="слишком медленно"), [])  # one slow page is no reason to give up

    def test_page_json_and_visible_button(self):
        api = self.s.find(title="Публичная страница (--page)", where=self.A + "/api/auth/methods")
        self.assertEqual(len(api), 1)
        self.assertIn("HTTP 200", api[0].snippet)
        self.assertIn('"methods"', api[0].snippet)
        self.assertEqual(self.s.wheres(fid="В1", mark="✗"), {self.A + "/visible"})

    def test_two_urls_in_one_run(self):
        s = run_main("--url", self.B, "--url", self.A)
        self.assertIn(f"Сайт: {self.B}, {self.A} (", s.md)
        self.assertEqual(s.wheres(fid="Р2", title="Страница документа отвечает"),
                         {self.B + "/oferta", self.A + "/privacy"})
        self.assertEqual(s.wheres(fid="Р2", title="Ссылки на документы на главной"), {self.B + "/", self.A + "/"})
        self.assertEqual(s.find(fid="В1", mark="!", where=self.B + "/"), [])  # buttons only on the first site
        self.assertEqual(len(s.find(fid="В1", mark="!", where=self.A + "/")), 1)


SPA_HOME = """<!doctype html><html><head><title>App</title></head>
<body><div id="root"></div><script type="module" src="/assets/app.js"></script></body></html>"""
SPA_JS = 'const m="https://mc.yandex.ru/metrika/tag.js";const g=new GoogleAuthProvider();'


class SpaAndSlowOnly(unittest.TestCase):
    """SPA: «не видно без JS», counter and login come from its own JS file. The only document being slow is not a «нет»."""

    @classmethod
    def setUpClass(cls):
        cls.srv = site({"/": {"body": SPA_HOME},
                        "/assets/app.js": {"body": SPA_JS, "type": "application/javascript"},
                        "/terms": {"body": DOC, "delay": SLOW}})
        cls.U = url(cls.srv)
        cls.s = run_main("--url", cls.U)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_spa_is_not_seen_without_js(self):
        self.assertEqual(self.s.wheres(fid="Р2", mark="!", title="Не видно без JS"), {self.U + "/"})

    def test_bundle_counter_and_login(self):
        js = self.U + "/assets/app.js"
        self.assertEqual(self.s.wheres(fid="Р7", mark="!"), {js})
        self.assertEqual(self.s.wheres(fid="В1", mark="!", title="код есть в JS-сборке сайта"), {js})
        self.assertEqual(self.s.find(mark="✗"), [])

    def test_only_slow_doc_is_not_missing(self):
        self.assertIn("/terms", self.s.find(fid="Р2", title="не ответили")[0].snippet)
        none = self.s.find(fid="Р2", title="Ни один адрес документа")
        self.assertEqual(len(none), 1)
        self.assertIn("не ответили (не «нет»): /terms", none[0].snippet)


FORM_HOME = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Цветы</title></head><body>
<p>Букеты с доставкой. Текст главной страницы, чтобы она не выглядела пустой заготовкой SPA.</p>
<script src="/app.js"></script></body></html>"""
FORM_JS = 'fetch("https://formspree.io/f/demo",{method:"POST",body:d})'
CONTACTS = """<!doctype html><html lang="ru"><body>
<iframe src="https://docs.google.com/forms/d/e/demo/viewform?embedded=true"></iframe></body></html>"""


class ForeignForms(unittest.TestCase):
    """З8 on a site: a form in the main page's JS file and on a page from --page."""

    @classmethod
    def setUpClass(cls):
        cls.srv = site({"/": {"body": FORM_HOME}, "/app.js": {"body": FORM_JS, "type": "application/javascript"},
                        "/contacts": {"body": CONTACTS}})
        cls.U = url(cls.srv)
        cls.s = run_main("--url", cls.U, "--page", "/contacts")

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_form_in_bundle_and_on_page(self):
        self.assertEqual(self.s.wheres(fid="З8", mark="✗"), {self.U + "/app.js", self.U + "/contacts"})
        self.assertEqual(self.s.find(fid="З8", mark="!"), [])


if __name__ == "__main__":
    unittest.main()
