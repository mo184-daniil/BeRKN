# Data map: how to build it

> Item Р1. The map is a table: what data, where it lies, why, on what basis, how long it is kept, how it is deleted,
> who it goes to. The policy, the consent and the fields of the notification to РКН are written from it. Without it
> the documents are a template, and a template is what РКН catches: the purposes in the policy do not match the
> notification.

## Columns

| Поле | Где хранится (сервис, страна) | Зачем (цель) | Основание | Срок | Как удаляется | Кому уходит (сервис, страна) |
|---|---|---|---|---|---|---|

- **Поле** (field) — as in the code: `users.email`, `profiles.phone`, `logs.ip`, cookie `_ym_uid`, `localStorage.consent`.
- **Где хранится** (where it is stored) — the database provider and its region. Not visible from the code — put «?» and
  ask the person: a cloud database — the region is in the panel; your own database on a server (Postgres on a VPS) —
  the country of that server (how to find out — [З1](checklist/5-abroad.md)). Put the answer in `state.md`, under
  «Со слов владельца».
- **Зачем** (why) — one purpose per row. The purposes then go into the policy and the notification **each separately**.
- **Основание** (basis) — consent («п. 1 ч. 1 ст. 6 152-ФЗ») or performance of a contract («п. 5 ч. 1 ст. 6»).
- **Срок** (term) — «удаление аккаунта + 30 дней», «30 дней», «3 года после последней оплаты» — as you decide; when the
  purpose is reached, the data is destroyed within 30 days («ч. 4 ст. 21»).
- **Кому уходит** (who it goes to) — every external service with its country: mail, SMS, AI API, analytics, error
  service, payment provider, messenger. A proxy in front of a foreign API is a separate recipient.

## Where to look

1. **Script** — external services and places: `python scripts/rkn_scan.py . --out .berkn/scan.md`
2. **Database schema** — migrations, `schema.prisma`, `*.sql`, ORM models. Look at the schema, not at rows: real users'
   data is not exported.
3. **Forms** — `input` fields, `name=`, submit handlers, validation.
4. **Logs** — what is written to the logs and to the error service (IP, mail, tokens, texts).
5. **Browser** — cookies, localStorage, sessionStorage, counters.
6. **External addresses** — all `https://` in the code. In Claude Code the agent searches with the search tool; by hand:
   - bash: `grep -rhoE "https?://[a-zA-Z0-9._/-]+" --include=*.{ts,tsx,js,jsx,mjs,py,go,rb,php} --exclude-dir={node_modules,.next,dist,build,.git} . | sort -u`
   - PowerShell: `Get-ChildItem -Recurse -File -Include *.ts,*.tsx,*.js,*.jsx,*.mjs,*.py,*.go,*.rb,*.php | Where-Object { $_.FullName -notmatch '\\(node_modules|\.next|dist|build|\.git)\\' } | Select-String -Pattern 'https?://[a-zA-Z0-9._/-]+' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique`
7. **Emails and notifications** — what goes to the customer and through which service.
8. **Outside the code** — spreadsheets, disk, forms, Notion, CRM, exports to the accountant and for mailings. Not
   visible from the code: ask the person the question from [З8](checklist/5-abroad.md). Each file is its own row of
   the map; do not open the file itself and do not ask for its rows.

`.env` files and keys are not opened. The provider is visible from variable names and addresses in the config — without
the values.

## Example: SaaS site

| Поле | Где хранится | Зачем | Основание | Срок | Как удаляется | Кому уходит |
|---|---|---|---|---|---|---|
| `users.email`, `users.name` | PostgreSQL, Яндекс Облако, РФ | аккаунт, вход, служебные письма | договор | удаление аккаунта + 30 дней | кнопка в кабинете → задача удаления | почтовый сервис (страна?) |
| `logs.ip`, user-agent, время входа | там же | защита от злоупотреблений | договор | 30 дней | ночная чистка | — |
| загруженные файлы, тексты | хранилище в РФ | оказание услуги | договор | с аккаунтом | вместе с аккаунтом | ИИ-API (США?) — см. группу ИИ |
| cookie `_ym_uid` | Яндекс Метрика, РФ | аналитика | согласие (баннер) | по настройке Метрики | отказ в баннере | Яндекс |
| `consents` (кто, когда, версия) | PostgreSQL, РФ | доказать согласие | обязанность доказать согласие (ст. 9 ч. 3) | пока есть аккаунт; дольше — реши с юристом | — | — |

## Example: Telegram bot with a Mini App

| Поле | Где хранится | Зачем | Основание | Срок | Как удаляется | Кому уходит |
|---|---|---|---|---|---|---|
| `user_id`, `username`, `first_name`, `language_code` | база бота, РФ | доступ к сервису | договор (соглашение) | пока пользуется + 30 дней | команда `/delete` → удаление | Telegram (получатель, [спорно]) |
| статус подписки на канал | там же | проверка подписки | договор / согласие | пока есть доступ | вместе с аккаунтом | — |
| `start_param`, события | там же | аналитика источников | согласие | 1 год | чистка по сроку | — |
| согласия (`user_id`, время, версия текстов) | там же | доказать согласие | обязанность доказать согласие (ст. 9 ч. 3) | пока есть аккаунт | — | — |
