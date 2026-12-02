#!/usr/bin/env python3
"""BeRKN · rkn_scan.py — бесплатная проверка проекта по закону РФ без ИИ и без токенов.

Ищет в коде места, которые важны для закона о персональных данных, рекламе и входе на сайт:
кнопки входа через Google / Apple / Telegram, счётчики, зарубежные базы и сервисы, вызовы ИИ-API,
заранее отмеченные галочки, формы без галочки согласия, страницы документов, рекламу и партнёрские ссылки,
автоплатежи, криптовалюту, обещания дохода. Каждая находка — с ID пункта чек-листа BeRKN
(knowledge/checklist/INDEX.md).

Скрипт находит места, а не выносит вердикт: вывод делает агент-аудитор или человек.
Файлы .env, ключи и другие секреты скрипт не открывает. Только стандартная библиотека Python 3.10+.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "0.1.0"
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


def mask(text: str) -> str:
    """Обрезает строку и маскирует длинные токены, похожие на ключи."""
    text = re.sub(r"\s+", " ", text.strip())
    text = TOKEN_RX.sub(lambda m: m.group(0)[:4] + "…", text)
    return text[:140] + ("…" if len(text) > 140 else "")


def iter_files(root: str):
    skipped_secret = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".env")]
        for name in filenames:
            if name in SKIP_FILES:
                continue
            if SECRET_NAME.search(name):
                skipped_secret += 1
                continue
            ext = os.path.splitext(name)[1].lower()
            if ext not in TEXT_EXT:
                continue
            path = os.path.join(dirpath, name)
            try:
                if os.path.getsize(path) > MAX_FILE_BYTES:
                    continue
            except OSError:
                continue
            yield path, ext
    iter_files.skipped_secret = skipped_secret  # type: ignore[attr-defined]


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
        rest = window[m.end():].lstrip()
        if not rest.startswith("="):
            if m.group(1) == "initial":
                continue
            return True  # атрибут без значения: checked / defaultChecked
        val = rest[1:].lstrip()
        if re.match(r"(\{\s*true\s*\}|\"(true|checked)?\"|'(true|checked)?'|True\b|true\b)", val):
            return True
    return False


def scan_code(root: str) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    stats = {"files": 0, "doc_files": [], "doc_routes": [], "doc_links": 0, "doc_links_missing": []}
    linked: dict[str, str] = {}  # адрес документа из ссылки → где ссылка
    for path, ext in iter_files(root):
        rel = os.path.relpath(path, root).replace("\\", "/")
        if is_doc_page(rel):
            stats["doc_files"].append(rel)
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        lines = text.splitlines()
        stats["files"] += 1
        if ext in FORM_EXT:
            findings += forms_without_consent(text, rel)
        for i, line in enumerate(lines):
            if len(line) > 2000:
                line = line[:2000]
            for rule in RULES:
                exts = rule.get("exts")
                if exts and ext not in exts:
                    continue
                if rule["rx"].search(line):
                    findings.append({"id": rule["id"], "kind": rule["kind"], "title": rule["title"],
                                     "where": f"{rel}:{i + 1}", "snippet": mask(line), "note": rule["note"]})
            for lm in DOC_LINK_RX.finditer(line):
                stats["doc_links"] += 1
                href = lm.group(1).split("#")[0].split("?")[0]
                if href.startswith("/"):
                    linked.setdefault(href.rstrip("/") or "/", f"{rel}:{i + 1}")
            if DOC_ROUTE_RX.search(line):
                stats["doc_routes"].append(f"{rel}:{i + 1}")
            cb = CHECKBOX_RX.search(line)
            if cb:
                window = checkbox_tag(lines, i, cb.start())
                if is_prechecked(window):
                    findings.append({
                        "id": "Р5", "kind": "review", "title": "Галочка, отмеченная заранее",
                        "where": f"{rel}:{i + 1}", "snippet": mask(line),
                        "note": "Если это согласие (Р5) или платная опция (О4) — так нельзя: "
                                "ни одна галочка не отмечена заранее."})
    stats["skipped_secret"] = getattr(iter_files, "skipped_secret", 0)
    # Ссылка на документ есть, а страницы или маршрута с таким адресом в коде нет.
    known = " ".join(stats["doc_files"] + stats["doc_routes"]).lower()
    missing: dict[str, list[str]] = {}
    for href, where in sorted(linked.items()):
        slug = href.rsplit("/", 1)[-1].lower()
        if slug and slug not in known:
            stats["doc_links_missing"].append(href)
            missing.setdefault(where, []).append(href)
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
        with urllib.request.urlopen(req, timeout=12) as resp:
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


def scan_url(base: str) -> list[dict]:
    if not re.match(r"https?://", base):
        base = "https://" + base
    base = base.rstrip("/")
    out: list[dict] = []
    home = http(base + "/")
    if home.get("error") or not home["status"]:
        out.append({"id": "—", "kind": "review", "title": "Сайт не открылся", "where": base,
                    "snippet": home.get("error", ""), "note": "Проверь адрес или запусти позже."})
        return out
    html = home["body"]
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
    out.append({"id": "Р2", "kind": "info" if links else "review", "title": "Ссылки на документы на главной",
                "where": base + "/", "snippet": f"найдено ссылок: {links}",
                "note": "Политика и соглашение — ссылки в подвале и у каждой формы."})
    for p in DOC_PATHS:
        time.sleep(0.3)
        r = http(base + p, method="HEAD")
        if r["status"] == 200:
            out.append({"id": "Р2", "kind": "info", "title": "Страница документа отвечает", "where": base + p,
                        "snippet": f"HTTP {r['status']} {r['type']}", "note": "Открой и сверь с картой данных."})
    for p in LEAK_PATHS:
        time.sleep(0.3)
        r = http(base + p, method="HEAD")
        if r["status"] == 200:
            html_like = "text/html" in r["type"].lower()
            out.append({"id": "У1", "kind": "review" if html_like else "bad",
                        "title": "Адрес отвечает 200" + (" (HTML — похоже на заглушку)" if html_like else " — ОТКРЫТ"),
                        "where": base + p, "snippet": f"HTTP 200 {r['type']} {r['length']}".strip(),
                        "note": "Содержимое скрипт не скачивал. Если это дамп, .env или .git — это утечка: "
                                "закрой и пройди группу «У»."})
    return out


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
        lines.append(f"Сайт: {url} (только главная, адреса документов и 7 адресов утечки, без скачивания)")
    lines += ["", "Пометки: ✗ — скорее всего нарушение; ? — проверить глазами; i — для карты данных.",
              "Скрипт находит места, но не выносит вердикт. Не юридическая консультация.", ""]
    if root and stats is not None:
        docs = stats["doc_files"] + stats["doc_routes"]
        lines.append(f"Страницы документов (файлы страниц и маршруты): {len(docs)}"
                     + (f" ({', '.join(docs[:8])}{' …' if len(docs) > 8 else ''})" if docs else
                        " — не нашёл: проверь Р2–Р4 вручную (документы могут быть в CMS)"
                        + ("; на сайте — смотри раздел Р2 ниже" if url else "; есть сайт — добавь --url")))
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
            lines.append(f"- `{f['where']}` — `{f['snippet']}`")
        if len(items) > 15:
            lines.append(f"- … и ещё {len(items) - 15}")
        lines.append("")
    lines += ["## Что скрипт не проверяет", "",
              "Тексты документов, цели и сроки, основания обработки, уведомления в РКН, домен, реальные запросы "
              "счётчиков до согласия (смотри DevTools), что именно уходит в ИИ-API. Это — этап аудита."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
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
    parser.add_argument("--version", action="version", version=f"BeRKN rkn_scan {VERSION}")
    args = parser.parse_args(argv)

    root = None
    findings: list[dict] = []
    stats = None
    if args.path is not None or not args.url:
        root = os.path.abspath(args.path or ".")
        if not os.path.isdir(root):
            parser.error(f"нет такой папки: {root}")
        findings, stats = scan_code(root)
    if args.url:
        findings += scan_url(args.url)

    if args.json:
        result = json.dumps({"version": VERSION, "date": _dt.date.today().isoformat(), "path": root,
                             "url": args.url, "stats": stats, "findings": findings}, ensure_ascii=False, indent=1)
    else:
        result = to_markdown(root, args.url, findings, stats)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(result)
        print(f"Готово: {args.out} · находок: {len(findings)}")
    else:
        print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
