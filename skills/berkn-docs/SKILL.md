---
name: berkn-docs
description: Stage 4 of BeRKN, documents — drafts of the personal data processing policy («политика обработки персональных данных»), the separate consent to processing («отдельное согласие на обработку»), the consent to mailings («согласие на рассылки»), the user agreement or offer («пользовательское соглашение», «оферта»), the refusal and refund rules («правила отказа и возврата»), the fields for notifications to Роскомнадзор, the leak plan («план на утечку») and the recommendation technology rules («правила рекомендательных технологий»). Only from BeRKN templates and the project's data map, legal details («реквизиты») as placeholders, disputed points marked, on every one «не юридическая консультация — покажи юристу». Writes to .berkn/drafts/. Use when the plan has approved «документы» items or the person asks «сделай политику конфиденциальности», «согласие на обработку», «оферту», «поля для уведомления РКН».
---

# BeRKN · stage 4 · document drafts

Goal: drafts that match what the service really does. The lawyer edits the wording, not the facts.

**Knowledge:** `../../knowledge/` from this file (in the plugin — `${CLAUDE_PLUGIN_ROOT}/knowledge/`); otherwise
`.claude/berkn/knowledge/` → `~/.claude/berkn/knowledge/` → `.agents/berkn/knowledge/`.
If the plugin path still has `$` and curly braces (the folder was not substituted) — find with Glob
`**/plugins/cache/berkn/berkn/*/knowledge/` in `~/.claude` (or in the folder from `CLAUDE_CONFIG_DIR`), the newest version.

## Before you start

1. `.berkn/plan.md` — lines of section А with «Кто: документы», approved with «ок» (all А lines) or by numbers («ок А1»).
   If the person asked for a document themselves without a plan — you first need
   the data map: no audit report — do step 2 of [berkn-audit](../berkn-audit/SKILL.md) (only the map).
2. Data map — from the latest `.berkn/report-*.md`.
3. Rules and placeholders — [templates/README.md](../../knowledge/templates/README.md). Read it in full.
4. **Does the document already exist?** Look in the report and in the script output («Страницы документов»), in the
   code and on the site: policy («политика»), consent («согласие»), offer («оферта»), refund rules («правила
   возврата»). If it exists — the draft **does not replace** it: check it against the data map and the template and
   write a list of edits (what to add, fix, remove — with a quote of the place) to
   `.berkn/drafts/<шаблон>-pravki.md`. New text from the template — only if there is no document.

## How to build a draft

1. Take the template from `templates/` that fits the item (table in the templates README).
2. Facts — **only from the data map**: fields, purposes, services and countries, terms, deletion method. Not in the
   map — you don't write it; you don't know — `{{УТОЧНИТЬ: что именно}}`.
3. Legal details («реквизиты») — only placeholders: `{{ФИО_ИЛИ_НАИМЕНОВАНИЕ}}`, `{{ИНН}}`, `{{ОГРН_ИЛИ_ОГРНИП}}`,
   `{{АДРЕС}}`. You don't invent them, don't ask for them, don't take "similar" ones from the code. Plausible numbers
   are a gross error.
4. Service name, site address, @bot, prices — may be taken from the code, with the note «проверь».
5. Variants `**[ЕСЛИ …]**` (database in Russia, login, counters, notifications) — by the statuses of the items in the
   report, rules 7 and 8 in the templates README: keep one paragraph, remove the marker. «✓ со слов владельца» (an
   answer in `state.md`) — also ✓. Item ✗ or «?» — keep «НЕ ПУБЛИКОВАТЬ» and the plan line number; the document does
   not claim what the audit found false.
6. Disputed spots — `[спорно]` right in the text, and next to it what to decide with the lawyer. You don't remove the
   template's marks.
7. The banner at the top «Черновик BeRKN. Не юридическая консультация — покажи юристу» — in every file.
8. Version and date on every document. Blocks you don't need — delete them, don't leave them empty.
9. You write in Russian, in plain words, addressing the reader with «вы» (unless the site itself uses «ты»): the
   document is read by the user, not only by a lawyer.

## Cross-checking documents

Purposes in the policy = purposes in the consent = purposes in the РКН notification fields (`rkn-notice-fields`).
Services and countries in the policy = recipients in the data map. A mismatch — fix it in the draft and tell the person.

## Where to put it

`.berkn/drafts/<имя-шаблона>.md` (for example, `.berkn/drafts/privacy-policy.md`); edits to an existing document —
`.berkn/drafts/<имя-шаблона>-pravki.md`. You don't publish to the site's pages: that comes after the lawyer, as a
separate «код» plan item with a new «ок».

Mark the items in `plan.md` (`[x]` / `[~]` / `[!]` with a note) and update `.berkn/state.md`. If you are a subagent
and writing the file was denied — do not get around the ban: return each draft as text (the file name in the first line)
and the marks; the main session will write them.

## Not allowed

- Writing documents "from the internet" or from memory, without a template and the data map.
- Removing the banner, the [спорно] and [не проверено] marks.
- Filling in and submitting notifications on pd.rkn.gov.ru — the fields are in the draft, the person submits.
- Entering the person's full name («ФИО»), ИНН, passport or address, even if they sent them: leave the placeholder and
  say that they need to be entered in the document itself on the site.

End of work: list of drafts, what the person fills in (placeholders), which drafts are «НЕ ПУБЛИКОВАТЬ» for now and
which plan line lifts that, what to show the lawyer (all [спорно]).
