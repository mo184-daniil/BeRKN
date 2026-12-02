#!/usr/bin/env python3
"""BeRKN · rkn_scan.py — бесплатная проверка проекта по закону РФ без ИИ и без токенов.

Ищет в коде места, которые важны для закона о персональных данных, рекламе и входе на сайт:
кнопки входа через Google / Apple / Telegram, счётчики, зарубежные базы и сервисы, вызовы ИИ-API,
заранее отмеченные галочки, формы без галочки согласия, страницы документов, рекламу и партнёрские ссылки,
автоплатежи, криптовалюту, обещания дохода. Каждая находка — с ID пункта чек-листа BeRKN
(knowledge/checklist/INDEX.md).

Скрипт находит места, а не выносит вердикт: вывод делает агент-аудитор или человек.
Файлы .env, ключи и другие секреты скрипт не открывает. Только стандартная библиотека Python 3.10+.

Что НЕ сканируется по умолчанию (иначе треть находок — ложные): папки документации, тестов и заметок
(docs, tests, __tests__, e2e, fixtures, examples, stories, notes …), служебные папки с точкой (.github,
.planning …; кроме .well-known), сгенерированное (output, logs, tmp), файлы данных .json/.xml/.csv больше 200 КБ,
файлы тестов (*.test.*, *.spec.*,
test_*.py) и заметки — .md, .mdx и .txt вне папок со страницами (pages, content, app, blog, public …) и без
front matter. Папка docs с index.html внутри — это сайт, её сканируем. Свои исключения — флаг --exclude
(можно несколько раз) или файл .berkn/ignore в корне проекта: по одному шаблону на строку, # — комментарий.
Шаблон без «/» и «*» — имя папки или файла в любом месте («drafts», «SEO.md»), иначе путь от корня
(«content/old/*», «*.draft.md»). Вернуть всё как было — --no-default-excludes. Что пропущено — в начале вывода.

Комментарии и докстроки (#, //, /* */, тройные кавычки в Python) находками не считаются: это не код.
Нашлись условия по домену или стране (на .ru — только российское) — вход через Google и Telegram и крипта
понижаются с ✗ до «?», а места условий идут отдельной находкой.

Видно не всё: страницы документов, которые собирает код сервера (маршрут /legal/[slug], app.get('/:page')),
скрипт помечает как «динамический маршрут» — проверь их на сайте (--url). Сайт-SPA без JavaScript пустой:
ссылки, формы и счётчики на нём скрипт не увидит и так и пишет — «не видно без JS» (счётчики он ищет ещё и
в своих JS-файлах главной).

Кодировку UTF-8 и вывод без задержки скрипт включает сам (PYTHONIOENCODING и python -u не нужны); ход работы
печатает в stderr строками «· …». Код выхода — 0 и при находках: находка — не ошибка скрипта; 2 — неверные
аргументы.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import fnmatch
import json
import os
import random
import re
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "0.2.0"
USER_AGENT = f"BeRKN-scan/{VERSION}"

SKIP_DIRS = {
    "node_modules", ".git", ".hg", ".svn", ".next", ".nuxt", ".svelte-kit", ".output", "dist", "build",
    "out", ".venv", "venv", "env", "__pycache__", "vendor", "coverage", ".turbo", ".vercel", ".cache",
    ".idea", ".vscode", ".berkn", ".besecurity", ".beseo", ".claude", ".agents", "target", "Pods", ".gradle",
    ".terraform",
    "bower_components", ".pytest_cache", ".mypy_cache", "site-packages",
}
SKIP_FILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock", "poetry.lock",
    "Cargo.lock", "composer.lock", "Gemfile.lock", "go.sum", "uv.lock", "Pipfile.lock",
}
# Не сканируем по умолчанию: это не страницы и не код, который видит пользователь. На первом настоящем
# проекте документация, тесты и заметки дали ~65 ложных находок из 209.
DEFAULT_EXCLUDE_DIRS = {
    "docs", "doc", "documentation", "wiki", "tests", "test", "__tests__", "spec", "specs", "e2e", "cypress",
    "playwright", "fixtures", "__fixtures__", "__mocks__", "mocks", "examples", "example", "stories", "storybook",
    ".storybook", "notes", "journal", "diary", "drafts", "archive", ".github", ".planning", "planning",
    "заметки", "дневник", "документация", "черновики", "архив",
    # сгенерированное и рабочее: результаты, логи, временные файлы
    "output", "outputs", "logs", "log", "tmp", "temp", "generated", "__generated__", "__snapshots__", "snapshots",
}
DATA_EXT = {".json", ".xml", ".txt", ".csv", ".yaml", ".yml"}
MAX_DATA_BYTES = 200_000  # .json больше 200 КБ — выгрузка данных, а не код и не настройки
TEST_FILE_RX = re.compile(r"\.(test|spec|stories|e2e|cy)\.\w+$|^test_.*\.py$|_test\.(py|go|js|ts)$|\.snap$", re.I)
NOTE_EXT = {".md", ".mdx", ".txt"}
# Папки, где .md и .txt — это страницы сайта, а не заметки.
CONTENT_DIRS = {"pages", "content", "app", "routes", "posts", "_posts", "blog", "articles", "public", "static",
                "site", "www", "html", "legal", "_pages", "templates", "views"}
# Секретные файлы: не открываем вообще.
SECRET_NAME = re.compile(
    r"(^\.env)|(\.(pem|key|p12|pfx|keystore|jks|der|asc|gpg|kdbx)$)|(^id_(rsa|dsa|ecdsa|ed25519))"
    r"|secret|credential|(^\.npmrc$)|(^\.pypirc$)|(^\.netrc$)|(^\.htpasswd$)|(^service[-_]?account.*\.json$)",
    re.IGNORECASE,
)
TEXT_EXT = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro", ".py", ".go", ".rb",
    ".php", ".java", ".kt", ".kts", ".cs", ".swift", ".dart", ".rs", ".html", ".htm", ".md", ".mdx",
    ".json", ".toml", ".yaml", ".yml", ".sql", ".prisma", ".liquid", ".hbs", ".ejs", ".njk", ".twig",
    ".erb", ".txt", ".xml", ".ini", ".cfg", ".conf", ".sh", ".ps1", ".tf",
}
CONTENT_EXT = {".md", ".mdx", ".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte", ".astro", ".json",
               ".liquid", ".hbs", ".ejs", ".njk", ".twig", ".erb", ".txt", ".php", ".py"}
MAX_FILE_BYTES = 1_000_000

# kind: bad — скорее всего нарушение; review — проверить глазами; info — для карты данных
RULES: list[dict] = [
    # --- Вход (КоАП 13.55)
    {"id": "В1", "kind": "bad", "title": "Вход через иностранный сервис (Google, Apple, GitHub и т. п.)",
     "re": r"provider\s*:\s*['\"](google|apple|github|gitlab|facebook|twitter|discord|azure|linkedin|slack"
           r"|spotify|twitch|bitbucket|notion|figma|zoom)['\"]"
           r"|\b(GoogleProvider|AppleProvider|GitHubProvider|GithubProvider|FacebookProvider|TwitterProvider"
           r"|DiscordProvider|AzureADProvider|LinkedInProvider|MicrosoftEntraID)\b"
           r"|(next-auth|@auth/core)/providers/(google|apple|github|facebook|twitter|discord|azure-ad|linkedin)"
           r"|\b(GoogleAuthProvider|GithubAuthProvider|FacebookAuthProvider|TwitterAuthProvider|signInWithGoogle"
           r"|sign_in_with_google)\b|OAuthProvider\(\s*['\"]apple\.com"
           r"|accounts\.google\.com/o/oauth2|appleid\.apple\.com/auth|github\.com/login/oauth|@react-oauth/google"
           r"|react-google-login|passport-(google|github|apple|facebook)|social_core\.backends\.(google|github|apple)"
           r"|(Sign in|Log in|Continue) with (Google|Apple|GitHub)|(Войти|Вход|Продолжить) (через|с) (Google|Apple|GitHub|Гугл)",
     "flags": re.IGNORECASE,
     "note": "С 07.07.2026 вход пользователей из РФ — только российскими способами (КоАП 13.55)."},
    {"id": "В3", "kind": "bad", "title": "Вход через Telegram на сайте",
     "re": r"telegram-widget\.js|data-telegram-login|oauth\.telegram\.org|TelegramLoginButton|telegram-login-button"
           r"|(Войти|Вход) через Telegram|Log ?in with Telegram",
     "flags": re.IGNORECASE,
     "note": "По ответу РКН вход на сайт по Telegram недопустим; внутри Mini App — серая зона."},
    {"id": "В2", "kind": "info", "title": "Российский способ входа (Яндекс ID, VK ID, Госуслуги)",
     "re": r"id\.vk\.com|@vkid/sdk|oauth\.vk\.com|oauth\.yandex\.(ru|com)|passport\.yandex|YaAuthSuggest|yandex-id"
           r"|esia\.gosuslugi\.ru|ЕСИА|Госуслуг",
     "flags": 0, "note": "Разрешённые способы — хорошо. Проверь, что иностранных рядом нет."},
    # --- Счётчики и cookie
    {"id": "Р7", "kind": "review", "title": "Российский счётчик (Метрика, VK) — грузится ли только после согласия?",
     "re": r"mc\.yandex\.(ru|com)|\bym\(|yandex[-_]?metri[ck]a|top-fwz1\.mail\.ru|\b_tmr\b|vk\.com/rtrg"
           r"|top\.mail\.ru|counter\.yadro\.ru|liveinternet\.ru",
     "flags": re.IGNORECASE, "note": "Счётчик — только после «Принять» в баннере [спорно: прямой нормы нет]."},
    {"id": "З6", "kind": "bad", "title": "Зарубежный счётчик или пиксель (Google Analytics, Meta и т. п.)",
     "re": r"googletagmanager\.com|google-analytics\.com|\bgtag\(|\bga\(\s*['\"]|connect\.facebook\.net|\bfbq\("
           r"|static\.hotjar\.com|clarity\.ms|cdn\.segment\.com|mixpanel|amplitude\.com|@amplitude/|posthog"
           r"|plausible\.io|analytics\.tiktok\.com|snap\.licdn\.com|static\.ads-twitter\.com|@vercel/analytics"
           r"|@vercel/speed-insights|heapanalytics|fullstory|logrocket",
     "flags": re.IGNORECASE,
     "note": "Сбор данных россиян на зарубежные серверы (ч. 5 ст. 18 в ред. 23-ФЗ) и передача за рубеж. "
             "PostHog и Plausible на своём сервере в РФ — другое дело."},
    {"id": "Р7", "kind": "info", "title": "Баннер cookie / согласие на cookie",
     "re": r"cookie[-_ ]?(consent|banner)|CookieConsent|cookieconsent|react-cookie-consent|vanilla-cookieconsent"
           r"|\bklaro\b|onetrust|cookiebot|согласие на (использование )?(файлов )?cookie|файл\w* cookie",
     "flags": re.IGNORECASE, "note": "Баннер есть. Проверь, что счётчики ждут «Принять»."},
    # --- Базы и сервисы за рубежом
    {"id": "З1", "kind": "bad", "title": "База или бэкенд у зарубежного провайдера",
     "re": r"supabase\.co\b|@supabase/|firebaseio\.com|firebaseapp\.com|firebase/(app|firestore|database|auth)"
           r"|firebase_admin|\bfirestore\b|neon\.tech|@neondatabase|planetscale|psdb\.cloud|mongodb\+srv|mongodb\.net"
           r"|@vercel/(postgres|kv|blob|edge-config)|upstash\.io|@upstash/|turso\.io|d1_databases|kv_namespaces"
           r"|\bD1Database\b|\bKVNamespace\b|cockroachlabs|xata\.sh|convex\.dev|appwrite\.io|airtable\.com|fauna\.com"
           r"|dynamodb|rds\.amazonaws\.com|database\.windows\.net|herokuapp\.com|railway\.app|fly\.dev"
           r"|render\.com|cloud\.mongodb\.com",
     "flags": re.IGNORECASE,
     "note": "С 01.07.2025 базы за рубежом для данных россиян запрещены (ч. 5 ст. 18 в ред. 23-ФЗ). "
             "Если это свой сервер Supabase в РФ — отметь в карте данных."},
    {"id": "З1", "kind": "info", "title": "Российский хостинг или облако",
     "re": r"yandexcloud\.net|cloud\.yandex|mdb\.yandexcloud|storage\.yandexcloud|selectel|timeweb|twc1\.net"
           r"|vkcloud|mcs\.mail\.ru|hb\.bizmrg\.com|\bcloud\.ru\b|sbercloud|\breg\.ru\b|beget|firstvds|ruvds",
     "flags": re.IGNORECASE, "note": "Хорошо для базы. Сверь регион в панели провайдера."},
    {"id": "З3", "kind": "review", "title": "Зарубежная почта, SMS или мессенджер",
     "re": r"sendgrid|api\.mailgun|mailgun\.org|resend\.com|from ['\"]resend['\"]|postmarkapp|mailchimp|mandrillapp"
           r"|sparkpost|\bbrevo\b|sendinblue|mailjet|@aws-sdk/client-ses|\bloops\.so|convertkit|klaviyo"
           r"|customer\.io|twilio|vonage|nexmo|messagebird|graph\.facebook\.com|whatsapp",
     "flags": re.IGNORECASE,
     "note": "Почта и телефон клиента уходят за рубеж — это трансграничная передача (ст. 12). Сообщения клиенту — см. З7."},
    {"id": "З3", "kind": "review", "title": "Зарубежный сервис ошибок, входа или хранения файлов",
     "re": r"sentry\.io|@sentry/|datadoghq|newrelic|bugsnag|rollbar|clerk\.(com|dev)|@clerk/|auth0\.com|@auth0/"
           r"|stytch|kinde\.com|workos|supertokens\.io|magic\.link|descope|s3\.amazonaws\.com|@aws-sdk/client-s3"
           r"|cloudinary|uploadthing|imagekit\.io|backblazeb2|storage\.googleapis\.com",
     "flags": re.IGNORECASE,
     "note": "Если туда уходят почта, имя, IP или файлы пользователей — это передача за рубеж."},
    {"id": "З3", "kind": "info", "title": "Российская почта или SMS",
     "re": r"unisender|sendsay|dashamail|notisend|smtp\.yandex\.ru|smtp\.mail\.ru|mailganer|sms\.ru|smsc\.ru"
           r"|smsaero|devino|exolve",
     "flags": re.IGNORECASE, "note": "Хорошо. Это обработчик по поручению — назови его в политике."},
    # --- ИИ
    {"id": "ИИ1", "kind": "review", "title": "Вызов зарубежного ИИ-API",
     "re": r"api\.openai\.com|from openai import|import openai\b|require\(\s*['\"]openai['\"]\s*\)|from ['\"]openai['\"]"
           r"|@anthropic-ai/sdk|api\.anthropic\.com|import anthropic\b|from anthropic import"
           r"|generativelanguage\.googleapis\.com|@google/generative-ai|@google/genai|google\.generativeai"
           r"|aiplatform\.googleapis|api\.mistral\.ai|@mistralai|api\.groq\.com|groq-sdk|openrouter\.ai"
           r"|api\.deepseek\.com|api\.together\.xyz|api\.replicate\.com|replicate\.com/v1|api\.x\.ai"
           r"|api\.perplexity\.ai|api\.cohere|cohere-ai|api\.elevenlabs\.io|api\.fireworks\.ai"
           r"|@ai-sdk/(openai|anthropic|google|mistral|groq|xai|deepseek)",
     "flags": re.IGNORECASE,
     "note": "Какие поля уходят в запрос? Имя, почта, телефон, переписка — трансграничная передача ПД."},
    {"id": "ИИ4", "kind": "info", "title": "Российская модель (YandexGPT, GigaChat)",
     "re": r"llm\.api\.cloud\.yandex\.net|foundationModels|yandexgpt|gigachat|ngw\.devices\.sberbank\.ru",
     "flags": re.IGNORECASE, "note": "Передачи за рубеж нет, но провайдер — обработчик по поручению."},
    # --- Оплата
    {"id": "О3", "kind": "review", "title": "Автоплатежи / подписка с повторным списанием",
     "re": r"save_payment_method|\brecurrent\b|\brebill|\bautopay|auto_?renew|recurring|payment_method_id"
           r"|subscription_id|cancel_?subscription",
     "flags": re.IGNORECASE,
     "note": "После отказа или удаления карты списывать нельзя; отказ — в том числе электронно (376-ФЗ)."},
    {"id": "З3", "kind": "review", "title": "Зарубежная платёжка",
     "re": r"stripe\.com|@stripe/|from ['\"]stripe['\"]|import stripe\b|paddle\.com|@paddle/|lemonsqueezy|paypal"
           r"|gumroad|polar\.sh|creem\.io",
     "flags": re.IGNORECASE, "note": "Данные плательщика уходят за рубеж; для россиян — обычно не работает."},
    {"id": "О1", "kind": "info", "title": "Российская платёжка",
     "re": r"yookassa|yoomoney|cloudpayments|tinkoff|tbank\.ru|robokassa|prodamus|payselection|\blava\.ru|paymaster"
           r"|unitpay",
     "flags": re.IGNORECASE, "note": "Нужны оферта, правила возврата, чеки."},
    {"id": "О6", "kind": "bad", "title": "Криптовалюта в оплате",
     "re": r"cryptomus|nowpayments|commerce\.coinbase|coinbase-commerce|cryptocloud|crypto-?pay|@tonconnect"
           r"|tonconnect|ton://|\bUSDT\b|\bUSDC\b|@solana/web3|from ['\"]ethers['\"]|\bwagmi\b",
     "flags": re.IGNORECASE,
     "note": "Принимать криптовалюту за свои товары и услуги в РФ нельзя (282-ФЗ от 04.08.2026, по обзорам)."},
    # --- Telegram
    {"id": "Т1", "kind": "info", "title": "Это Telegram-бот или Mini App",
     "re": r"api\.telegram\.org|\btelegraf\b|\bgrammy\b|\baiogram\b|python-telegram-bot|\btelebot\b"
           r"|node-telegram-bot-api|telegram-web-app\.js|@twa-dev|@telegram-apps|@tma\.js|initDataUnsafe"
           r"|WebApp\.initData|getChatMember|setWebhook",
     "flags": 0, "note": "Пройди необязательную группу «Т» (knowledge/checklist/8-telegram.md)."},
    {"id": "Т10", "kind": "review", "title": "Оплата Telegram Stars",
     "re": r"['\"]XTR['\"]|currency\s*[:=]\s*['\"]XTR|sendInvoice|createInvoiceLink|answerPreCheckoutQuery"
           r"|successful_payment",
     "flags": 0, "note": "Stars выводят в TON — вопрос к юристу до запуска платного."},
    # --- Реклама и тексты
    {"id": "РК5", "kind": "review", "title": "Обещание дохода в тексте",
     "re": r"зарабат\w*\s+(от|до|по)\s+\d|доход\w*\s+(от|до)\s+\d|гарантир\w*\s+(доход|заработ|прибыл)"
           r"|пассивн\w+\s+доход|\bearn\s+(up to\s+)?\$\d|make\s+\$\d",
     "flags": re.IGNORECASE, "exts": CONTENT_EXT,
     "note": "Обещание дохода — признак недостоверной рекламы (ч. 3 ст. 5 38-ФЗ)."},
    {"id": "РК6", "kind": "review", "title": "Упоминание VPN в тексте",
     "re": r"\b(VPN|впн|ВПН|v2ray|wireguard)\b",
     "flags": 0, "exts": CONTENT_EXT,
     "note": "Реклама VPN запрещена (КоАП 14.3 ч. 18). Совет «зайди через VPN» в статье — тоже риск."},
    {"id": "РК1", "kind": "info", "title": "Рекламные места или партнёрские ссылки",
     "re": r"an\.yandex\.ru|yandex\.ru/ads|\bYa\.Context\b|\badfox|pagead2\.googlesyndication|adsbygoogle"
           r"|googletag\.pubads|ad\.mail\.ru|ads\.vk\.com|\badmitad\b|advcake|cityads|actionpay|\bepn\.bz"
           r"|[?&](aff|aff_id|affiliate|affiliate_id|partner_id|clickid)=|rel\s*=\s*['\"][^'\"]*\bsponsored"
           r"|партн[её]рск\w*\s+ссылк|реферальн\w*\s+ссылк|affiliate\s+link",
     "flags": re.IGNORECASE,
     "note": "Есть реклама на сайте или партнёрские ссылки — пройди группу РК (knowledge/checklist/3-ads.md). "
             "Нет таких находок и ты не покупаешь рекламу — группа РК не нужна."},
    {"id": "РК2", "kind": "info", "title": "Маркировка рекламы (erid)",
     "re": r"\berid\b|Реклама\.\s*ИНН|\bОРД\b",
     "flags": 0, "note": "Есть маркировка — проверь, что erid получен до публикации."},
    # --- Документы, реквизиты, согласия
    {"id": "Р8", "kind": "info", "title": "Реквизиты на сайте (ИНН, ОГРН, НПД)",
     "re": r"\bИНН\b|\bОГРНИП\b|\bОГРН\b|плательщик\w* НПД|налог\w* на профессиональный доход",
     "flags": 0, "exts": CONTENT_EXT, "note": "Реквизиты нашлись. Проверь, что это не выдуманные цифры."},
    {"id": "Р5", "kind": "info", "title": "Похоже, факт согласия пишется в базу",
     "re": r"consent_?log|consent_?version|terms_?version|policy_?version|accepted_?at|agreed_?at|consented_?at",
     "flags": re.IGNORECASE, "note": "Хорошо. Проверь: кто, когда, какая версия текста."},
    {"id": "Р6", "kind": "info", "title": "Отписка от рассылок",
     "re": r"unsubscribe|отписаться|List-Unsubscribe", "flags": re.IGNORECASE,
     "note": "Ссылка «отписаться» нужна в каждом рекламном письме."},
    {"id": "У3", "kind": "info", "title": "Удаление аккаунта",
     "re": r"delete_?account|deleteUser|удалить аккаунт|удаление аккаунта|account deletion",
     "flags": re.IGNORECASE, "note": "По достижении цели данные уничтожают в течение 30 дней (ч. 4 ст. 21 152-ФЗ)."},
]
for _r in RULES:
    _r["rx"] = re.compile(_r["re"], _r.get("flags", 0))

DOC_WORDS = (r"privacy|politika|policy|personal[-_]?data|konfidenc|polzovatel|terms|oferta|offer|agreement"
             r"|soglashenie|consent|soglasie|refund|vozvrat|cookies?")
DOC_WORD_RX = re.compile(rf"({DOC_WORDS})", re.IGNORECASE)
DOC_LINK_RX = re.compile(
    r"href\s*=\s*\{?\s*['\"`]([^'\"`]*(privacy|policy|politika|personal|oferta|offer|terms|agreement|soglasie"
    r"|consent|refund|vozvrat)[^'\"`]*)['\"`]", re.IGNORECASE)
# Маршрут документа в коде: Express / Flask / Django / react-router / vue-router. Адрес — со слэшем в начале
# ('/privacy') или в конце ('privacy/' у Django): form.get("consent_terms") — не маршрут.
DOC_ROUTE_RX = re.compile(
    r"(?:\.(?:get|route|all)\s*\(|@\w+\.(?:get|route)\s*\(|\b(?:re_)?path\s*\(|\bpath\s*[:=]\s*\{?)"
    rf"\s*['\"`]\^?(?:/(?:[\w-]+/)*(?:{DOC_WORDS})[\w-]*/?|(?:[\w-]+/)*(?:{DOC_WORDS})[\w-]*/)\$?['\"`]",
    re.IGNORECASE)
PAGE_EXT = {".tsx", ".jsx", ".ts", ".js", ".mdx", ".md", ".vue", ".svelte", ".astro", ".html", ".htm", ".php",
            ".liquid", ".hbs", ".ejs", ".njk", ".twig", ".erb"}
# Папки с кодом, а не со страницами: lib/consents.ts — не страница политики.
NOT_PAGE_DIRS = {"lib", "libs", "utils", "util", "helpers", "components", "hooks", "api", "server", "services",
                 "models", "migrations", "scripts", "tests", "test", "__tests__", "types", "store", "actions",
                 "config", "supabase", "prisma", "db", "styles"}
ROUTE_DIRS = {"pages", "routes", "views", "templates", "public", "static", "content", "www", "site", "html"}


def is_doc_page(rel: str) -> bool:
    """Файл страницы документа: роут или страница сайта, а не любой файл со словом «consent»."""
    parts = rel.split("/")
    stem, ext = os.path.splitext(parts[-1])
    if ext.lower() not in PAGE_EXT:
        return False
    stem = stem.lower()
    dirs = [d.lower() for d in parts[:-1]]
    if any(d in NOT_PAGE_DIRS for d in dirs):
        return False
    segs = [d for d in dirs if not (d.startswith("(") and d.endswith(")"))]  # (группы) Next не входят в адрес
    if "app" in segs and not any(d in ROUTE_DIRS for d in segs):
        # Next App Router: страница — только app/**/<документ>/page.*
        return stem == "page" and any(DOC_WORD_RX.search(d) for d in segs[segs.index("app") + 1:])
    if stem in {"page", "+page", "index", "_index"}:
        return bool(segs) and any(d in ROUTE_DIRS for d in segs) and bool(DOC_WORD_RX.search(segs[-1]))
    if DOC_WORD_RX.search(stem):
        if any(d in ROUTE_DIRS for d in segs):
            return True  # pages/privacy.tsx, routes/legal.privacy.tsx, public/terms.html, templates/privacy.html
        return not segs and ext.lower() in {".html", ".htm", ".php"}  # статический сайт: privacy.html в корне
    return False


# Динамические страницы документов: /legal/[slug], pages/[slug].tsx, routes/legal.$slug.tsx, app.get('/legal/:slug').
# Адреса таких страниц собирает код сервера — файла privacy.tsx нет, и это не ошибка.
DYN_SEG_RX = re.compile(r"^(?:\[\[?(?:\.\.\.)?[\w-]+\]\]?|\$[\w-]*|:[\w-]+|\{[\w-]+\})$")
DOC_CONTAINER_RX = re.compile(rf"({DOC_WORDS})|legal|^docs?$|documents?|dokument|^info$|pravov|yurid", re.IGNORECASE)
ROUTE_ROOTS = {"app", "pages", "routes"}
SERVER_DYN_RX = re.compile(
    r"(?:\.(?:get|route|all)\s*\(|@\w+\.(?:get|route)\s*\(|\b(?:re_)?path\s*\()\s*['\"`]\^?(/?(?:[\w-]+/)*)"
    r"(?::\w+\??|\{\w+(?::\w+)?\}|<(?:\w+:)?\w+>|\(\?P<\w+>[^)]*\))/?\$?['\"`]", re.IGNORECASE)
# Адрес документа строкой в коде (не в ссылке): карта страниц, список slug'ов, router.push('/privacy').
QUOTED_SLUG_RX = re.compile(rf"['\"`]/?((?:[\w-]+/)*[\w-]*(?:{DOC_WORDS})[\w-]*)['\"`]", re.IGNORECASE)
# Сервер сам выбирает способы входа по домену или стране: на .ru — только российские.
GATE_RX = re.compile(
    r"endsWith\(\s*['\"`]\.(?:ru|su|рф|xn--p1ai)['\"`]"
    r"|\b(?:host|hostname|domain|origin)\w*\s*(?:===?|!==?)\s*['\"`][\w.-]+\.(?:ru|su|рф|com|net|io|app)['\"`]"
    r"|\b(?:cf-ipcountry|x-vercel-ip-country|x-country-code)\b|\bgeo\.country\b|\brequest\.geo\b"
    r"|\b(?:isRu|isRussia|isRussian|isRuDomain|ruDomain|RU_DOMAIN|onlyRussian)\b"
    r"|\b(?:region|market|country)\s*(?:===?|!==?)\s*['\"`]ru['\"`]", re.IGNORECASE)


# Комментарий — не код: «# вход через Google — только на .com» нарушением не считаем.
COMMENT_RX = re.compile(r"^\s*(?:#(?![!{])|//|/\*|\*(?!\*)|<!--|--\s|;)")
MD_COMMENT_RX = re.compile(r"^\s*<!--")
# Параметр маршрута-«ловушки» в корне, который похож на адрес страницы: '/:slug', '/{page}', '<path:path>'.
PAGE_PARAM = {"slug", "page", "pages", "path", "doc", "docs", "document", "name", "file", "splat", "rest",
              "catchall", "all", "pagename", "page_slug", "doc_slug", "permalink"}


def dyn_route(rel: str) -> str | None:
    """Адрес-префикс динамической страницы документа ('/legal/') или '/' для страницы-«ловушки» в корне."""
    parts = rel.split("/")
    stem, ext = os.path.splitext(parts[-1])
    if ext.lower() not in PAGE_EXT:
        return None
    low = [p.lower() for p in parts[:-1]]
    roots = [i for i, p in enumerate(low) if p in ROUTE_ROOTS]
    if not roots:
        return None
    r = roots[-1]  # app/routes у Remix, src/routes у SvelteKit — берём последний корень
    dirs = [p for p in parts[r + 1:-1] if not (p.startswith("(") and p.endswith(")")) and not p.startswith("@")]
    if any(d.lower() in NOT_PAGE_DIRS for d in dirs):
        return None
    if stem.lower() in {"page", "+page", "route", "index", "_index"}:
        segs = dirs
    elif low[r] == "app":
        return None  # в App Router страница — только page.*
    else:
        segs = dirs + [stem]
    if low[r] == "routes":
        segs = [x for seg in segs for x in seg.split(".")]  # Remix: legal.$slug.tsx
    segs = [x for x in segs if x and x.lower() not in {"_index", "index"}]
    if not segs:
        return None
    last = segs[-1]
    if not (DYN_SEG_RX.match(last) or (ext.lower() == ".vue" and last.startswith("_") and len(last) > 1)):
        return None  # динамический — только последний кусок: /[locale]/privacy — обычная страница
    static = [x for x in segs[:-1] if not DYN_SEG_RX.match(x)]  # /[locale]/legal/[slug] → /legal/
    if static and not any(DOC_CONTAINER_RX.search(x) for x in static):
        return None
    return "/" + "/".join(static) + ("/" if static else "")


# Формы, которые собирают персональные данные, и галочка согласия рядом.
FORM_EXT = {".tsx", ".jsx", ".js", ".ts", ".vue", ".svelte", ".astro", ".html", ".htm", ".php", ".erb", ".ejs",
            ".hbs", ".njk", ".twig", ".liquid"}
FORM_BLOCK_RX = re.compile(r"<(form|Form)\b.*?</\1\s*>", re.S)
FIELD_START_RX = re.compile(r"<(?:input|Input|TextField|TextInput|textarea|Textarea)\b")
PD_ATTR_RX = re.compile(
    r"type\s*=\s*\{?\s*['\"](?:email|tel)['\"]"
    r"|name\s*=\s*\{?\s*['\"]([\w.\[\]-]*(?:e-?mail|phone|telephone|mobile|tel|fio|surname|last_?name|first_?name"
    r"|full_?name|name))['\"]"
    r"|autoComplete\s*=\s*\{?\s*['\"](?:email|tel|name|given-name|family-name)['\"]"
    r"|placeholder\s*=\s*\{?\s*['\"][^'\"]*(?:почт|e-?mail|телефон|phone|имя|фамили|фио|name)[^'\"]*['\"]",
    re.IGNORECASE)
NOT_PD_NAME_RX = re.compile(r"(user_?name|nick_?name|file_?name|host_?name|domain_?name|company_?name)$", re.I)
CONSENT_WORD_RX = re.compile(r"соглас|consent|персональн|политик|privacy|agree|terms|принима|оферт|услови",
                             re.IGNORECASE)
LOGIN_RX = re.compile(r"войти|вход\b|log ?in|sign ?in", re.IGNORECASE)
SIGNUP_RX = re.compile(r"регистр|sign ?up|register|создать аккаунт|create account|подписаться|subscribe"
                       r"|оставить заявку|отправить заявку", re.IGNORECASE)


def pd_fields(block: str) -> list[tuple[int, str]]:
    """(позиция, имя поля) для полей, которые собирают почту, телефон или имя."""
    out = []
    for m in FIELD_START_RX.finditer(block):
        end = TAG_END_RX.search(block, m.end())
        tag = block[m.start(): end.start() if end else m.end() + 400]
        hit = PD_ATTR_RX.search(tag)
        if not hit:
            continue
        name = re.search(r"name\s*=\s*\{?\s*['\"]([^'\"]+)['\"]", tag)
        label = name.group(1) if name else (re.search(r"type\s*=\s*['\"](\w+)", tag) or hit).group(0)[:30]
        if name and hit.group(1) and NOT_PD_NAME_RX.search(name.group(1)):
            continue
        out.append((m.start(), label))
    return out


def forms_without_consent(text: str, rel: str) -> list[dict]:
    """Эвристика Р5: форма собирает почту, телефон или имя, а галочки согласия в ней не видно."""
    if re.search(r"(^|/)[^/]*(login|signin|sign-in)[^/]*(/|$)", rel, re.IGNORECASE):
        return []
    blocks = [(m.start(), m.group(0)) for m in FORM_BLOCK_RX.finditer(text)]
    if not blocks and re.search(r"<button\b|type\s*=\s*['\"]submit|onSubmit", text):
        blocks = [(0, text)]  # форма собрана без тега <form>: смотрим весь файл
    out = []
    for start, block in blocks:
        fields = pd_fields(block)
        if not fields:
            continue
        if re.search(r"type\s*=\s*['\"]password", block) and LOGIN_RX.search(block) and not SIGNUP_RX.search(block):
            continue  # форма входа: данные уже собраны при регистрации
        if CHECKBOX_RX.search(block) and CONSENT_WORD_RX.search(block):
            continue
        line = text.count("\n", 0, start + fields[0][0]) + 1
        names = ", ".join(dict.fromkeys(f for _, f in fields))
        out.append({"id": "Р5", "kind": "review",
                    "title": "Форма собирает почту, телефон или имя, а галочки согласия рядом нет — проверь глазами",
                    "where": f"{rel}:{line}", "snippet": mask(f"поля: {names}"),
                    "note": "Нужна отдельная галочка согласия на обработку ПД со ссылкой на документ, не отмеченная "
                            "заранее, и проверка на сервере (Р3, Р5). Это эвристика: галочка может жить в соседнем "
                            "компоненте — открой форму и посмотри."})
    return out
CHECKBOX_RX = re.compile(r"type\s*=\s*['\"]checkbox['\"]|<Checkbox\b|<input[^>]*checkbox|BooleanField\(", re.IGNORECASE)
CHECKED_RX = re.compile(r"(?<![.\w:$-])(defaultChecked|checked|initial)\b")
TOKEN_RX = re.compile(r"[A-Za-z0-9_\-]{28,}")


def progress(text: str) -> None:
    """Ход работы — в stderr, чтобы не мешать отчёту в stdout."""
    print(f"· {text}", file=sys.stderr)


def mask(text: str) -> str:
    """Обрезает строку и маскирует длинные токены, похожие на ключи."""
    text = re.sub(r"\s+", " ", text.strip())
    text = TOKEN_RX.sub(lambda m: m.group(0)[:4] + "…", text)
    return text[:140] + ("…" if len(text) > 140 else "")


def load_ignore(root: str) -> list[str]:
    """Шаблоны из .berkn/ignore: по одному на строку, # — комментарий."""
    path = os.path.join(root, ".berkn", "ignore")
    try:
        with open(path, encoding="utf-8") as fh:
            return [ln.strip() for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    except OSError:
        return []


def matches(rel: str, pattern: str) -> bool:
    """Шаблон без «/» и «*» — имя папки или файла в любом месте пути; иначе — путь от корня (fnmatch)."""
    pat = pattern.strip().replace("\\", "/").strip("/")
    if not pat:
        return False
    if "/" not in pat and not any(c in pat for c in "*?["):
        return pat.lower() in (p.lower() for p in rel.split("/"))
    return fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(rel, pat + "/*") or rel.startswith(pat + "/")


def has_front_matter(path: str) -> bool:
    try:
        with open(path, "rb") as fh:
            return fh.read(4).lstrip(b"\xef\xbb\xbf").startswith(b"---")
    except OSError:
        return False


def iter_files(root: str, user_ex: list[str], defaults: bool, skipped: dict):
    """Файлы для сканирования. Что и почему пропущено — в skipped (печатается в начале отчёта)."""
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root).replace("\\", "/")
        rel_dir = "" if rel_dir == "." else rel_dir + "/"
        keep = []
        for d in dirnames:
            if d in SKIP_DIRS or d.startswith(".env"):
                continue
            rel = rel_dir + d
            if any(matches(rel, p) for p in user_ex):
                skipped["dirs"].append(rel + "/ (--exclude)")
                continue
            if defaults and d.startswith(".") and d != ".well-known":  # .gstack, .planning, .remotion — служебное
                skipped["dirs"].append(rel + "/")
                continue
            if defaults and d.lower() in DEFAULT_EXCLUDE_DIRS \
                    and not os.path.isfile(os.path.join(dirpath, d, "index.html")):  # docs/ с index.html — сайт
                skipped["dirs"].append(rel + "/")
                continue
            keep.append(d)
        dirnames[:] = keep
        for name in filenames:
            if name in SKIP_FILES:
                continue
            if SECRET_NAME.search(name):
                skipped["secret"] += 1
                continue
            ext = os.path.splitext(name)[1].lower()
            if ext not in TEXT_EXT:
                continue
            rel = rel_dir + name
            path = os.path.join(dirpath, name)
            if any(matches(rel, p) for p in user_ex):
                skipped["user"] += 1
                continue
            if defaults and TEST_FILE_RX.search(name):
                skipped["tests"] += 1
                continue
            if defaults and ext in NOTE_EXT and not any(p.lower() in CONTENT_DIRS for p in rel.split("/")[:-1]) \
                    and not has_front_matter(path):
                skipped["notes"].append(rel)
                continue
            try:
                size = os.path.getsize(path)
            except OSError:
                continue
            if size > MAX_FILE_BYTES:
                continue
            if defaults and ext in DATA_EXT and size > MAX_DATA_BYTES:
                skipped["data"] += 1
                continue
            yield path, ext


TAG_END_RX = re.compile(r"(?<![=\-])>")


def checkbox_tag(lines: list[str], i: int, pos: int) -> str:
    """Текст одного тега с галочкой: от «<» до «>», даже если тег разбит на несколько строк."""
    line = lines[i]
    start = line.rfind("<", 0, pos + 1)
    if start >= 0:
        before = line[start:pos]
    else:
        before = ""
        for j in range(i - 1, max(-1, i - 4), -1):
            k = lines[j].rfind("<")
            if k >= 0:
                before = "\n".join([lines[j][k:]] + lines[j + 1:i]) + "\n" + line[:pos]
                break
    after = "\n".join([line[pos:]] + lines[i + 1:i + 5])
    end = TAG_END_RX.search(after)
    if end:
        after = after[:end.start()]
    return before + after


def is_prechecked(window: str) -> bool:
    for m in CHECKED_RX.finditer(window):
        before = window[:m.start()]
        if before.count("{") > before.count("}"):
            continue  # внутри JS-выражения: className={checked ? …}, {checked && …} — это переменная, не атрибут
        rest = window[m.end():].lstrip()
        if not rest.startswith("="):
            if m.group(1) == "initial":
                continue
            if rest and rest[0] not in "/>" and not re.match(r"[A-Za-z_:@-]", rest):
                continue  # дальше оператор (? && || ) , ;) — это выражение, а не атрибут без значения
            return True  # атрибут без значения: checked / defaultChecked
        val = rest[1:].lstrip()
        if re.match(r"(\{\s*true\s*\}|\"(true|checked)?\"|'(true|checked)?'|True\b|true\b)", val):
            return True
    return False


def scan_code(root: str, user_ex: list[str] | None = None, defaults: bool = True) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    skipped = {"dirs": [], "secret": 0, "user": 0, "tests": 0, "notes": [], "data": 0}
    stats = {"files": 0, "doc_files": [], "doc_routes": [], "doc_links": 0, "doc_links_missing": [],
             "doc_dynamic": [], "doc_links_dynamic": [], "gates": [], "skipped": skipped,
             "excludes": list(user_ex or []), "defaults": defaults}
    linked: dict[str, str] = {}  # адрес документа из ссылки → где ссылка
    mentioned: dict[str, str] = {}  # slug документа, упомянутый строкой в коде (не в ссылке) → где
    for path, ext in iter_files(root, user_ex or [], defaults, skipped):
        rel = os.path.relpath(path, root).replace("\\", "/")
        if stats["files"] and stats["files"] % 500 == 0:
            progress(f"просмотрено файлов: {stats['files']}…")
        if is_doc_page(rel):
            stats["doc_files"].append(rel)
        dp = dyn_route(rel)
        if dp:
            stats["doc_dynamic"].append((dp, rel))
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        lines = text.splitlines()
        stats["files"] += 1
        in_doc = in_str = False  # Python: внутри докстроки / внутри многострочной строки
        if ext in FORM_EXT:
            findings += forms_without_consent(text, rel)
        for i, line in enumerate(lines):
            if len(line) > 2000:
                line = line[:2000]
            if ext == ".py":
                q = line.count('"' * 3) + line.count("'" * 3)
                if in_doc:
                    comment = True
                    in_doc = not q % 2
                elif in_str:
                    comment = False
                    in_str = not q % 2
                elif line.lstrip().startswith(('"' * 3, "'" * 3)):
                    comment, in_doc = True, bool(q % 2)
                else:
                    comment, in_str = bool(COMMENT_RX.match(line)), bool(q % 2)
            elif ext in NOTE_EXT or ext in {".html", ".htm"}:
                comment = bool(MD_COMMENT_RX.match(line))
            else:
                comment = bool(COMMENT_RX.match(line))
            for rule in ([] if comment else RULES):
                exts = rule.get("exts")
                if exts and ext not in exts:
                    continue
                if rule["rx"].search(line):
                    findings.append({"id": rule["id"], "kind": rule["kind"], "title": rule["title"],
                                     "where": f"{rel}:{i + 1}", "snippet": mask(line), "note": rule["note"]})
            spans = []
            for lm in DOC_LINK_RX.finditer(line):
                spans.append(lm.span())
                stats["doc_links"] += 1
                href = lm.group(1).split("#")[0].split("?")[0]
                if href.startswith("/"):
                    linked.setdefault(href.rstrip("/") or "/", f"{rel}:{i + 1}")
            if DOC_ROUTE_RX.search(line):
                stats["doc_routes"].append(f"{rel}:{i + 1}")
            sm = SERVER_DYN_RX.search(line)
            if sm:
                static = [x for x in sm.group(1).strip("/").split("/") if x]
                param = set(re.findall(r"\w+", line[sm.end(1):sm.end()].lower()))
                # '/{project_id}' в роутере с префиксом — не ловушка в корне; '/:slug' и '/{page}' — похоже на неё
                if (static and any(DOC_CONTAINER_RX.search(x) for x in static)) or (not static and param & PAGE_PARAM):
                    stats["doc_dynamic"].append(("/" + "/".join(static) + ("/" if static else ""), f"{rel}:{i + 1}"))
            for qm in QUOTED_SLUG_RX.finditer(line):
                if not any(a <= qm.start() < b for a, b in spans):
                    mentioned.setdefault(qm.group(1).lower().strip("/").rsplit("/", 1)[-1], f"{rel}:{i + 1}")
            if GATE_RX.search(line):
                stats["gates"].append(f"{rel}:{i + 1}")
            cb = CHECKBOX_RX.search(line)
            if cb:
                window = checkbox_tag(lines, i, cb.start())
                if is_prechecked(window):
                    findings.append({
                        "id": "Р5", "kind": "review", "title": "Галочка, отмеченная заранее",
                        "where": f"{rel}:{i + 1}", "snippet": mask(line),
                        "note": "Согласие на обработку ПД или рассылку отмечено заранее — нарушение Р5. Платная "
                                "опция отмечена заранее — О4. Бесплатная опция (тема, «запомнить меня») — не "
                                "нарушение: так и отметь в отчёте."})
    stats["skipped_secret"] = skipped["secret"]
    # Ссылка на документ есть, а страницы или маршрута с таким адресом в коде нет.
    known = " ".join(stats["doc_files"] + stats["doc_routes"]).lower()
    prefixes = sorted({p for p, _ in stats["doc_dynamic"] if p != "/"}, key=len, reverse=True)
    catch_all = next((w for p, w in stats["doc_dynamic"] if p == "/"), None)
    missing: dict[str, list[str]] = {}
    for href, where in sorted(linked.items()):
        slug = href.rsplit("/", 1)[-1].lower()
        if not slug or slug in known:
            continue
        pref = next((p for p in prefixes if href.lower().startswith(p.lower()) or p.lower() in href.lower()), None)
        how = (f"маршрут {pref}" if pref else f"адрес «{slug}» есть в коде ({mentioned[slug]})" if slug in mentioned
               else f"страница-ловушка в корне ({catch_all})" if catch_all else None)
        if how:
            stats["doc_links_dynamic"].append(f"{href} — {how}")
            continue
        stats["doc_links_missing"].append(href)
        missing.setdefault(where, []).append(href)
    for item in stats["doc_links_dynamic"][:10]:
        href, how = item.split(" — ", 1)
        findings.append({"id": "Р2", "kind": "info", "title": "Страница документа собирается динамически (файла нет)",
                         "where": href, "snippet": how,
                         "note": "Страницу строит код сервера или роутер — это нормально, но скрипт не видит, что "
                                 "она открывается и что в ней написано. Проверь адрес на сайте (--url) или в браузере."})
    # Иностранный вход (или крипта), но сервер сам выбирает, что показать, по домену или стране.
    gated = {"В1": "Вход через иностранный сервис", "В3": "Вход через Telegram", "О6": "Криптовалюта в оплате"}
    if stats["gates"] and any(f["id"] in gated and f["kind"] == "bad" for f in findings):
        for f in findings:
            if f["id"] in gated and f["kind"] == "bad":
                f["kind"] = "review"
                f["title"] = gated[f["id"]] + " — но в коде есть условия по домену или стране"
                f["note"] = ("Похоже, сервер сам решает, что показать: на .ru — только российское. Проверь условие "
                             "(места — в находке «Условия по домену или стране») и страницу живого .ru (--url). "
                             "Отключено на .ru, но открыто на .com — статус «частично» [спорно: россиянин может "
                             "зайти и на .com].")
        for where in stats["gates"][:8]:
            findings.append({"id": "В1", "kind": "info", "title": "Условия по домену или стране (могут выбирать способ "
                             "входа или оплаты)", "where": where, "snippet": "",
                             "note": "Сверь, что под этими условиями — кнопки и провайдеры входа."})
    for where, hrefs in missing.items():
        findings.append({"id": "Р2", "kind": "review", "title": "Ссылка на документ ведёт на страницу, которой нет в коде",
                         "where": where, "snippet": ", ".join(hrefs),
                         "note": "Страницы документа нет среди файлов страниц и маршрутов. Если документ живёт "
                                 "в CMS или на другом сервисе — проверь адрес на сайте (--url)."})
    return dedupe(findings), stats


def dedupe(findings: list[dict]) -> list[dict]:
    seen = set()
    out = []
    for f in findings:
        key = (f["id"], f["title"], f["where"])
        if key in seen:
            continue
        seen.add(key)
        out.append(f)
    return out


# ---------------------------------------------------------------- сайт (--url)
def http(url: str, method: str = "GET", limit: int = 2_000_000) -> dict:
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            info = {"status": resp.status, "type": resp.headers.get("Content-Type", ""),
                    "length": resp.headers.get("Content-Length", ""), "url": resp.geturl(), "body": ""}
            if method == "GET":
                info["body"] = resp.read(limit).decode("utf-8", errors="replace")
            return info
    except urllib.error.HTTPError as e:
        return {"status": e.code, "type": e.headers.get("Content-Type", "") if e.headers else "", "length": "",
                "url": url, "body": ""}
    except Exception as e:  # noqa: BLE001 — сеть, SSL, таймаут
        return {"status": 0, "type": "", "length": "", "url": url, "body": "", "error": str(e)[:120]}


DOC_PATHS = ["/privacy", "/privacy-policy", "/policy", "/politika", "/personal-data", "/terms", "/oferta",
             "/offer", "/agreement", "/consent"]
LEAK_PATHS = ["/backup.zip", "/backup.sql", "/db.sql", "/dump.sql", "/database.sql", "/.env", "/.git/config"]


SPA_RX = re.compile(r"<div[^>]+id=['\"](?:root|app|__next|__nuxt|svelte|q-app)['\"][^>]*>\s*</div>|<app-root\b"
                    r"|enable JavaScript|включите JavaScript", re.IGNORECASE)


def visible_text(html: str) -> str:
    body = re.sub(r"<(script|style|noscript|template|svg)\b.*?</\1\s*>", " ", html, flags=re.S | re.I)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()


def scan_url(base: str) -> tuple[list[dict], dict]:
    if not re.match(r"https?://", base):
        base = "https://" + base
    base = base.rstrip("/")
    out: list[dict] = []
    meta = {"base": base, "spa": False}
    progress(f"сайт: главная {base}/")
    home = http(base + "/")
    if home.get("error") or not home["status"]:
        out.append({"id": "—", "kind": "review", "title": "Сайт не открылся", "where": base,
                    "snippet": home.get("error", ""), "note": "Проверь адрес или запусти позже."})
        return out, meta
    html = home["body"]
    meta["spa"] = spa = bool(SPA_RX.search(html)) and len(visible_text(html)) < 400
    # Свои JS-файлы главной: у SPA счётчики живут там, а не в HTML.
    host = urllib.parse.urlsplit(base).netloc
    js = []
    for src in re.findall(r"<script\b[^>]*\bsrc=['\"]([^'\"]+)['\"]", html, re.I):
        u = urllib.parse.urljoin(base + "/", src)
        if urllib.parse.urlsplit(u).netloc == host and u not in js:
            js.append(u)
    seen: set[str] = set()
    for u in js[:5]:
        progress(f"сайт: свой скрипт {u.rsplit('/', 1)[-1][:60]}")
        time.sleep(0.3)
        body = http(u, limit=3_000_000).get("body", "")
        for rule in RULES:
            if rule["id"] in {"Р7", "З6", "В1", "В3"} and rule["title"] not in seen:
                m = rule["rx"].search(body)
                if m:
                    seen.add(rule["title"])
                    extra = (" Найден в JS-файле главной: код грузится в браузер; до «Принять» ли — смотри "
                             "DevTools → Network." if rule["id"] in {"Р7", "З6"} else
                             " Найден в JS-файле главной: код входа есть в сборке; показывается ли кнопка на этом "
                             "домене — смотри страницу входа.")
                    out.append({"id": rule["id"], "kind": rule["kind"], "title": rule["title"], "where": u,
                                "snippet": mask(body[max(0, m.start() - 40): m.end() + 40]),
                                "note": rule["note"] + extra})
    for rule in RULES:
        if rule["id"] in {"В1", "В3", "Р7", "З6", "Р8", "РК5", "РК6"}:
            m = rule["rx"].search(html)
            if m:
                note = rule["note"]
                if rule["id"] in {"Р7", "З6"} and rule["kind"] != "info":
                    note += " Найден в начальном HTML главной: проверь в DevTools, что запроса нет до «Принять»."
                out.append({"id": rule["id"], "kind": rule["kind"], "title": rule["title"], "where": base + "/",
                            "snippet": mask(html[max(0, m.start() - 40): m.end() + 40]), "note": note})
    links = len(DOC_LINK_RX.findall(html))
    if spa:
        out.append({"id": "Р2", "kind": "review", "title": "Не видно без JS: главная — одностраничное приложение (SPA)",
                    "where": base + "/", "snippet": f"текста без JavaScript: {len(visible_text(html))} знаков, "
                                                    f"ссылок на документы: {links}",
                    "note": "Ссылки, формы, кнопки входа и часть счётчиков появляются только после JavaScript — "
                            "скрипт их не видит, и «ничего не нашёл» здесь не значит «нет». Смотри находки по коду "
                            "(этот же скрипт без --url) или открой сайт в браузере. Поисковикам такая главная тоже "
                            "почти пустая (BeSEO, пункт B1)."})
    else:
        out.append({"id": "Р2", "kind": "info" if links else "review", "title": "Ссылки на документы на главной",
                    "where": base + "/", "snippet": f"найдено ссылок: {links}",
                    "note": "Политика и соглашение — ссылки в подвале и у каждой формы."})
    # Сайт, который на любой адрес отвечает 200 (так часто делают SPA), «подтверждает» и несуществующие документы.
    junk = "/berkn-check-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    time.sleep(0.3)
    soft404 = http(base + junk, method="HEAD")["status"] == 200
    meta["soft404"] = soft404
    progress("сайт: адреса документов" + (" (сайт отвечает 200 на любой адрес)" if soft404 else ""))
    if soft404:  # 10 одинаковых «200» ничего не доказывают — одна строка вместо них
        out.append({"id": "Р2", "kind": "review", "title": "Адреса документов не проверить: сайт отвечает 200 на любой "
                    "адрес", "where": base + junk, "snippet": "HTTP 200 на случайный адрес",
                    "note": "Есть ли /privacy, /terms и т. п., по ответу сервера не понять: открой их в браузере или "
                            "смотри маршруты в коде (этот же скрипт без --url)."})
    for p in ([] if soft404 else DOC_PATHS):
        time.sleep(0.3)
        r = http(base + p, method="HEAD")
        if r["status"] == 200:
            out.append({"id": "Р2", "kind": "info", "title": "Страница документа отвечает", "where": base + p,
                        "snippet": f"HTTP {r['status']} {r['type']}", "note": "Открой и сверь с картой данных."})
    progress("сайт: адреса утечки (HEAD, без скачивания)")
    for p in LEAK_PATHS:
        time.sleep(0.3)
        r = http(base + p, method="HEAD")
        if r["status"] == 200:
            html_like = "text/html" in r["type"].lower()
            if html_like and soft404:
                continue  # та же заглушка SPA, что и на случайный адрес
            out.append({"id": "У1", "kind": "review" if html_like else "bad",
                        "title": "Адрес отвечает 200" + (" (HTML — похоже на заглушку)" if html_like else " — ОТКРЫТ"),
                        "where": base + p, "snippet": f"HTTP 200 {r['type']} {r['length']}".strip(),
                        "note": "Содержимое скрипт не скачивал. Если это дамп, .env или .git — это утечка: "
                                "закрой и пройди группу «У»."})
    return out, meta


# ---------------------------------------------------------------- вывод
KIND_MARK = {"bad": "✗", "review": "?", "info": "i"}
KIND_ORDER = {"bad": 0, "review": 1, "info": 2}


def to_markdown(root: str | None, url: str | None, findings: list[dict], stats: dict | None) -> str:
    today = _dt.date.today().isoformat()
    lines = [f"# BeRKN · скрипт · {today}", ""]
    if root:
        lines.append(f"Проект: `{root}` · файлов просмотрено: {stats['files']} · "
                     f"секретных файлов пропущено (не открывались): {stats['skipped_secret']}")
    if url:
        lines.append(f"Сайт: {url} (главная, до 5 своих JS-файлов, адреса документов, 7 адресов утечки — HEAD, без "
                     "скачивания)")
    lines += ["", "Пометки: ✗ — скорее всего нарушение; ? — проверить глазами; i — для карты данных.",
              "Скрипт находит места, но не выносит вердикт. Не юридическая консультация.", ""]
    if root and stats is not None:
        sk = stats["skipped"]
        parts = []
        if sk["dirs"]:
            parts.append("папки " + ", ".join(sk["dirs"][:10]) + (" …" if len(sk["dirs"]) > 10 else ""))
        if sk["tests"]:
            parts.append(f"файлы тестов — {sk['tests']}")
        if sk["notes"]:
            parts.append(f"заметки .md/.txt вне страниц — {len(sk['notes'])} ("
                         + ", ".join(sk["notes"][:5]) + (" …" if len(sk["notes"]) > 5 else "") + ")")
        if sk["data"]:
            parts.append(f"большие файлы данных (.json, .xml, .csv больше 200 КБ) — {sk['data']}")
        if sk["user"]:
            parts.append(f"по --exclude и .berkn/ignore — {sk['user']} файлов")
        if parts:
            lines.append("Не сканировалось: " + "; ".join(parts) + ". Нужно что-то из этого — "
                         + ("убери шаблон из --exclude / .berkn/ignore" if not stats["defaults"]
                            else "--no-default-excludes или свои --exclude") + ".")
        docs = stats["doc_files"] + stats["doc_routes"]
        dyn = sorted({f"{p} ({w})" for p, w in stats["doc_dynamic"]})
        lines.append(f"Страницы документов (файлы страниц и маршруты): {len(docs)}"
                     + (f" ({', '.join(docs[:8])}{' …' if len(docs) > 8 else ''})" if docs else
                        (" — файлов нет, но есть динамические маршруты (ниже)" if dyn else
                         " — не нашёл: проверь Р2–Р4 вручную (документы могут быть в CMS)")
                        + ("; на сайте — смотри раздел Р2 ниже" if url else "; есть сайт — добавь --url")))
        if dyn:
            lines.append("Динамические маршруты (страницы собирает код, скрипт их текста не видит): "
                         + ", ".join(dyn[:6]) + (" …" if len(dyn) > 6 else ""))
        lines.append(f"Ссылок на документы в коде: {stats['doc_links']}"
                     + (f", из них ведут в никуда: {', '.join(stats['doc_links_missing'])}"
                        if stats["doc_links_missing"] else ""))
        lines.append("")
    groups: dict[tuple, list[dict]] = {}
    for f in findings:
        groups.setdefault((f["id"], f["kind"], f["title"]), []).append(f)
    lines += ["## Сводка", "", "| ID | | Что | Мест |", "|---|---|---|---|"]
    keys = sorted(groups, key=lambda k: (KIND_ORDER[k[1]], k[0]))
    for k in keys:
        lines.append(f"| {k[0]} | {KIND_MARK[k[1]]} | {k[2]} | {len(groups[k])} |")
    if not keys:
        lines.append("| — | | Ничего не нашёл. Это не значит «всё в порядке»: пройди аудит. | 0 |")
    lines += ["", "## Где", ""]
    for k in keys:
        items = groups[k]
        lines.append(f"### {k[0]} {KIND_MARK[k[1]]} {k[2]}")
        lines.append(f"_{items[0]['note']}_")
        for f in items[:15]:
            lines.append(f"- `{f['where']}`" + (f" — `{f['snippet']}`" if f["snippet"] else ""))
        if len(items) > 15:
            lines.append(f"- … и ещё {len(items) - 15}")
        lines.append("")
    lines += ["## Что скрипт не проверяет", "",
              "Тексты документов, цели и сроки, основания обработки, уведомления в РКН, домен, реальные запросы "
              "счётчиков до согласия (смотри DevTools), что именно уходит в ИИ-API, содержимое страниц, которые "
              "собирает JavaScript или код сервера. Это — этап аудита."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:  # UTF-8 и построчный вывод: кириллица не ломается в Windows, прогресс виден даже в файле
            stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)  # type: ignore[attr-defined]
        except Exception:  # noqa: BLE001
            pass
    parser = argparse.ArgumentParser(
        prog="rkn_scan.py",
        description="BeRKN: бесплатная проверка проекта по закону РФ (персональные данные, вход, реклама) "
                    "без ИИ. Находки — с ID пунктов чек-листа BeRKN. Файлы .env и ключи не открываются.",
        epilog="Примеры: python scripts/rkn_scan.py .   |   python scripts/rkn_scan.py . --url example.ru "
               "--out .berkn/scan.md   |   --url — только для своего сайта.")
    parser.add_argument("path", nargs="?", default=None, help="папка проекта (по умолчанию — текущая)")
    parser.add_argument("--url", help="адрес своего сайта: главная, страницы документов, 7 адресов утечки (HEAD)")
    parser.add_argument("--json", action="store_true", help="вывод в JSON вместо Markdown")
    parser.add_argument("--out", help="записать результат в файл (UTF-8), например .berkn/scan.md")
    parser.add_argument("--exclude", action="append", default=[], metavar="ШАБЛОН",
                        help="не сканировать: имя папки или файла («drafts», «SEO.md») или путь со * («content/old/*»); "
                             "можно несколько раз. Шаблоны из .berkn/ignore добавляются сами")
    parser.add_argument("--no-default-excludes", action="store_true",
                        help="сканировать и docs, tests, заметки .md — всё, что по умолчанию пропускается")
    parser.add_argument("--version", action="version", version=f"BeRKN rkn_scan {VERSION}")
    args = parser.parse_args(argv)

    root = None
    findings: list[dict] = []
    stats = None
    if args.path is not None or not args.url:
        root = os.path.abspath(args.path or ".")
        if not os.path.isdir(root):
            parser.error(f"нет такой папки: {root}")
        user_ex = args.exclude + load_ignore(root)
        progress(f"код: {root}" + (f" · исключения: {', '.join(user_ex)}" if user_ex else ""))
        findings, stats = scan_code(root, user_ex, not args.no_default_excludes)
        progress(f"код: просмотрено файлов {stats['files']}, находок {len(findings)}")
    if args.url:
        site, meta = scan_url(args.url)
        findings += site
        host = urllib.parse.urlsplit(meta["base"]).netloc.lower()
        code_v1 = root and any(f["id"] == "В1" and f["kind"] != "info" and not f["where"].startswith("http")
                               for f in findings)
        live_v1 = any(f["id"] == "В1" and f["where"].startswith(meta["base"]) for f in site)
        if code_v1 and not live_v1 and not meta["spa"] and host.endswith((".ru", ".su", ".рф", ".xn--p1ai")):
            findings.append({"id": "В1", "kind": "info", "title": "На главной российского домена кнопок иностранного "
                             "входа не видно, хотя в коде они есть", "where": meta["base"] + "/", "snippet": "",
                             "note": "Похоже, на .ru они выключены. Проверь саму страницу входа на .ru — тогда В1 на этом "
                                     "домене ✓ или «частично»."})

    if args.json:
        result = json.dumps({"version": VERSION, "date": _dt.date.today().isoformat(), "path": root,
                             "url": args.url, "stats": stats, "findings": findings}, ensure_ascii=False, indent=1)
    else:
        result = to_markdown(root, args.url, findings, stats)

    if args.out:
        out_dir = os.path.dirname(os.path.abspath(args.out)) or "."
        os.makedirs(out_dir, exist_ok=True)
        ignore = os.path.join(out_dir, ".gitignore")
        if os.path.basename(out_dir) == ".berkn" and not os.path.exists(ignore):
            with open(ignore, "w", encoding="utf-8", newline="\n") as fh:  # папка игнорирует сама себя: в git не попадёт
                fh.write("*\n")
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(result)
        print(f"Готово: {args.out} · находок: {len(findings)}")
    else:
        print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
