# BeRKN — Russian law for your online service

[![Русский](https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-555555?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/English-FB5E01?style=for-the-badge)](README.en.md)

You're launching a website, SaaS or Telegram bot in Russia. If the service collects even an email or a Telegram ID, you
are a personal data operator (personal data is any information about a person) — whether you're self-employed, a sole
proprietor or a company. BeRKN is a set of skills and agents for Claude Code (and Codex, Cursor) that checks your
project against the law: it finds violations in the code and on the site, drafts a plan, fixes the code and prepares
draft documents after your «ок» ("ok"), and then checks that everything is closed.

> **Not legal advice.** BeRKN gathers facts and drafts. Show the documents to a lawyer before launch.
> Disputed points are marked [спорно] (disputed), points not checked against the primary source — [не проверено]
> (not verified). Laws and fines are as of 2 December 2026, updated 8 and 19 December 2026.

The kit is about Russian law, so its checklists and document templates are written in Russian.

## Why

Some fines for sole proprietors and companies (Code of Administrative Offences, КоАП, as of 8 December 2026; the full
table is in [knowledge/fines.md](knowledge/fines.md)):

| Violation | Article | Fine |
|---|---|---|
| Processing data without consent | 13.11 part 1 | sole proprietor 50–100 thousand ₽, company 150–300 thousand ₽ |
| Sign-in via Google, Apple and other foreign services | 13.55 | company 500–700 thousand ₽ |
| A personalized "For you" feed without published rules and a notice | 13.56 | company 500–700 thousand ₽ |
| A database with Russians' data abroad | 13.11 part 8 | 1–6 million ₽ |
| Not reporting a leak to RKN | 13.11 part 11 | 1–3 million ₽ |
| A leak | 13.11 parts 12–15 | from 3 million ₽ up to a turnover-based fine |

## Installation

### 1. Claude Code — one command

```
/plugin marketplace add mo184-daniil/BeRKN
/plugin install berkn@berkn
```

The command is `/berkn:berkn` (plugins put the plugin name before the skill name). You can also just write
"check my project for RKN compliance" (in Russian: «проверь проект по РКН»).

### 2. Claude Code — manually

Download the repository next to your project and copy the folders. From your project root:

bash:

```bash
git clone https://github.com/mo184-daniil/BeRKN ../BeRKN
mkdir -p .claude/agents .claude/skills .claude/berkn
cp ../BeRKN/agents/*.md .claude/agents/
cp -r ../BeRKN/skills/* .claude/skills/
cp -r ../BeRKN/knowledge ../BeRKN/scripts .claude/berkn/
```

PowerShell:

```powershell
git clone https://github.com/mo184-daniil/BeRKN ..\BeRKN
New-Item -ItemType Directory -Force .claude\agents, .claude\skills, .claude\berkn | Out-Null
Copy-Item ..\BeRKN\agents\*.md .claude\agents\
Copy-Item ..\BeRKN\skills\* .claude\skills\ -Recurse
Copy-Item ..\BeRKN\knowledge, ..\BeRKN\scripts .claude\berkn\ -Recurse
```

For all projects at once — the same, but into `~/.claude/` instead of `.claude/`. The command is `/berkn`.

### 3. Codex and Cursor

Both read skills from `.agents/skills/` and rules from `AGENTS.md` in the project root.

bash:

```bash
git clone https://github.com/mo184-daniil/BeRKN ../BeRKN
mkdir -p .agents/skills .agents/berkn
cp -r ../BeRKN/skills/* .agents/skills/
cp -r ../BeRKN/knowledge ../BeRKN/scripts .agents/berkn/
cp ../BeRKN/AGENTS.md ./AGENTS.md
```

PowerShell:

```powershell
git clone https://github.com/mo184-daniil/BeRKN ..\BeRKN
New-Item -ItemType Directory -Force .agents\skills, .agents\berkn | Out-Null
Copy-Item ..\BeRKN\skills\* .agents\skills\ -Recurse
Copy-Item ..\BeRKN\knowledge, ..\BeRKN\scripts .agents\berkn\ -Recurse
Copy-Item ..\BeRKN\AGENTS.md .\AGENTS.md
```

Already have your own `AGENTS.md`? Don't overwrite it — append BeRKN's contents to the end.

## How to use

Tell the AI one of:

- `/berkn` — go through everything step by step;
- "check the project for RKN compliance without changing anything";
- "can I keep Google sign-in?";
- "I send my clients' texts to ChatGPT — is that legal?";
- "write a privacy policy based on my code";
- "I'm building a Telegram bot with a Mini App — what does the law require?";
- "check what's been fixed".

What happens:

| Stage | What | Where the result goes |
|---|---|---|
| 0 | The script `scripts/rkn_scan.py` searches the code and the site without AI, for free | `.berkn/scan-<date>.md` |
| 1 | Audit against the checklist: data map, what's violated and where | `.berkn/report-<date>.md` |
| 3 | Plan: rows А — the agent fixes, С — you do it yourself, Ю — a lawyer decides | `.berkn/plan.md` |
| — | **Stop: waits for your "ok"** — "ok" (all А rows) or "ok А1, А3" (only these) | |
| 4 | Code changes and draft documents | code, `.berkn/drafts/` |
| 5 | Re-check of what was fixed | `.berkn/report-<date>.md` |

Row letters А, С, Ю are Cyrillic.

Statuses in the report: ✓ in place · ~ partly · ✗ missing or a violation · ? can't be checked from here · — not relevant.
The script has its own marks: ✗ — most likely a violation · ! — check by eye · i — for the data map.

The `.berkn/` folder is created at the root of the working copy where the agent is open (in a git worktree — in the
worktree, not in the main copy). It gets a `.gitignore` with a single `*` right away: the data map and the holes found
stay out of git, and the repository itself is not changed. Prefer something else — add `.berkn/` to
`.git/info/exclude` (only on your machine) or to the project's `.gitignore`.

You can also run the script yourself, without AI (Python 3.10+, nothing to install). Where it is:
- cloned the repository — `scripts/rkn_scan.py` in its folder;
- installed as a plugin — `~/.claude/plugins/cache/berkn/berkn/<version>/scripts/rkn_scan.py` (on Windows
  `%USERPROFILE%\.claude\plugins\cache\berkn\berkn\<version>\scripts\rkn_scan.py`);
- copied by hand — `scripts/` next to the `knowledge/` folder.

```
python path/to/rkn_scan.py path/to/project
python path/to/rkn_scan.py path/to/project --url https://site.ru --url https://site.com --out .berkn/scan.md
python path/to/rkn_scan.py path/to/project --url https://site.ru --page /api/auth/methods
python path/to/rkn_scan.py path/to/project --exclude drafts --exclude "content/old/*"
```

- `--url` — only your own site, only GET and HEAD (no login, no forms); several sites — one `--url` each. With
  `--url` the check takes 1–3 minutes. `--page` — one more public page or public API address on every site.
- In PowerShell 5.1 don't add `2>&1`: progress goes to stderr, and every line would turn into a red "error".
- By default the script skips documentation, test and notes folders (`docs`, `tests`, `notes` …) and `.md` notes
  outside page folders — otherwise a third of the findings are false. What was skipped is listed at the top of the
  output. Your own exclusions — `--exclude` or a `.berkn/ignore` file; to scan everything — `--no-default-excludes`.
- Document pages built by code (`/legal/[slug]`) are marked "built dynamically". A single-page app (SPA) is empty
  without JavaScript — the script says so: "не видно без JS" (not visible without JS).
- On Windows Cyrillic doesn't break and progress shows right away: no need for `PYTHONIOENCODING` or `python -u`. The
  exit code is 0 even with findings — a finding is not a script failure.

## What's inside

```
BeRKN/
  skills/berkn/          main skill: leads through the stages, stops before changes
  skills/berkn-audit/    stages 0–1: script and audit
  skills/berkn-plan/     stage 3: plan
  skills/berkn-fix/      stage 4: code changes
  skills/berkn-docs/     stage 4: draft documents
  skills/berkn-recheck/  stage 5: re-check
  agents/                rkn-auditor (read-only), rkn-fixer (code), rkn-docs (documents) — for Claude Code
  knowledge/checklist/   checklist: index + 8 groups (sign-up, payments, ads, sign-in, data abroad,
                         leaks, AI services, Telegram bot / Mini App)
  knowledge/templates/   document templates with placeholders
  knowledge/             fines, data map, how to fix, ads, formats, sources of the laws
  scripts/rkn_scan.py    free check without AI
  tests/                 automated tests of the script, templates and links — for BeRKN contributors
```

## What BeRKN doesn't do

- Doesn't file notifications with RKN, doesn't verify the domain on Gosuslugi, doesn't sign contracts — you do that.
  BeRKN prepares a draft of the fields.
- Doesn't ask for a passport, INN (tax number) or full name. Documents use placeholders like `{{ИНН}}` that you fill in.
- Doesn't open `.env` or key files, doesn't export user data from the database.
- Doesn't commit, deploy or install packages.
- Doesn't replace a lawyer.
- Doesn't look for vulnerabilities or attack the site — that's BeSecurity. Platform rules and SEO — BeSEO.

## Sources

- Laws and fines — [knowledge/law-sources.md](knowledge/law-sources.md).
- Reels and repositories it was built from — [SOURCES.md](SOURCES.md).
- Third-party parts and licenses — [THIRD_PARTY.md](THIRD_PARTY.md).

License — MIT, [LICENSE](LICENSE).

## About the author

Hi! I'm a motion designer and a team lead in performance advertising. I'm not a programmer: I build products with AI agents — just like the people this kit is for.

On my Telegram channel [беЦк](https://t.me/danil_betsk) (in Russian) I share how I build products with AI and post free resources.

[![Telegram: беЦк](https://img.shields.io/badge/Telegram-%D0%B1%D0%B5%D0%A6%D0%BA-26A5E4?logo=telegram&logoColor=white)](https://t.me/danil_betsk)

This kit is one of the steps before launch: security — [BeSecurity](https://github.com/mo184-daniil/BeSecurity), Russian law — [BeRKN](https://github.com/mo184-daniil/BeRKN), SEO and promotion — [BeSEO](https://github.com/mo184-daniil/BeSEO).
