---
name: berkn-plan
description: BeRKN stage 3 — turns the audit report against Russian law into a fix plan, what the agent fixes (code, document drafts), what you do yourself (notifications to РКН, Госуслуги, dashboards), what the lawyer decides. Writes .berkn/plan.md and stops, waits for «ок». Use when .berkn/report-*.md exists and the person asks «составь план», «что чинить первым», «план по РКН», or the main berkn skill has reached stage 3.
---

# BeRKN · stage 3 · plan

Goal: a short to-do list in order, each with who does it. You fix nothing.

**Knowledge:** `../../knowledge/` from this file (in the plugin — `${CLAUDE_PLUGIN_ROOT}/knowledge/`); otherwise
`.claude/berkn/knowledge/` → `~/.claude/berkn/knowledge/` → `.agents/berkn/knowledge/`.
The plugin path still has `$` and curly braces (the folder was not substituted) — find it with Glob
`**/plugins/cache/berkn/berkn/*/knowledge/` in `~/.claude` (or in the folder from `CLAUDE_CONFIG_DIR`), the newest version.

## What to read

`.berkn/state.md` and the latest `.berkn/report-*.md`. No report — audit first
([berkn-audit](../berkn-audit/SKILL.md)). Open the checklist group files only for the items that go into the plan
(section «How to fix»).

## How to build it

1. All ✗ go into the plan, and those «?» where it is clear what to do. The other «?» — as a line «тебе проверить».
2. Order — as in the report: «fine × probability». First what is needed before registration and payment open.
3. Who — and right away the plan section (each section has its own numbering, format — [formats.md](../../knowledge/formats.md)):
   - **код** (section А) — an edit in the project per [fix-patterns.md](../../knowledge/fix-patterns.md): checkboxes and
     recording consent, counters after consent, remove foreign login, company details («реквизиты») in the footer (as
     placeholders), links to documents, subscription cancellation, depersonalisation («обезличивание») before AI;
   - **документы** (section А) — a draft from [templates/](../../knowledge/templates/README.md) into `.berkn/drafts/`;
   - **ты** (section С, «сам») — what the agent cannot or must not do: notifications on pd.rkn.gov.ru, domain
     confirmation on Госуслуги, the database region in the hosting panel, fiscal receipts («чеки»), the contract with
     the payment provider, ad labelling in ЕРИР;
   - **юрист** (section Ю) — all [спорно] items and finished drafts.
4. Moving the database to Russia and changing the payment provider are not «код»: it is the person's decision. Write
   «ты», and in the note — what the agent will prepare after the decision.
5. Documents are needed before code: the checkboxes refer to the consent version. If the plan has both — first the
   «документы» row, then «код».
6. Each item is one row: number (А1, С1, Ю1), ID, what exactly to do. No retelling of the checklist.
   A «код + ты» item is two rows: А (what the agent does) and С (what you do); in the note of the А row — «после С…».

## What to write

`.berkn/plan.md` per [formats.md](../../knowledge/formats.md), status «ждёт «ок»», all marks `[ ]`.
`.berkn/state.md`: stage «ждёт «ок»», next step «ответь „ок“ или „ок А1, А3“».

## Stop

Show the person: how many А rows (the agent does), how many С (you do yourself), how many Ю (the lawyer). Ask:
«Что исправить? „ок“ — все строки А, „ок А1, А3“ — только эти. Строки С и Ю — твои и юриста, „ок“ их не касается».
Edit nothing until the answer. Write the answer into `plan.md`: the «Одобрено» field — as the person wrote it, status
«в работе».

Right there, ask the questions only the person knows the answer to — without them the documents stay «НЕ ПУБЛИКОВАТЬ»:
- З1 «?» (the database country is not visible from the code): «Где стоит база? Напиши одной строкой: сервис и город или страну —
  например, „Postgres на моём VPS в Timeweb, Москва“». Right away add a hint for their case from
  [5-abroad.md](../../knowledge/checklist/5-abroad.md), З1 «How to check»: cloud — the region in the panel; own database
  on a server — the data-centre country in the hosting dashboard.
- З8 — where else, besides the service database, customer data is kept (spreadsheets, forms, Notion, CRM, files at
  the accountant's); Р6 — where the mailing addresses come from and whether an AI agent writes cold emails. Take the
  questions word for word from «How to check» in [З8](../../knowledge/checklist/5-abroad.md) and
  [Р6](../../knowledge/checklist/1-registration.md). Do not ask for the files themselves.
- З4, Р9 — whether the notification to РКН was filed and when (if the plan has such С rows).

The answer goes into `state.md` as a line «Со слов владельца: …» with the date ([formats.md](../../knowledge/formats.md));
mark the С row `[x]`, in the note — «со слов владельца». Database in Russia — З1 «✓ со слов владельца»; abroad — З1 ✗,
the row stays. З8 and Р6 — the same. No answer — mark nothing; you will ask at stage 5.
