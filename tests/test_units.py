"""Мелкие функции rkn_scan.py, на которых уже были ошибки: маршруты, условия по домену, галочки, спрятанные кнопки."""

from __future__ import annotations

import os
import unittest

from _helpers import FIXTURES, rkn_scan as r


class Units(unittest.TestCase):
    def test_dyn_route(self):
        cases = {
            "app/legal/[slug]/page.tsx": "/legal/", "app/[locale]/legal/[slug]/page.tsx": "/legal/",
            "app/[slug]/page.tsx": "/", "app/[...slug]/page.tsx": "/", "pages/[slug].tsx": "/",
            "pages/docs/[slug].tsx": "/docs/", "app/routes/legal.$slug.tsx": "/legal/", "app/routes/$.tsx": "/",
            "pages/legal/_slug.vue": "/legal/", "src/routes/legal/[slug]/+page.svelte": "/legal/",
            "app/(site)/legal/[id]/page.tsx": "/legal/",
            "app/blog/[slug]/page.tsx": None, "app/[locale]/privacy/page.tsx": None, "app/legal/[slug]/layout.tsx": None,
            "src/components/[slug].tsx": None,
        }
        for rel, want in cases.items():
            with self.subTest(rel=rel):
                self.assertEqual(r.dyn_route(rel), want)

    def test_server_dynamic_routes(self):
        cases = {"app.get('/legal/:slug', h)": "/legal/", "router.get('/:page', h)": "/",
                 '@app.get("/docs/{name}")': "/docs/", "path('legal/<slug:slug>/', v)": "legal/",
                 "app.get('/api/users/:id', h)": "/api/users/"}
        for line, want in cases.items():
            with self.subTest(line=line):
                m = r.SERVER_DYN_RX.search(line)
                self.assertEqual(m.group(1) if m else None, want)

    def test_doc_pages(self):
        for rel in ("web/pravo/ru/konfidencialnost.html", "soglasie.html", "public/oferta.html", "pages/privacy.tsx",
                    "app/legal/terms/page.tsx"):
            with self.subTest(rel=rel):
                self.assertTrue(r.is_doc_page(rel))
        for rel in ("lib/consents.ts", "components/PrivacyBanner.tsx", "app/consent/route.ts"):
            with self.subTest(rel=rel):
                self.assertFalse(r.is_doc_page(rel))

    def test_gate_regex(self):
        for line in ("if (host.endsWith('.ru'))", "const isRu = req.headers['cf-ipcountry'] === 'RU'",
                     "hostname === 'example.ru'", "if (region === 'ru')", "request.geo?.country"):
            with self.subTest(line=line):
                self.assertIsNotNone(r.GATE_RX.search(line))
        for line in ("const ru = translations.ru", "endsWith('.png')"):
            with self.subTest(line=line):
                self.assertIsNone(r.GATE_RX.search(line))

    def test_prechecked(self):
        cases = {'<input type="checkbox" defaultChecked />': True, '<input type="checkbox" checked />': True,
                 '<input type="checkbox" checked={true} />': True, '<input checked disabled type="checkbox">': True,
                 '<input type="checkbox" checked={agree} />': False, '<span className={checked ? "a" : "b"} />': False,
                 "{checked && <Tick/>}": False}
        for tag, want in cases.items():
            with self.subTest(tag=tag):
                self.assertEqual(r.is_prechecked(tag), want)

    def test_hidden_tags(self):
        for tag in ('<a class="btn hide">', "<div hidden>", '<button style="display: none">', '<div className="d-none">'):
            with self.subTest(tag=tag):
                self.assertTrue(r.tag_hidden(tag))
        for tag in ('<a class="btn">', '<div data-x="hidden">', '<a title="hide">', '<div class="hidden-xs-up">'):
            with self.subTest(tag=tag):
                self.assertFalse(r.tag_hidden(tag))

    def test_anchor_prefilter_never_hides_a_match(self):
        """Быстрый поиск слов-якорей не должен отбрасывать файл, в котором регулярка правила находит совпадение."""
        checked = 0
        for dirpath, _, files in os.walk(FIXTURES):
            for name in files:
                with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                    text = fh.read()
                for rule in r.RULES:
                    if rule["rx"].search(text):
                        checked += 1
                        self.assertTrue(r.may_match(rule["anchors"], text.lower()), f"{rule['id']} {name}")
        self.assertGreater(checked, 10)


if __name__ == "__main__":
    unittest.main()
