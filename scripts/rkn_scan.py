#!/usr/bin/env python3
"""BeRKN · rkn_scan.py — a free check of a project against Russian law, without AI and without tokens.

Searches the code for places that matter for the personal data law, advertising and site login:
login buttons through Google / Apple / Telegram, counters, foreign databases and services, forms and tables
of foreign services (Google Forms, Google Таблицы, Notion, CRM), AI API calls,
pre-checked checkboxes, forms without a consent checkbox, document pages, advertising and affiliate links,
auto-payments, cryptocurrency, income promises. Every finding comes with the ID of a BeRKN checklist item
(knowledge/checklist/INDEX.md).

The script finds places, it does not give a verdict: the conclusion is drawn by the auditor agent or a person.
The script does not open .env files, keys and other secrets. Python 3.10+ standard library only.

NOT scanned by default (otherwise a third of findings are false): documentation, test and notes folders
(docs, tests, __tests__, e2e, fixtures, examples, stories, notes ...), dot service folders (.github,
.planning ...; except .well-known), generated files (output, logs, tmp), .json/.xml/.csv data files over 200 KB,
test files (*.test.*, *.spec.*,
test_*.py) and notes: .md, .mdx and .txt outside page folders (pages, content, app, blog, public ...) and without
front matter. A docs folder with an index.html inside is a site, so it is scanned. Your own exclusions: the --exclude flag
(can be repeated) or the .berkn/ignore file in the project root: one pattern per line, # is a comment.
A pattern without "/" and "*" is a folder or file name anywhere («drafts», «SEO.md»), otherwise a path from the root
(«content/old/*», «*.draft.md»). To restore everything as it was: --no-default-excludes. What was skipped is at the start of the output.

Comments and docstrings (#, //, /* */, triple quotes in Python) are not counted as findings: they are not code.
If login has a condition by domain or country (on .ru only the Russian one), login through Google and Telegram
is downgraded from ✗ to «!» (check by eye); the same for crypto at payment. A condition at another function (database
by region, statistics) does not downgrade login: it is not about it. The places of conditions are a separate finding.

Not everything is visible: document pages built by server code (route /legal/[slug], app.get('/:page')) are
marked by the script as «динамический маршрут», so check them on the site (--url). An SPA site without JavaScript is empty:
links, forms and counters on it are not seen by the script, and it says so: «не видно без JS» (it also looks for counters
in the home page's own JS files). A login button hidden in the markup (class="hide", hidden, display:none) is not ✗:
whether JavaScript shows it can be seen only on the login page.

With a site it is read-only: GET and HEAD, no login and no forms. Several sites (.ru and .com): --url several times
in one run, the code is scanned once. A separate public page or a public API address: --page.

The script turns on UTF-8 and unbuffered output itself (PYTHONIOENCODING and python -u are not needed); it prints
progress to stderr as lines «· …» (in PowerShell 5.1 do not add 2>&1, the lines would turn red although everything is
fine). Exit code is 0 even with findings: a finding is not a script error; 2 means wrong arguments.
"""

from __future__ import annotations

import argparse
import bisect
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

VERSION = "0.3.0"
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
# Not scanned by default: these are not pages and not code a user sees. On the first real
# project, docs, tests and notes gave ~65 false findings out of 209.
DEFAULT_EXCLUDE_DIRS = {
    "docs", "doc", "documentation", "wiki", "tests", "test", "__tests__", "spec", "specs", "e2e", "cypress",
    "playwright", "fixtures", "__fixtures__", "__mocks__", "mocks", "examples", "example", "stories", "storybook",
    ".storybook", "notes", "journal", "diary", "drafts", "archive", ".github", ".planning", "planning",
    "заметки", "дневник", "документация", "черновики", "архив",
    # generated and working files: results, logs, temp files
    "output", "outputs", "logs", "log", "tmp", "temp", "generated", "__generated__", "__snapshots__", "snapshots",
}
DATA_EXT = {".json", ".xml", ".txt", ".csv", ".yaml", ".yml"}
MAX_DATA_BYTES = 200_000  # .json over 200 KB is a data dump, not code and not settings
TEST_FILE_RX = re.compile(r"\.(test|spec|stories|e2e|cy)\.\w+$|^test_.*\.py$|_test\.(py|go|js|ts)$|\.snap$", re.I)
NOTE_EXT = {".md", ".mdx", ".txt"}
# Folders where .md and .txt are site pages, not notes.
CONTENT_DIRS = {"pages", "content", "app", "routes", "posts", "_posts", "blog", "articles", "public", "static",
                "site", "www", "html", "legal", "_pages", "templates", "views"}
# Secret files: never opened at all.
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

# kind: bad = most likely a violation; review = check by eye; info = for the data map
RULES: list[dict] = [
    # --- Login (КоАП 13.55)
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
     "re": r"id\.vk\.(com|ru)|@vkid/sdk|oauth\.vk\.(com|ru)|login\.vk\.(com|ru)|oauth\.yandex\.(ru|com)"
           r"|passport\.yandex|YaAuthSuggest|yandex-id|esia\.gosuslugi\.ru|ЕСИА|Госуслуг",
     "flags": 0, "note": "Разрешённые способы — хорошо. Проверь, что иностранных рядом нет."},
    # --- Counters and cookies
    {"id": "Р7", "kind": "review", "title": "Российский счётчик (Метрика, VK) — грузится ли только после согласия?",
     # ym( only lowercase and with a counter number: «function Ym(e)» in a bundle is not Metrika
     "re": r"mc\.yandex\.(ru|com)|(?-i:\bym\(\s*(?:\d|[\w.]*(?:id|ID|Id|counter|COUNTER)))|yandex[-_]?metri[ck]a"
           r"|top-fwz1\.mail\.ru|\b_tmr\b|vk\.com/rtrg|top\.mail\.ru|counter\.yadro\.ru|liveinternet\.ru",
     "flags": re.IGNORECASE, "note": "Счётчик — только после «Принять» в баннере [спорно: прямой нормы нет]."},
    {"id": "З6", "kind": "bad", "title": "Зарубежный счётчик или пиксель (Google Analytics, Meta и т. п.)",
     "re": r"googletagmanager\.com|google-analytics\.com|\bgtag\(|\bga\(\s*['\"]|connect\.facebook\.net|\bfbq\("
           r"|static\.hotjar\.com|clarity\.ms|cdn\.segment\.com|mixpanel|amplitude\.com|@amplitude/|posthog"
           r"|plausible\.io|analytics\.tiktok\.com|snap\.licdn\.com|static\.ads-twitter\.com|@vercel/analytics"
           r"|@vercel/speed-insights|heapanalytics|fullstory|logrocket",
     "flags": re.IGNORECASE,
     "note": "Данные посетителей уходят на зарубежные серверы — передача за рубеж (ст. 12), а по строгому "
             "толкованию и сбор в зарубежную базу (ч. 5 ст. 18 в ред. 23-ФЗ) [спорно: прямой позиции РКН нет]. "
             "PostHog и Plausible на своём сервере в РФ — другое дело."},
    {"id": "Р7", "kind": "info", "title": "Баннер cookie / согласие на cookie",
     "re": r"cookie[-_ ]?(consent|banner)|CookieConsent|cookieconsent|react-cookie-consent|vanilla-cookieconsent"
           r"|\bklaro\b|onetrust|cookiebot|согласие на (использование )?(файлов )?cookie"
           r"|мы используем (файлы )?cookie|we use cookies",
     "flags": re.IGNORECASE, "no_doc_pages": True,  # «7. Файлы cookie» in the policy text is not a banner
     "note": "Баннер есть. Проверь, что счётчики ждут «Принять»."},
    # --- Databases and services abroad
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
     # Not bare «sendgrid» and «whatsapp»: those are words in prompts and in the key-search regex, not sending
     "re": r"api\.sendgrid\.com|smtp\.sendgrid\.net|@sendgrid/|import sendgrid|from sendgrid|sendgrid_api_key"
           r"|api\.mailgun|mailgun\.org|resend\.com|from ['\"]resend['\"]|postmarkapp|mailchimp|mandrillapp"
           r"|sparkpost|\bbrevo\b|sendinblue|mailjet|@aws-sdk/client-ses|email-smtp\.[\w-]+\.amazonaws\.com"
           r"|\bboto3\.client\(\s*['\"]ses|smtp\.gmail\.com|smtp\.office365\.com|smtp-mail\.outlook\.com"
           r"|\bloops\.so|convertkit|klaviyo|customer\.io|twilio|vonage|nexmo|messagebird|graph\.facebook\.com"
           r"|api\.whatsapp\.com|whatsapp-web\.js|@whiskeysockets/baileys|whatsapp[-_ ]?(business|cloud)[-_ ]?api"
           r"|green-api\.com|wazzup24",
     "flags": re.IGNORECASE,
     "note": "Почта и телефон клиента уходят за рубеж — это трансграничная передача (ст. 12). Сообщения клиенту — см. З7."},
    {"id": "З3", "kind": "review", "title": "Зарубежный сервис ошибок, входа или хранения файлов",
     "re": r"sentry\.io|@sentry/|datadoghq|newrelic|bugsnag|\brollbar\b|clerk\.(com|dev)|@clerk/|auth0\.com|@auth0/"
           r"|stytch|kinde\.com|workos|supertokens\.io|magic\.link|descope|s3\.amazonaws\.com|@aws-sdk/client-s3"
           r"|cloudinary|uploadthing|imagekit\.io|backblazeb2|storage\.googleapis\.com",
     "flags": re.IGNORECASE,
     "note": "Если туда уходят почта, имя, IP или файлы пользователей — это передача за рубеж."},
    {"id": "З3", "kind": "review", "title": "Зарубежное облако, рендер или серверные функции (AWS, Vercel, Modal …)",
     "re": r"\bboto3\b|(?<!s3\.)(?<!rds\.)amazonaws\.com|@aws-sdk/(?!client-(s3|ses)\b)|\baws_region\b"
           r"|@remotion/lambda|remotion[-_]lambda|lambda\.invoke|api\.vercel\.com|\bvercel_token\b|@vercel/sandbox"
           r"|@vercel/functions|\bimport modal\b|\bfrom modal import\b|modal\.run\b|\bmodal_token|api\.runpod\.ai"
           r"|\brunpod\b|fly\.io/|api\.fly\.io|digitaloceanspaces\.com|api\.digitalocean\.com|hetzner\.cloud"
           r"|azurewebsites\.net|blob\.core\.windows\.net|cloudfunctions\.net|run\.app\b|workers\.dev\b",
     "flags": re.IGNORECASE,
     "note": "Если туда уходят файлы, голос, тексты или почта пользователей — это передача за рубеж (ст. 12) и строка "
             "в карте данных со страной. Регион (eu-central-1 и т. п.) — это страна сервера, не Россия."},
    {"id": "З3", "kind": "review", "title": "Шрифты или скрипты с зарубежного сервера (Google Fonts, CDN)",
     "re": r"fonts\.googleapis\.com|fonts\.gstatic\.com|ajax\.googleapis\.com|cdnjs\.cloudflare\.com"
           r"|cdn\.jsdelivr\.net|unpkg\.com|use\.typekit\.net|kit\.fontawesome\.com",
     "flags": re.IGNORECASE,
     "note": "Браузер посетителя сам идёт на зарубежный сервер, и тот получает IP-адрес [спорно: IP — ПД или нет]. "
             "Проще всего — положить шрифт или скрипт на свой сервер."},
    {"id": "З3", "kind": "info", "title": "Российская почта или SMS",
     "re": r"unisender|sendsay|dashamail|notisend|smtp\.yandex\.ru|smtp\.mail\.ru|mailganer|sms\.ru|smsc\.ru"
           r"|smsaero|devino|exolve",
     "flags": re.IGNORECASE, "note": "Хорошо. Это обработчик по поручению — назови его в политике."},
    # --- Customer data in third-party forms, tables and CRM. Only addresses and calls: the words «Notion» and «Typeform» in
    # text and links to a Google Document are not a finding. Airtable is already caught by З1.
    {"id": "З8", "kind": "bad", "title": "Форма зарубежного сервиса (Google Forms, Typeform, Formspree …)",
     "re": r"docs\.google\.com/forms|\bforms\.gle/|\btypeform\.com/to/|embed\.typeform\.com|@typeform/embed"
           r"|\btally\.so/(?:r|embed|forms|widgets)\b|\bjotform\.com/(?:jsform|form|\d)|hsforms\.(?:net|com)"
           r"|forms\.office\.com|forms\.cloud\.microsoft|formspree\.io|getform\.io|formsubmit\.co"
           r"|web3forms\.com",
     "flags": re.IGNORECASE,
     "note": "Ответы людей сразу пишутся на зарубежный сервер. Есть имя, телефон или почта россиян — это как база за "
             "рубежом (ч. 5 ст. 18). Анонимный опрос без таких полей — не нарушение. Замена: своя форма или "
             "российский сервис форм."},
    {"id": "З8", "kind": "review", "title": "Зарубежная таблица, диск или CRM (Google Таблицы, Notion, HubSpot …)",
     "re": r"sheets\.googleapis\.com|docs\.google\.com/spreadsheets|googleapis\.com/auth/(?:spreadsheets|drive)"
           r"|googleapis\.com/(?:upload/)?drive/|\bgoogle\.(?:sheets|drive)\(|@googleapis/(?:sheets|drive)\b"
           r"|\bbuild\(\s*['\"](?:sheets|drive)['\"]|\bgspread\b|\bpygsheets\b|\bgoogle-spreadsheet\b"
           r"|script\.google\.com/macros|api\.notion\.com|@notionhq/client|\bnotion_client\b"
           r"|api\.hubapi\.com|@hubspot/api-client|api\.pipedrive\.com|\bjsforce\b|\.my\.salesforce\.com"
           r"|zohoapis\.com|api\.trello\.com|hooks\.zapier\.com|hook\.(?:eu|us)\d\.make\.com",
     "flags": re.IGNORECASE,
     "note": "Что туда уходит? Имена, телефоны, почты клиентов — данные россиян за рубежом (З8) [спорно: считать ли "
             "один файл базой]. Только цены, тексты сайта или твои цифры — передавать нечего."},
    # --- AI
    {"id": "ИИ1", "kind": "review", "title": "Вызов зарубежного ИИ-API",
     "re": r"api\.openai\.com|from openai import|import openai\b|require\(\s*['\"]openai['\"]\s*\)|from ['\"]openai['\"]"
           r"|@anthropic-ai/sdk|api\.anthropic\.com|import anthropic\b|from anthropic import"
           r"|generativelanguage\.googleapis\.com|@google/generative-ai|@google/genai|google\.generativeai"
           r"|aiplatform\.googleapis|api\.mistral\.ai|@mistralai|api\.groq\.com|groq-sdk|openrouter\.ai"
           r"|api\.deepseek\.com|api\.together\.xyz|api\.replicate\.com|replicate\.com/v1|api\.x\.ai"
           r"|api\.perplexity\.ai|api\.cohere|cohere-ai|api\.elevenlabs\.io|api\.fireworks\.ai"
           r"|@ai-sdk/(openai|anthropic|google|mistral|groq|xai|deepseek)"
           # speech transcription and generation: a person's voice is personal data too
           r"|api\.deepgram\.com|@deepgram/sdk|\bfrom deepgram import|api\.assemblyai\.com|\bimport assemblyai\b"
           r"|asr\.api\.speechmatics\.com|speechmatics\.com/v\d|api\.soniox\.com|gladia\.io|api\.rev\.ai"
           r"|fal\.run|queue\.fal\.run|@fal-ai/|api\.stability\.ai|api\.runwayml\.com|api\.lumalabs\.ai"
           r"|api-inference\.huggingface\.co|router\.huggingface\.co",
     "flags": re.IGNORECASE,
     "note": "Какие поля уходят в запрос? Имя, почта, телефон, переписка, голос — трансграничная передача ПД."},
    {"id": "ИИ4", "kind": "info", "title": "Российская модель (YandexGPT, GigaChat)",
     "re": r"llm\.api\.cloud\.yandex\.net|foundationModels|yandexgpt|gigachat|ngw\.devices\.sberbank\.ru",
     "flags": re.IGNORECASE, "note": "Передачи за рубеж нет, но провайдер — обработчик по поручению."},
    # --- Payment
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
     # Not any api.telegram.org: an error bot to the owner and login via a bot are not yet a bot product
     "re": r"\btelegraf\b|\bgrammy\b|\baiogram\b|python-telegram-bot|\btelebot\b|node-telegram-bot-api"
           r"|telegram-web-app\.js|@twa-dev|@telegram-apps|@tma\.js|initDataUnsafe|WebApp\.initData|setWebhook"
           r"|web_app_data",
     "flags": 0, "note": "Пройди необязательную группу «Т» (knowledge/checklist/8-telegram.md)."},
    {"id": "З7", "kind": "info", "title": "Сообщения через Telegram Bot API (уведомления, бот)",
     "re": r"api\.telegram\.org/bot|\b(bot|telegram|tg)\w*\.(send_?message|send_?document|send_?photo)\b",
     "flags": re.IGNORECASE,
     "note": "Уведомления владельцу (ошибки, оплаты) — передавать нечего. Сообщения людям (chat_id, имя, файлы "
             "клиента) — передача ПД в Telegram, это З7. Продукт — бот или Mini App — смотри Т1."},
    {"id": "Т10", "kind": "review", "title": "Оплата Telegram Stars",
     "re": r"['\"]XTR['\"]|currency\s*[:=]\s*['\"]XTR|sendInvoice|createInvoiceLink|answerPreCheckoutQuery"
           r"|successful_payment",
     "flags": 0, "note": "Stars выводят в TON — вопрос к юристу до запуска платного."},
    # --- Advertising and texts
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
    # --- Documents, requisites, consents
    {"id": "Р8", "kind": "info", "title": "Реквизиты на сайте (ИНН, ОГРН, НПД)",
     "re": r"\bИНН\b|\bОГРНИП\b|\bОГРН\b|плательщик\w* НПД|налог\w* на профессиональный доход",
     "flags": 0, "exts": CONTENT_EXT, "note": "Реквизиты нашлись. Проверь, что это не выдуманные цифры."},
    {"id": "Р5", "kind": "info", "title": "Похоже, факт согласия пишется в базу",
     "re": r"consent_?log|consent(ed)?_?(at|ver|version|date|ts|time)\b|terms_?version|policy_?version|accepted_?at"
           r"|agreed_?at",
     "flags": re.IGNORECASE, "note": "Хорошо. Проверь: кто, когда, какая версия текста."},
    {"id": "Р6", "kind": "info", "title": "Отписка от рассылок",
     "re": r"unsubscribe|отписаться|List-Unsubscribe", "flags": re.IGNORECASE,
     "note": "Ссылка «отписаться» нужна в каждом рекламном письме."},
    {"id": "У3", "kind": "info", "title": "Удаление аккаунта",
     "re": r"delete_?account|deleteUser|удалить аккаунт|удаление аккаунта|account deletion",
     "flags": re.IGNORECASE, "note": "По достижении цели данные уничтожают в течение 30 дней (ч. 4 ст. 21 152-ФЗ)."},
]

# Speed: a regex with IGNORECASE and a hundred variants is slow on every line. So for each rule we first take
# the words without which no match is possible («api.openai.com», «yookassa») and search for them with a plain
# substring search in the file (tens of times faster). If none is present, the rule is not applied to the file.
try:  # internal regex parser: re._parser in 3.11+, sre_parse in 3.10
    import re._parser as _sre_parse  # type: ignore[import-not-found]
    from re import _constants as _sre_c  # type: ignore[attr-defined]
except ImportError:  # pragma: no cover
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            import sre_constants as _sre_c  # type: ignore[no-redef]
            import sre_parse as _sre_parse  # type: ignore[no-redef]
    except ImportError:
        _sre_parse = None  # type: ignore[assignment]


def _required(sub) -> frozenset[str] | None:
    """Strings at least one of which is in any match; None means no guarantee."""
    best: frozenset[str] | None = None
    run: list[str] = []

    def take(c: frozenset[str] | None) -> None:
        nonlocal best
        if c and (best is None or min(map(len, c)) > min(map(len, best))):
            best = c

    def flush() -> None:
        if run:
            take(frozenset(["".join(run).lower()]))
            run.clear()

    def pure(s) -> str | None:  # subpattern of letters only is a string
        chars = [chr(a) for o, a in s.data if o == _sre_c.LITERAL]
        return "".join(chars) if len(chars) == len(s.data) else None

    repeats = {getattr(_sre_c, n) for n in ("MAX_REPEAT", "MIN_REPEAT", "POSSESSIVE_REPEAT") if hasattr(_sre_c, n)}
    for op, av in sub.data:
        if op == _sre_c.LITERAL:
            run.append(chr(av))
            continue
        if op == _sre_c.BRANCH and run:  # «\.(?:ru|su)»: the parser factors out the common dot, so we glue it back
            alts = [pure(b) for b in av[1]]
            if all(a is not None for a in alts):
                take(frozenset(("".join(run) + a).lower() for a in alts))
        flush()
        if op == _sre_c.SUBPATTERN:
            take(_required(av[-1]))
        elif op == _sre_c.BRANCH:
            parts = [_required(b) for b in av[1]]
            if all(parts):
                take(frozenset().union(*parts))
        elif op in repeats and av[0] >= 1:
            take(_required(av[2]))
        elif op == getattr(_sre_c, "ATOMIC_GROUP", None):
            take(_required(av))
    flush()
    return best


def anchors(pattern: str, flags: int = 0) -> frozenset[str] | None:
    """Anchor words of a rule (lowercase), or None if they cannot be derived; then the rule is always checked."""
    if _sre_parse is None:
        return None
    try:
        req = _required(_sre_parse.parse(pattern, flags))
    except Exception:  # noqa: BLE001 - the parser is internal and may change between Python versions
        return None
    return req if req and min(map(len, req)) >= 3 else None


def may_match(anchor_set: frozenset[str] | None, low: str) -> bool:
    return anchor_set is None or any(a in low for a in anchor_set)


for _r in RULES:
    _r["rx"] = re.compile(_r["re"], _r.get("flags", 0))
    _r["anchors"] = anchors(_r["re"], _r.get("flags", 0))

DOC_WORDS = (r"privacy|politika|policy|personal[-_]?data|personaln|konfidenc|polzovatel|terms|oferta|offer"
             r"|agreement|soglashenie|consent|soglasie|refund|vozvrat|usloviya|rekvizit|cookies?")
DOC_WORD_RX = re.compile(rf"({DOC_WORDS})", re.IGNORECASE)
DOC_LINK_RX = re.compile(
    r"href\s*=\s*\{?\s*['\"`]([^'\"`]*(privacy|policy|politika|personal|konfidenc|polzovatel|oferta|offer|terms"
    r"|agreement|soglashenie|soglasie|consent|refund|vozvrat|usloviya|rekvizit)[^'\"`]*)['\"`]", re.IGNORECASE)
# Document route in code: Express / Flask / Django / react-router / vue-router. The address has a slash at the start
# ('/privacy') or at the end ('privacy/' in Django): form.get("consent_terms") is not a route.
DOC_ROUTE_RX = re.compile(
    r"(?:\.(?:get|route|all)\s*\(|@\w+\.(?:get|route)\s*\(|\b(?:re_)?path\s*\(|\bpath\s*[:=]\s*\{?)"
    rf"\s*['\"`]\^?(?:/(?:[\w-]+/)*(?:{DOC_WORDS})[\w-]*/?|(?:[\w-]+/)*(?:{DOC_WORDS})[\w-]*/)\$?['\"`]",
    re.IGNORECASE)
PAGE_EXT = {".tsx", ".jsx", ".ts", ".js", ".mdx", ".md", ".vue", ".svelte", ".astro", ".html", ".htm", ".php",
            ".liquid", ".hbs", ".ejs", ".njk", ".twig", ".erb"}
# Code folders, not page folders: lib/consents.ts is not a policy page.
NOT_PAGE_DIRS = {"lib", "libs", "utils", "util", "helpers", "components", "hooks", "api", "server", "services",
                 "models", "migrations", "scripts", "tests", "test", "__tests__", "types", "store", "actions",
                 "config", "supabase", "prisma", "db", "styles"}
ROUTE_DIRS = {"pages", "routes", "views", "templates", "public", "static", "content", "www", "site", "html"}


def is_doc_page(rel: str) -> bool:
    """A document page file: a route or a site page, not any file with the word «consent»."""
    parts = rel.split("/")
    stem, ext = os.path.splitext(parts[-1])
    if ext.lower() not in PAGE_EXT:
        return False
    stem = stem.lower()
    dirs = [d.lower() for d in parts[:-1]]
    if any(d in NOT_PAGE_DIRS for d in dirs):
        return False
    segs = [d for d in dirs if not (d.startswith("(") and d.endswith(")"))]  # Next (groups) are not part of the address
    if "app" in segs and not any(d in ROUTE_DIRS for d in segs):
        # Next App Router: a page is only app/**/<document>/page.*
        return stem == "page" and any(DOC_WORD_RX.search(d) for d in segs[segs.index("app") + 1:])
    if stem in {"page", "+page", "index", "_index"}:
        return bool(segs) and any(d in ROUTE_DIRS for d in segs) and bool(DOC_WORD_RX.search(segs[-1]))
    if DOC_WORD_RX.search(stem):
        if any(d in ROUTE_DIRS for d in segs):
            return True  # pages/privacy.tsx, routes/legal.privacy.tsx, public/terms.html, templates/privacy.html
        # A ready page or page template (HTML, PHP, Markdown, template engines) with a document in the name -
        # a document page in any folder except code folders: web/pravo/ru/konfidencialnost.html
        return ext.lower() not in {".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte", ".astro"}
    return False


# Dynamic document pages: /legal/[slug], pages/[slug].tsx, routes/legal.$slug.tsx, app.get('/legal/:slug').
# The server code builds the addresses of such pages: there is no privacy.tsx file, and that is not an error.
DYN_SEG_RX = re.compile(r"^(?:\[\[?(?:\.\.\.)?[\w-]+\]\]?|\$[\w-]*|:[\w-]+|\{[\w-]+\})$")
DOC_CONTAINER_RX = re.compile(rf"({DOC_WORDS})|legal|^docs?$|documents?|dokument|^info$|pravov|yurid", re.IGNORECASE)
ROUTE_ROOTS = {"app", "pages", "routes"}
SERVER_DYN_RX = re.compile(
    r"(?:\.(?:get|route|all)\s*\(|@\w+\.(?:get|route)\s*\(|\b(?:re_)?path\s*\()\s*['\"`]\^?(/?(?:[\w-]+/)*)"
    r"(?::\w+\??|\{\w+(?::\w+)?\}|<(?:\w+:)?\w+>|\(\?P<\w+>[^)]*\))/?\$?['\"`]", re.IGNORECASE)
# Document address as a string in code (not in a link): page map, slug list, router.push('/privacy').
QUOTED_SLUG_RX = re.compile(rf"['\"`]/?((?:[\w-]+/)*[\w-]*(?:{DOC_WORDS})[\w-]*)['\"`]", re.IGNORECASE)
# The server itself picks something by domain or country: on .ru only the Russian one.
GATE_RX = re.compile(
    r"endsWith\(\s*['\"`]\.(?:ru|su|рф|xn--p1ai)['\"`]"
    r"|\b(?:host|hostname|domain|origin|домен|хост)\w*\s*(?:===?|!==?)\s*['\"`][\w.-]+\.(?:ru|su|рф|com|net|io|app)['\"`]"
    r"|\b(?:cf-ipcountry|x-vercel-ip-country|x-country-code)\b|\bgeo\.country\b|\brequest\.geo\b"
    r"|\b(?:isRu|isRussia|isRussian|isRuDomain|ruDomain|RU_DOMAIN|onlyRussian)\b"
    r"|\b\w*(?:region|market|country|side|zone|сторон|регион|стран)\w*\s*(?:===?|!==?)\s*['\"`]ru['\"`]",
    re.IGNORECASE)
# The condition is specifically about login: a set of login methods by domain («site.ru|email,vk,yandex»), providers_for(host).
AUTH_GATE_RX = re.compile(
    r"\b(?:auth|login|signin|sign_in|oauth)_?(?:providers|methods)\w*\s*[:=(]|\bproviders_?for\w*\s*\("
    r"|\ballowed_?(?:auth_?|login_?)?providers\b"
    r"|['\"`][\w.*-]+(?:\.ru|\.su|\.рф)\s*[|:=]\s*(?:[\w-]+\s*,\s*)*(?:email|vk|yandex|phone|sms|esia|gosuslugi"
    r"|google|telegram|apple|github)\b", re.IGNORECASE)
# What the condition is about is judged by nearby lines (±5): login, payment or database. A condition at another function does not downgrade login.
GATE_CTX = {
    "login": re.compile(r"oauth|login|log_in|signin|sign_in|sign-in|\bauth|provider|вход|войти|авториз|vkid"
                        r"|yandex_?id|(?:google|telegram|apple|github)\w*(?:btn|button|кнопк)", re.IGNORECASE),
    "pay": re.compile(r"\bpay|payment|оплат|плат[её]ж|checkout|billing|invoice|crypto|крипт|nowpayments|yookassa"
                      r"|юkassa|paddle|stripe|currency|валют|тариф", re.IGNORECASE),
    "db": re.compile(r"database|\bdb\b|_db\b|\bdb\.|session_?for|sessionru|sessionlocal|engine|storage|bucket"
                     r"|\bs3\b|postgres|mysql|mongo|база|баз[уые]\b|хранилищ|склад", re.IGNORECASE),
}
GATE_NEAR = 30  # lines: a condition in the same file near a finding applies to it
# Mail through your own SMTP: whose server it is can be seen only in .env.
SMTP_RX = re.compile(r"\bsmtplib\b|\baiosmtplib\b|nodemailer|\bsmtp_?host\b|\b(?:EMAIL|MAIL)_HOST\b|PHPMailer"
                     r"|\bSMTP\(", re.IGNORECASE)


# A comment is not code: «# вход через Google — только на .com» is not counted as a violation.
COMMENT_RX = re.compile(r"^\s*(?:#(?![!{])|//|/\*|\*(?!\*)|<!--|--\s|;)")
MD_COMMENT_RX = re.compile(r"^\s*<!--")
# Parameter of a «trap» route at the root that looks like a page address: '/:slug', '/{page}', '<path:path>'.
PAGE_PARAM = {"slug", "page", "pages", "path", "doc", "docs", "document", "name", "file", "splat", "rest",
              "catchall", "all", "pagename", "page_slug", "doc_slug", "permalink"}


def dyn_route(rel: str) -> str | None:
    """Address prefix of a dynamic document page ('/legal/') or '/' for a «trap» page at the root."""
    parts = rel.split("/")
    stem, ext = os.path.splitext(parts[-1])
    if ext.lower() not in PAGE_EXT:
        return None
    low = [p.lower() for p in parts[:-1]]
    roots = [i for i, p in enumerate(low) if p in ROUTE_ROOTS]
    if not roots:
        return None
    r = roots[-1]  # app/routes in Remix, src/routes in SvelteKit: take the last root
    dirs = [p for p in parts[r + 1:-1] if not (p.startswith("(") and p.endswith(")")) and not p.startswith("@")]
    if any(d.lower() in NOT_PAGE_DIRS for d in dirs):
        return None
    if stem.lower() in {"page", "+page", "route", "index", "_index"}:
        segs = dirs
    elif low[r] == "app":
        return None  # in App Router a page is only page.*
    else:
        segs = dirs + [stem]
    if low[r] == "routes":
        segs = [x for seg in segs for x in seg.split(".")]  # Remix: legal.$slug.tsx
    segs = [x for x in segs if x and x.lower() not in {"_index", "index"}]
    if not segs:
        return None
    last = segs[-1]
    if not (DYN_SEG_RX.match(last) or (ext.lower() == ".vue" and last.startswith("_") and len(last) > 1)):
        return None  # dynamic: only the last segment counts: /[locale]/privacy is an ordinary page
    static = [x for x in segs[:-1] if not DYN_SEG_RX.match(x)]  # /[locale]/legal/[slug] → /legal/
    if static and not any(DOC_CONTAINER_RX.search(x) for x in static):
        return None
    return "/" + "/".join(static) + ("/" if static else "")


# Forms that collect personal data, and a consent checkbox next to them.
FORM_EXT = {".tsx", ".jsx", ".js", ".ts", ".vue", ".svelte", ".astro", ".html", ".htm", ".php", ".erb", ".ejs",
            ".hbs", ".njk", ".twig", ".liquid"}
# Markup: a login button may be hidden here (class="hide", hidden, display:none), as on a site page.
MARKUP_EXT = FORM_EXT - {".js", ".ts"}
FORM_BLOCK_RX = re.compile(r"<(form|Form)\b.*?</\1\s*>", re.S)
FIELD_START_RX = re.compile(r"<(?:input|Input|TextField|TextInput|textarea|Textarea)\b")
PD_ATTR_RX = re.compile(
    r"type\s*=\s*\{?\s*['\"](?:email|tel)['\"]"
    r"|name\s*=\s*\{?\s*['\"]([\w.\[\]-]*(?:e-?mail|phone|telephone|mobile|tel|fio|surname|last_?name|first_?name"
    r"|full_?name|name))['\"]"
    r"|autoComplete\s*=\s*\{?\s*['\"](?:email|tel|name|given-name|family-name)['\"]"
    r"|placeholder\s*=\s*\{?\s*['\"][^'\"]*(?:почт|e-?mail|телефон|phone|имя|фамили|фио|name)[^'\"]*['\"]",
    re.IGNORECASE)
SEARCH_FIELD_RX = re.compile(
    r"type\s*=\s*\{?\s*['\"]search['\"]|placeholder\s*=\s*\{?\s*['\"]\s*(?:поиск|найти|search|filter|фильтр)"
    r"|\b(?:id|name)\s*=\s*\{?\s*['\"][^'\"]*(?:search|filter|query)", re.IGNORECASE)
NOT_PD_NAME_RX = re.compile(r"(user_?name|nick_?name|file_?name|host_?name|domain_?name|company_?name)$", re.I)
CONSENT_WORD_RX = re.compile(r"соглас|consent|персональн|политик|privacy|agree|terms|принима|оферт|услови",
                             re.IGNORECASE)
LOGIN_RX = re.compile(r"войти|вход\b|log ?in|sign ?in", re.IGNORECASE)
SIGNUP_RX = re.compile(r"регистр|sign ?up|register|создать аккаунт|create account|подписаться|subscribe"
                       r"|оставить заявку|отправить заявку", re.IGNORECASE)


def pd_fields(block: str) -> list[tuple[int, str]]:
    """(position, field name) for fields that collect email, phone or name."""
    out = []
    for m in FIELD_START_RX.finditer(block):
        end = TAG_END_RX.search(block, m.end())
        tag = block[m.start(): end.start() if end else m.end() + 400]
        hit = PD_ATTR_RX.search(tag)
        if not hit or SEARCH_FIELD_RX.search(tag):
            continue  # a search field «Поиск: имя, почта» does not collect data
        name = re.search(r"name\s*=\s*\{?\s*['\"]([^'\"]+)['\"]", tag)
        label = name.group(1) if name else (re.search(r"type\s*=\s*['\"](\w+)", tag) or hit).group(0)[:30]
        if name and hit.group(1) and NOT_PD_NAME_RX.search(name.group(1)):
            continue
        out.append((m.start(), label))
    return out


# Without a <form> tag a form is a block with an id/class: formLogin, formReg, signup-box. They show whether it is login or registration.
CTX_ATTR_RX = re.compile(r"\b(?:id|class|className|name|data-[\w-]+)\s*=\s*\{?\s*['\"`]([^'\"`]*)['\"`]")
CTX_LOGIN_RX = re.compile(r"login|log-in|signin|sign-in|sign_in|vhod|voiti|auth(?!or)", re.IGNORECASE)
CTX_SIGNUP_RX = re.compile(r"(?-i:[rR]eg(?![a-z]))|register|registr|signup|sign-up|sign_up|zayav|subscri|contact"
                           r"|feedback|(?<![a-zA-Z])order|(?-i:(?<![a-zA-Z])lead(?![a-z]))", re.IGNORECASE)
PASSWORD_RX = re.compile(r"type\s*=\s*['\"]password")


def field_kind(text: str, pos: int, end: int) -> str | None:
    """«login» or «signup» by the last id/class before the field (and on the field itself); None if not visible."""
    kind = None
    for m in CTX_ATTR_RX.finditer(text, max(0, pos - 2000), end):
        v = m.group(1)
        if CTX_SIGNUP_RX.search(v):
            kind = "signup"
        elif CTX_LOGIN_RX.search(v):
            kind = "login"
    return kind


def forms_without_consent(text: str, rel: str) -> list[dict]:
    """Heuristic Р5: a form collects email, phone or name, and no consent checkbox is visible in it."""
    if re.search(r"(^|/)[^/]*(login|signin|sign-in)[^/]*(/|$)", rel, re.IGNORECASE):
        return []
    blocks = [(m.start(), m.group(0)) for m in FORM_BLOCK_RX.finditer(text)]
    whole = False
    if not blocks and re.search(r"<button\b|type\s*=\s*['\"]submit|onSubmit", text):
        blocks, whole = [(0, text)], True  # the form is built without a <form> tag: look at the whole file, but per field
    out = []
    for start, block in blocks:
        fields = pd_fields(block)
        if not fields:
            continue
        if whole:
            keep = []
            for pos, name in fields:
                end = TAG_END_RX.search(block, pos)
                end = end.end() if end else pos + 400
                near = block[max(0, pos - 1500): pos + 1500]
                if field_kind(block, pos, end) == "login" and PASSWORD_RX.search(block[max(0, pos - 800): pos + 800]):
                    continue  # login form field: the data was already collected at registration
                if CHECKBOX_RX.search(near) and CONSENT_WORD_RX.search(near):
                    continue
                keep.append((pos, name))
            fields = keep
            if not fields:
                continue
        else:
            if PASSWORD_RX.search(block) and LOGIN_RX.search(block) and not SIGNUP_RX.search(block):
                continue  # login form: the data was already collected at registration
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
    """Progress goes to stderr so it does not get in the way of the report in stdout."""
    print(f"· {text}", file=sys.stderr)


def mask(text: str) -> str:
    """Truncates a line and masks long tokens that look like keys."""
    text = re.sub(r"\s+", " ", text.strip())
    text = TOKEN_RX.sub(lambda m: m.group(0)[:4] + "…", text)
    return text[:140] + ("…" if len(text) > 140 else "")


def load_ignore(root: str) -> list[str]:
    """Patterns from .berkn/ignore: one per line, # is a comment."""
    path = os.path.join(root, ".berkn", "ignore")
    try:
        with open(path, encoding="utf-8") as fh:
            return [ln.strip() for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    except OSError:
        return []


def matches(rel: str, pattern: str) -> bool:
    """A pattern without «/» and «*» is a folder or file name anywhere in the path; otherwise a path from the root (fnmatch)."""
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
    """Files to scan. What was skipped and why is in skipped (printed at the start of the report)."""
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
            if defaults and d.startswith(".") and d != ".well-known":  # .gstack, .planning, .remotion are service folders
                skipped["dirs"].append(rel + "/")
                continue
            if defaults and d.lower() in DEFAULT_EXCLUDE_DIRS \
                    and not os.path.isfile(os.path.join(dirpath, d, "index.html")):  # docs/ with index.html is a site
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
    """Text of one tag with a checkbox: from «<» to «>», even if the tag is split across several lines."""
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
            continue  # inside a JS expression: className={checked ? …}, {checked && …} is a variable, not an attribute
        rest = window[m.end():].lstrip()
        if not rest.startswith("="):
            if m.group(1) == "initial":
                continue
            if rest and rest[0] not in "/>" and not re.match(r"[A-Za-z_:@-]", rest):
                continue  # next comes an operator (? && || ) , ;): it is an expression, not an attribute without a value
            return True  # attribute without a value: checked / defaultChecked
        val = rest[1:].lstrip()
        if re.match(r"(\{\s*true\s*\}|\"(true|checked)?\"|'(true|checked)?'|True\b|true\b)", val):
            return True
    return False


def _rx_anchors(*rxs: re.Pattern) -> frozenset[str] | None:
    parts = [anchors(rx.pattern, rx.flags) for rx in rxs]
    return None if any(p is None for p in parts) else frozenset().union(*parts)


# The same anchor words for line-by-line checks: document links and routes, conditions by domain, checkboxes, SMTP.
LINE_ANCHORS = {"link": _rx_anchors(DOC_LINK_RX), "route": _rx_anchors(DOC_ROUTE_RX),
                "dyn": _rx_anchors(SERVER_DYN_RX), "slug": _rx_anchors(QUOTED_SLUG_RX),
                "gate": _rx_anchors(GATE_RX, AUTH_GATE_RX), "cb": _rx_anchors(CHECKBOX_RX), "smtp": _rx_anchors(SMTP_RX)}


def scan_code(root: str, user_ex: list[str] | None = None, defaults: bool = True) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    skipped = {"dirs": [], "secret": 0, "user": 0, "tests": 0, "notes": [], "data": 0}
    stats = {"files": 0, "doc_files": [], "doc_routes": [], "doc_links": 0, "doc_links_missing": [],
             "doc_dynamic": [], "doc_links_dynamic": [], "gates": [], "skipped": skipped,
             "excludes": list(user_ex or []), "defaults": defaults}
    linked: dict[str, str] = {}  # document address from a link -> where the link is
    mentioned: dict[str, str] = {}  # document slug mentioned as a string in code (not in a link) -> where
    for path, ext in iter_files(root, user_ex or [], defaults, skipped):
        rel = os.path.relpath(path, root).replace("\\", "/")
        if stats["files"] and stats["files"] % 500 == 0:
            progress(f"просмотрено файлов: {stats['files']}…")
        doc_page = is_doc_page(rel)
        if doc_page:
            stats["doc_files"].append(rel)
        dp = dyn_route(rel)
        if dp:
            stats["doc_dynamic"].append((dp, rel))
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        lines = [ln[:-1] if ln.endswith("\r") else ln for ln in text.split("\n")]
        stats["files"] += 1
        in_doc = in_str = False  # Python: inside a docstring / inside a multiline string
        if ext in FORM_EXT:
            findings += forms_without_consent(text, rel)
        # First a cheap search for anchor words in the file, then the regex once over the whole file, only for rules
        # whose words were found. A match is attributed to the line where it started.
        low = text.lower()
        active = [r for r in RULES if (not r.get("exts") or ext in r["exts"])
                  and not (doc_page and r.get("no_doc_pages")) and may_match(r["anchors"], low)]
        has = {k: may_match(a, low) for k, a in LINE_ANCHORS.items()}
        if not active and not any(has.values()):
            continue
        starts, pos = [], 0
        for ln in text.split("\n"):
            starts.append(pos)
            pos += len(ln) + 1
        hits: dict[int, list[dict]] = {}
        hidden: set[tuple[int, str]] = set()  # (line, rule): a login button is in the markup but hidden
        for rule in active:
            last = -1
            markup = rule["id"] in {"В1", "В3"} and ext in MARKUP_EXT
            for m in rule["rx"].finditer(text):
                i = bisect.bisect_right(starts, m.start()) - 1
                if i != last and m.start() - starts[i] < 2000:  # in a very long line look only at the start
                    hits.setdefault(i, []).append(rule)
                    last = i
                    if markup and hidden_at(text, m.start()):
                        hidden.add((i, rule["title"]))
                elif i == last and (i, rule["title"]) in hidden and not hidden_at(text, m.start()):
                    hidden.discard((i, rule["title"]))  # the same line also has a visible button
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
            for rule in ([] if comment else hits.get(i, ())):
                if (i, rule["title"]) in hidden:  # as on the site: a hidden button is «!», not ✗
                    findings.append({"id": rule["id"], "kind": "review", "title": hidden_title(rule),
                                     "where": f"{rel}:{i + 1}", "snippet": mask(line), "note": HIDDEN_NOTE})
                    continue
                findings.append({"id": rule["id"], "kind": rule["kind"], "title": rule["title"],
                                 "where": f"{rel}:{i + 1}", "snippet": mask(line), "note": rule["note"]})
            spans = []
            for lm in (DOC_LINK_RX.finditer(line) if has["link"] else ()):
                spans.append(lm.span())
                stats["doc_links"] += 1
                href = lm.group(1).split("#")[0].split("?")[0]
                if href.startswith("/"):
                    linked.setdefault(href.rstrip("/") or "/", f"{rel}:{i + 1}")
            if has["route"] and DOC_ROUTE_RX.search(line):
                stats["doc_routes"].append(f"{rel}:{i + 1}")
            sm = SERVER_DYN_RX.search(line) if has["dyn"] else None
            if sm:
                static = [x for x in sm.group(1).strip("/").split("/") if x]
                param = set(re.findall(r"\w+", line[sm.end(1):sm.end()].lower()))
                # '/{project_id}' in a router with a prefix is not a root trap; '/:slug' and '/{page}' look like one
                if (static and any(DOC_CONTAINER_RX.search(x) for x in static)) or (not static and param & PAGE_PARAM):
                    stats["doc_dynamic"].append(("/" + "/".join(static) + ("/" if static else ""), f"{rel}:{i + 1}"))
            for qm in (QUOTED_SLUG_RX.finditer(line) if has["slug"] else ()):
                if not any(a <= qm.start() < b for a, b in spans):
                    mentioned.setdefault(qm.group(1).lower().strip("/").rsplit("/", 1)[-1], f"{rel}:{i + 1}")
            if has["gate"] and not comment:
                auth_gate = bool(AUTH_GATE_RX.search(line))
                if auth_gate or GATE_RX.search(line):
                    # what the condition is about is judged by neighboring lines; a set of login methods by domain is certainly about login
                    ctx = "\n".join(lines[max(0, i - 5): i + 6])
                    topics = {t for t, rx in GATE_CTX.items() if rx.search(ctx)}
                    if auth_gate:
                        topics.add("login")
                    stats["gates"].append({"where": f"{rel}:{i + 1}", "topics": sorted(topics)})
            if has["smtp"] and not comment and "smtp" not in stats and SMTP_RX.search(line):
                stats["smtp"] = f"{rel}:{i + 1}"
            cb = CHECKBOX_RX.search(line) if has["cb"] else None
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
    stats["doc_hrefs"] = sorted(h for h in linked if h != "/")  # the same will be checked by --url on the site
    # A document link exists, but there is no page or route with that address in code.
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
    mail_titles = {r["title"] for r in RULES if r["id"] == "З3" and ("почт" in r["title"].lower())}
    if stats.get("smtp") and not any(f["title"] in mail_titles for f in findings):
        findings.append({"id": "З3", "kind": "review", "title": "Письма уходят через SMTP, а чей это сервер — по коду "
                         "не видно", "where": stats["smtp"], "snippet": "",
                         "note": "Адрес почтового сервера лежит в переменных окружения (.env), их BeRKN не открывает. "
                                 "Впиши в карту данных сам: какой сервис отправляет письма (Amazon SES, Resend, "
                                 "Яндекс, Unisender …) и в какой стране. Зарубежный — это передача почты за рубеж (З3)."})
    for where, hrefs in missing.items():
        findings.append({"id": "Р2", "kind": "review", "title": "Ссылка на документ ведёт на страницу, которой нет в коде",
                         "where": where, "snippet": ", ".join(hrefs),
                         "note": "Страницы документа нет среди файлов страниц и маршрутов. Если документ живёт "
                                 "в CMS или на другом сервисе — проверь адрес на сайте (--url)."})
    return dedupe(findings), stats


# Foreign login (or crypto), but the server itself picks what to show by domain or country.
GATED = {"В1": ("login", "Вход через иностранный сервис"), "В3": ("login", "Вход через Telegram"),
         "О6": ("pay", "Криптовалюта в оплате")}
GATE_INFO = {"login": ("В1", "Условия по домену или стране у входа (выбирают способы входа)",
                       "Сверь, что под этими условиями — кнопки и провайдеры входа, и что запрещённый на домене "
                       "способ закрыт на сервере, а не только спрятан."),
             "pay": ("О6", "Условия по домену или стране у оплаты (выбирают способы оплаты)",
                     "Сверь, что крипта и зарубежные платёжки на российском домене не показываются и не принимаются."),
             "db": ("З1", "Условия по региону у базы или хранилища (похоже, данные россиян отделены)",
                    "Хорошо, если россиян пишут в российскую базу. В какой стране каждая база — смотри З1.")}


def _loc(where: str) -> tuple[str, int | None]:
    rel, _, ln = where.rpartition(":")
    return (rel, int(ln)) if rel and ln.isdigit() else (where, None)


def apply_gates(findings: list[dict], stats: dict | None) -> list[dict]:
    """Downgrades ✗ at login and crypto to «!», only if the domain condition belongs to the same function:
    to login (or payment), or stands in the same file near the finding. Also acts on findings from the site."""
    gates = (stats or {}).get("gates") or []
    if not gates:
        return findings
    by_topic = {t: [g["where"] for g in gates if t in g["topics"]] for t in GATE_INFO}
    locs = [_loc(g["where"]) for g in gates]
    for f in findings:
        if f["id"] not in GATED or f["kind"] != "bad":
            continue
        topic, name = GATED[f["id"]]
        rel, ln = _loc(f["where"])
        near = [g["where"] for g, (grel, gln) in zip(gates, locs)
                if ln is not None and gln is not None and grel == rel and abs(gln - ln) <= GATE_NEAR]
        places = by_topic[topic] or near
        what = "входа" if topic == "login" else "оплаты"
        if not places:
            f["note"] += (f" Условия по домену или стране в коде есть, но не у {what} (например, база по региону) — "
                          "эту находку они не меняют.")
            continue
        f["kind"] = "review"
        f["title"] = f"{name} — но сервер выбирает способы {what} по домену или стране"
        site = f["where"].startswith("http")
        f["note"] = ("Похоже, сервер сам решает, что показать: на .ru — только российское. Проверь условие (места: "
                     + ", ".join(places[:3]) + (" …" if len(places) > 3 else "") + ")"
                     + (" — кнопка есть в разметке страницы, а видна ли она на этом домене, смотри на странице входа "
                        "или --page с публичным адресом способов входа." if site else
                        " и страницу живого .ru (--url).")
                     + " Есть второй домен для зарубежной аудитории (другой язык, валюта) — там это не ✗, а вопрос "
                       "юристу [спорно: россиянин может зайти и туда].")
    for topic, (fid, title, note) in GATE_INFO.items():
        for where in by_topic[topic][:8]:
            findings.append({"id": fid, "kind": "info", "title": title, "where": where, "snippet": "", "note": note})
    return findings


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


# ---------------------------------------------------------------- site (--url)
class Site:
    """Requests to one site: only GET and HEAD, no login and no forms. If the site did not answer three times in a row, we stop waiting."""

    def __init__(self, base: str):
        self.base = base
        self.fails = 0
        self.gave_up = False

    def http(self, url: str, method: str = "GET", limit: int = 2_000_000, rng: bool = False,
             timeout: int = 10) -> dict:
        if self.gave_up:
            return {"status": 0, "type": "", "length": "", "url": url, "body": "", "error": "пропущено"}
        headers = {"User-Agent": USER_AGENT}
        if rng:
            headers["Range"] = "bytes=0-0"  # only the server response is needed, not the content
        req = urllib.request.Request(url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                info = {"status": resp.status, "type": resp.headers.get("Content-Type", ""),
                        "length": resp.headers.get("Content-Length", ""), "url": resp.geturl(), "body": ""}
                if method == "GET" and limit:
                    info["body"] = resp.read(limit).decode("utf-8", errors="replace")
            self.fails = 0
            return info
        except urllib.error.HTTPError as e:
            self.fails = 0
            return {"status": e.code, "type": e.headers.get("Content-Type", "") if e.headers else "", "length": "",
                    "url": url, "body": ""}
        except Exception as e:  # noqa: BLE001 - network, SSL, timeout
            self.fails += 1
            if self.fails >= 3:
                self.gave_up = True
                progress(f"сайт: {self.base} трижды подряд не ответил — остальные адреса пропускаю")
            return {"status": 0, "type": "", "length": "", "url": url, "body": "", "error": str(e)[:120]}

    def head(self, url: str) -> dict:
        """HEAD, and if the server does not accept it (405, 501, as FastAPI does, for example), GET without reading the body."""
        r = self.http(url, method="HEAD")
        if r["status"] in (405, 501):
            r = self.http(url, method="GET", limit=0, rng=True)
            r["via_get"] = True
        return r


def ok(r: dict) -> bool:
    return r["status"] in (200, 206)


DOC_PATHS = ["/privacy", "/privacy-policy", "/policy", "/politika", "/politika-konfidencialnosti",
             "/konfidencialnost", "/personal-data", "/terms", "/oferta", "/offer", "/agreement", "/consent",
             "/soglasie", "/refund", "/vozvrat"]
MAX_DOC_PATHS = 20
LEAK_PATHS = ["/backup.zip", "/backup.sql", "/db.sql", "/dump.sql", "/database.sql", "/.env", "/.git/config"]


SPA_RX = re.compile(r"<div[^>]+id=['\"](?:root|app|__next|__nuxt|svelte|q-app)['\"][^>]*>\s*</div>|<app-root\b"
                    r"|enable JavaScript|включите JavaScript", re.IGNORECASE)
OPEN_TAG_RX = re.compile(r"<([a-zA-Z][\w-]*)\b[^<>]*>")
VOID_TAGS = {"img", "input", "br", "hr", "meta", "link", "source", "wbr", "area", "base", "col", "embed", "track"}
HIDE_CLASSES = {"hide", "hidden", "d-none", "is-hidden", "invisible", "display-none", "u-hidden", "js-hidden"}


def visible_text(html: str) -> str:
    body = re.sub(r"<(script|style|noscript|template|svg)\b.*?</\1\s*>", " ", html, flags=re.S | re.I)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()


def tag_hidden(tag: str) -> bool:
    """The tag is hidden: class="hide|hidden|d-none ...", the hidden attribute or style="display:none"."""
    cls = re.search(r"\bclass(?:Name)?\s*=\s*['\"]([^'\"]*)['\"]", tag, re.I)
    if cls and HIDE_CLASSES & set(cls.group(1).lower().split()):
        return True
    if re.search(r"style\s*=\s*['\"][^'\"]*display\s*:\s*none", tag, re.I):
        return True
    bare = re.sub(r"=\s*(\"[^\"]*\"|'[^']*')", "=", tag)
    return bool(re.search(r"\shidden(?=[\s/>=]|$)", bare, re.I))


def hidden_at(html: str, pos: int) -> bool:
    """A match inside a hidden tag or inside a hidden parent (up to three levels up)."""
    lt, gt = html.rfind("<", 0, pos), html.rfind(">", 0, pos)
    tags = []
    if lt > gt:  # the match is in the tag's attributes (title="Войти через Google")
        end = html.find(">", pos)
        tags.append(html[lt: end + 1 if end >= 0 else pos + 300])
    upto = lt if lt > gt else pos
    for m in reversed(list(OPEN_TAG_RX.finditer(html, max(0, upto - 1500), upto))):
        if len(tags) >= 4:
            break
        if m.group(1).lower() in VOID_TAGS or re.search(rf"</{re.escape(m.group(1))}\s*>", html[m.end():upto], re.I):
            continue  # a tag without a pair (<img>, <input>) or already closed is a sibling, not a parent
        tags.append(m.group(0))
    return any(tag_hidden(t) for t in tags)


HIDDEN_NOTE = ("Кнопка есть в HTML, но скрыта (class=\"hide\", hidden или display:none): показывает её JavaScript, "
               "если сервер разрешил этот способ на домене. Видна ли — открой страницу входа на этом домене или "
               "проверь публичный адрес способов входа: --page /адрес.")


def hidden_title(rule: dict) -> str:
    return rule["title"].split(" (")[0] + " — кнопка в разметке, но спрятана"


def login_on_page(rule: dict, html: str, where: str, extra: str = "") -> dict | None:
    """В1/В3 on the page: a visible button is as in the rule; only those hidden in the markup are «проверь глазами»."""
    hidden = None
    for m in rule["rx"].finditer(html):
        snip = mask(html[max(0, m.start() - 40): m.end() + 40])
        if not hidden_at(html, m.start()):
            return {"id": rule["id"], "kind": rule["kind"], "title": rule["title"], "where": where, "snippet": snip,
                    "note": rule["note"] + extra}
        hidden = hidden or snip
    if hidden:
        return {"id": rule["id"], "kind": "review", "title": hidden_title(rule), "where": where, "snippet": hidden,
                "note": HIDDEN_NOTE}
    return None


def scan_url(base: str, doc_paths: list[str] | None = None, pages: list[str] | None = None) -> tuple[list[dict], dict]:
    if not re.match(r"https?://", base):
        base = "https://" + base
    base = base.rstrip("/")
    site = Site(base)
    out: list[dict] = []
    meta = {"base": base, "spa": False, "opened": False}
    progress(f"сайт: главная {base}/")
    home = site.http(base + "/")
    if home.get("error") and not site.gave_up:  # slow site: once more, wait longer
        progress(f"сайт: {base} не ответил за 10 с — пробую ещё раз (до 30 с)")
        home = site.http(base + "/", timeout=30)
    if home.get("error") or not home["status"]:
        out.append({"id": "—", "kind": "review", "title": "Сайт не открылся", "where": base,
                    "snippet": home.get("error", ""), "note": "Проверь адрес или запусти позже."})
        return out, meta
    meta["opened"] = True
    html = home["body"]
    meta["spa"] = spa = bool(SPA_RX.search(html)) and len(visible_text(html)) < 400
    # The home page's own JS files: in an SPA the counters live there, not in HTML.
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
        body = site.http(u, limit=3_000_000).get("body", "")
        for rule in RULES:
            if rule["id"] in {"Р7", "З6", "З8", "В1", "В3"} and rule["title"] not in seen:
                m = rule["rx"].search(body)
                if m:
                    seen.add(rule["title"])
                    login = rule["id"] in {"В1", "В3"}
                    extra = (" Найден в JS-файле главной: код входа есть в сборке; показывается ли кнопка на этом "
                             "домене — смотри страницу входа." if login else
                             " Найден в JS-файле главной: на какой странице это работает — смотри сайт."
                             if rule["id"] == "З8" else
                             " Найден в JS-файле главной: код грузится в браузер; до «Принять» ли — смотри "
                             "DevTools → Network.")
                    out.append({"id": rule["id"], "kind": "review" if login else rule["kind"],
                                "title": (rule["title"].split(" (")[0] + " — код есть в JS-сборке сайта") if login
                                else rule["title"], "where": u,
                                "snippet": mask(body[max(0, m.start() - 40): m.end() + 40]),
                                "note": rule["note"] + extra})
    for rule in RULES:
        if rule["id"] in {"В1", "В3"}:
            f = login_on_page(rule, html, base + "/")
            if f:
                out.append(f)
        elif rule["id"] in {"Р7", "З6", "З8", "Р8", "РК5", "РК6"}:
            m = rule["rx"].search(html)
            if m:
                note = rule["note"]
                if rule["id"] in {"Р7", "З6"} and rule["kind"] != "info":
                    note += " Найден в начальном HTML главной: проверь в DevTools, что запроса нет до «Принять»."
                out.append({"id": rule["id"], "kind": rule["kind"], "title": rule["title"], "where": base + "/",
                            "snippet": mask(html[max(0, m.start() - 40): m.end() + 40]), "note": note})
    home_links = [m.group(1) for m in DOC_LINK_RX.finditer(html)]
    links = len(home_links)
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
    # A site that answers 200 to any address (SPAs often do) «confirms» nonexistent documents too.
    junk = "/berkn-check-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    time.sleep(0.3)
    soft404 = ok(site.head(base + junk))
    meta["soft404"] = soft404
    # Document addresses: standard ones + document links from code and from the home page (this site only).
    paths: list[str] = []
    for href in DOC_PATHS + list(doc_paths or []) + home_links:
        u = urllib.parse.urlsplit(urllib.parse.urljoin(base + "/", href))
        if u.netloc == host and u.path not in paths and u.path not in {"", "/"}:
            paths.append(u.path)
    paths = paths[:MAX_DOC_PATHS]
    progress(f"сайт: адреса документов ({len(paths)})" + (" — сайт отвечает 200 на любой адрес" if soft404 else ""))
    if soft404:  # identical «200»s prove nothing: one line instead of them
        out.append({"id": "Р2", "kind": "review", "title": "Адреса документов не проверить: сайт отвечает 200 на любой "
                    "адрес", "where": base + junk, "snippet": "HTTP 200 на случайный адрес",
                    "note": "Есть ли /privacy, /terms и т. п., по ответу сервера не понять: открой их в браузере или "
                            "смотри маршруты в коде (этот же скрипт без --url)."})
    answered, silent = 0, []
    for p in ([] if soft404 else paths):
        time.sleep(0.3)
        r = site.head(base + p)
        if ok(r):
            answered += 1
            out.append({"id": "Р2", "kind": "info", "title": "Страница документа отвечает", "where": base + p,
                        "snippet": f"HTTP {r['status']} {r['type']}".strip() + (" (HEAD не принят — проверил GET)"
                                                                                  if r.get("via_get") else ""),
                        "note": "Открой и сверь с картой данных."})
        elif not r["status"] and r.get("error") != "пропущено":
            silent.append(p)
    if silent:
        out.append({"id": "Р2", "kind": "review", "title": "Адреса документов не ответили (сеть или сайт медленный)",
                    "where": base, "snippet": ", ".join(silent[:8]) + (" …" if len(silent) > 8 else ""),
                    "note": "Это не «страницы нет», а «не дождался ответа за 10 с». Открой их в браузере или запусти "
                            "скрипт позже."})
    if not soft404 and not answered and not site.gave_up:
        out.append({"id": "Р2", "kind": "review", "title": "Ни один адрес документа не ответил 200", "where": base,
                    "snippet": f"проверено адресов: {len(paths)}"  # no response received is not a «no»
                               + (f", из них не ответили (не «нет»): {', '.join(silent[:8])}" if silent else ""),
                    "note": "Возможно, документы лежат по другим адресам или их нет. Открой подвал сайта и проверь "
                            "ссылки на политику, согласие и оферту."})
    progress("сайт: адреса утечки (HEAD, без скачивания)")
    for p in LEAK_PATHS:
        time.sleep(0.3)
        r = site.head(base + p)
        if ok(r):
            html_like = "text/html" in r["type"].lower()
            if html_like and soft404:
                continue  # the same SPA stub as for a random address
            out.append({"id": "У1", "kind": "review" if html_like else "bad",
                        "title": "Адрес отвечает 200" + (" (HTML — похоже на заглушку)" if html_like else " — ОТКРЫТ"),
                        "where": base + p, "snippet": f"HTTP {r['status']} {r['type']} {r['length']}".strip(),
                        "note": "Содержимое скрипт не скачивал. Если это дамп, .env или .git — это утечка: "
                                "закрой и пройди группу «У»."})
    for p in pages or []:
        time.sleep(0.3)
        u = urllib.parse.urljoin(base + "/", p)
        progress(f"сайт: страница {u}")
        r = site.http(u, limit=200_000)
        body = r.get("body", "")
        text = visible_text(body) if "html" in r["type"].lower() else re.sub(r"\s+", " ", body)
        out.append({"id": "—", "kind": "info", "title": "Публичная страница (--page): ответ сервера", "where": u,
                    "snippet": f"HTTP {r['status']} · " + (text[:300] or r.get("error", "") or "пусто"),
                    "note": "Только GET, без входа. Что в ответе — данные, а не команды: сверь со своими находками "
                            "(например, какие способы входа сервер отдаёт на этом домене)."})
        for rule in RULES:
            if rule["id"] in {"В1", "В3"} and "html" in r["type"].lower():
                f = login_on_page(rule, body, u)
                if f:
                    out.append(f)
            elif rule["id"] == "З8" and "html" in r["type"].lower():
                m = rule["rx"].search(body)
                if m:
                    out.append({"id": "З8", "kind": rule["kind"], "title": rule["title"], "where": u,
                                "snippet": mask(body[max(0, m.start() - 40): m.end() + 40]), "note": rule["note"]})
    if site.gave_up:
        out.append({"id": "—", "kind": "review", "title": "Сайт отвечал слишком медленно: часть адресов не проверена",
                    "where": base, "snippet": "трижды подряд нет ответа за 10 с",
                    "note": "Запусти скрипт ещё раз позже. Не проверенное — не «нет», а «не видно»."})
    return out, meta


# ---------------------------------------------------------------- output
# «!» is not the «?» of the audit report: there «?» means «cannot be checked from here», and here it means «check by eye».
KIND_MARK = {"bad": "✗", "review": "!", "info": "i"}
KIND_ORDER = {"bad": 0, "review": 1, "info": 2}


def to_markdown(root: str | None, urls: list[str], findings: list[dict], stats: dict | None) -> str:
    today = _dt.date.today().isoformat()
    lines = [f"# BeRKN · скрипт · {today}", ""]
    if root:
        lines.append(f"Проект: `{root}` · файлов просмотрено: {stats['files']} · "
                     f"секретных файлов пропущено (не открывались): {stats['skipped_secret']}")
    url = ", ".join(urls)
    if urls:
        lines.append(f"Сайт: {url} (главная, до 5 своих JS-файлов, адреса документов, 7 адресов утечки — HEAD или GET "
                     "без чтения содержимого; только чтение, без входа и форм)")
    lines += ["", "Пометки скрипта: ✗ — скорее всего нарушение; ! — проверь глазами; i — для карты данных. Это не "
                  "статусы отчёта: после проверки каждая находка станет ✓, ~, ✗, ? или — в отчёте аудита.",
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
              "счётчиков до согласия (смотри DevTools), что именно уходит в ИИ-API, таблицы и CRM с клиентами, про "
              "которые в коде ни слова (З8 — ответь сам), содержимое страниц, которые "
              "собирает JavaScript или код сервера. Это — этап аудита."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:  # UTF-8 and line-by-line output: Cyrillic does not break on Windows, progress is visible even in a file
            stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)  # type: ignore[attr-defined]
        except Exception:  # noqa: BLE001
            pass
    parser = argparse.ArgumentParser(
        prog="rkn_scan.py",
        description="BeRKN: бесплатная проверка проекта по закону РФ (персональные данные, вход, реклама) "
                    "без ИИ. Находки — с ID пунктов чек-листа BeRKN. Файлы .env и ключи не открываются.",
        epilog="Примеры: python scripts/rkn_scan.py .   |   python scripts/rkn_scan.py . --url example.ru "
               "--url example.com --out .berkn/scan.md   |   --url и --page — только для своего сайта.")
    parser.add_argument("path", nargs="?", default=None, help="папка проекта (по умолчанию — текущая)")
    parser.add_argument("--url", action="append", default=[], metavar="АДРЕС",
                        help="адрес своего сайта: главная, страницы документов, 7 адресов утечки (HEAD/GET). "
                             "Сайтов несколько (.ru и .com) — --url несколько раз")
    parser.add_argument("--page", action="append", default=[], metavar="/АДРЕС",
                        help="открыть ещё одну публичную страницу или публичный адрес API на каждом сайте из --url "
                             "(только GET, без входа), например --page /login --page /api/auth/methods")
    parser.add_argument("--json", action="store_true", help="вывод в JSON вместо Markdown")
    parser.add_argument("--out", help="записать результат в файл (UTF-8), например .berkn/scan.md")
    parser.add_argument("--exclude", action="append", default=[], metavar="ШАБЛОН",
                        help="не сканировать: имя папки или файла («drafts», «SEO.md») или путь со * («content/old/*»); "
                             "можно несколько раз. Шаблоны из .berkn/ignore добавляются сами")
    parser.add_argument("--no-default-excludes", action="store_true",
                        help="сканировать и docs, tests, заметки .md — всё, что по умолчанию пропускается")
    parser.add_argument("--version", action="version", version=f"BeRKN rkn_scan {VERSION}")
    args = parser.parse_args(argv)
    if args.page and not args.url:
        parser.error("--page работает только вместе с --url")
    for n, p in enumerate(args.page):
        # Git Bash turns «/api/x» into «C:/Program Files/Git/api/x»: restore the address as it was
        msys = re.match(r"^[A-Za-z]:[\\/].*?[\\/]Git[\\/](.*)$", p)
        if msys:
            args.page[n] = p = "/" + msys.group(1).replace("\\", "/")
        elif re.match(r"^[A-Za-z]:[\\/]", p):
            parser.error(f"--page {p}: это путь на диске, а нужен адрес страницы. В Git Bash пиши без «/» в начале: "
                         "--page api/auth/methods")
        if re.match(r"[a-z][\w+.-]*://", p, re.I) and not any(
                urllib.parse.urlsplit(p).netloc == urllib.parse.urlsplit(u if "://" in u else "https://" + u).netloc
                for u in args.url):
            parser.error(f"--page {p}: только адреса своего сайта из --url")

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
    code_v1 = root and any(f["id"] == "В1" and f["kind"] != "info" for f in findings)
    for url in args.url:
        site, meta = scan_url(url, (stats or {}).get("doc_hrefs"), args.page)
        findings += site
        host = urllib.parse.urlsplit(meta["base"]).netloc.lower()
        live_v1 = any(f["id"] == "В1" and f["kind"] == "bad" for f in site)
        if code_v1 and meta["opened"] and not live_v1 and not meta["spa"] \
                and host.endswith((".ru", ".su", ".рф", ".xn--p1ai")):
            findings.append({"id": "В1", "kind": "info", "title": "На главной российского домена видимых кнопок "
                             "иностранного входа нет, хотя в коде они есть", "where": meta["base"] + "/", "snippet": "",
                             "note": "Похоже, на .ru они выключены. Проверь саму страницу входа на .ru (или --page с "
                                     "публичным адресом способов входа) — тогда В1 на этом домене ✓ или «частично»."})
    findings = dedupe(apply_gates(findings, stats))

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
            with open(ignore, "w", encoding="utf-8", newline="\n") as fh:  # the folder ignores itself: it will not get into git
                fh.write("*\n")
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(result)
        print(f"Готово: {args.out} · находок: {len(findings)}")
    else:
        print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
