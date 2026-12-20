# File formats in the user's project

> Everything BeRKN writes lives in the `.berkn/` folder at the root of the **current working copy** — where the agent
> is open (`git rev-parse --show-toplevel`; without git — the current folder). There are no secrets there, but there
> is the data map and the holes found, so the folder must not get into git: when you create it, immediately put
> `.berkn/.gitignore` in it with one line `*` (the folder ignores itself; the script with `--out .berkn/…` does this
> itself). The repository does not change because of this, and it works in a git worktree. Other options — only if
> the person wants them: the line `.berkn/` in `.git/info/exclude` (local, only for them) or in the project's
> `.gitignore` (an edit of the repository — only with «да»).
> **Git worktree** (a separate working copy; in its root `.git` is a file): `.berkn/` is created in the worktree, not
> in the main copy — a session from a worktree cannot write there. Tell the person where the report lives and that
> the folder disappears when the worktree is deleted; continue in the same copy.
> The format is fixed and short: the next stage reads only what it needs.

```
.berkn/
  .gitignore            one line «*»: the folder does not get into git
  ignore                your own exclusions for the script (optional): one pattern per line, # — comment
  state.md              where we stopped — any stage reads it first
  scan-<ГГГГ-ММ-ДД>.md  script output (stage 0); all sites in one run (--url for each)
  scan-<ГГГГ-ММ-ДД>-<домен>.md   if sites were run separately: its own file for each, do not overwrite
  scan-<ГГГГ-ММ-ДД>-recheck.md   repeat run at stage 5
  report-<ГГГГ-ММ-ДД>.md audit report (stage 1), extended at stage 5
  plan.md               plan and marks (stages 3–5)
  drafts/               document drafts (stage 4, rkn-docs); <шаблон>-pravki.md — edits to a finished document
```

Who writes: the report and `state.md` — the main session (the `rkn-auditor` agent does not write files, it returns
their text: a subagent is sometimes forbidden to write reports). `rkn-docs` and `rkn-fixer` write drafts, edits and
marks themselves; if writing is forbidden, they return the text and the main session writes it.

## state.md

```markdown
# BeRKN · состояние
- Этап: 0 скрипт | 1 аудит | 3 план | ждёт «ок» | 4 исправление | 5 повторная проверка | готово
- Дата: ГГГГ-ММ-ДД
- Продукт: сайт | SaaS | Telegram-бот | Mini App | …; оплата: да/нет; вход: да/нет; ИИ-API: да/нет
- Группы: Р, З, У, В, О, РК, ИИ, Т
- Сайты: https://…ru · https://…com (или «нет — только код»)
- Сводка: ✗ N · ~ N · ? N · ✓ N · — N
- Со слов владельца: З1 — Postgres на VPS Timeweb, Москва (ГГГГ-ММ-ДД) · З8 — нигде (ГГГГ-ММ-ДД) · З4 — уведомление подано ГГГГ-ММ-ДД
- Выложено: нет | ГГГГ-ММ-ДД (правки этапа 4 на рабочем сайте — со слов владельца)
- Файлы: report-ГГГГ-ММ-ДД.md · plan.md · drafts/
- Следующий шаг: одна строка
```

«Со слов владельца» (the owner's words) — answers to what is not visible from the code (the country of the database,
spreadsheets with customers, notifications already filed): one line per item, as the person wrote it, with a date.
Through it the item gets «✓ со слов владельца» (or ✗, if the answer is «за рубежом»), and the drafts get the ✓ variant
([rule 8](templates/README.md#правила)). «Выложено» (deployed) — the stage 4 edits are already on the live site:
until then the recheck looks only at the code.

## report-<дата>.md

```markdown
# BeRKN · отчёт · ГГГГ-ММ-ДД
> Не юридическая консультация — покажи юристу. Нормы на 02.12.2026.

## Главное за 30 секунд
- Критично: …
- Сделать сегодня: …
- Подать самому: …

## Карта данных
| Поле | Где хранится (сервис, страна) | Зачем | Основание | Срок | Как удаляется | Кому уходит (сервис, страна) |

## По пунктам
| ID | Статус | Где (файл:строка или адрес) | Что сделать | Кто |
Статус: ✓ есть · ~ частично (сделано не везде или не до конца — в «Что сделать» пишешь, чего не хватает) ·
✗ нет или нарушение · ? не проверить отсюда (что открыть человеку) · — не относится.
Примеры «~»: иностранный вход отключён на .ru, но есть на .com, который тоже для россиян (русский язык, рубли)
[спорно]; политика есть, но без части полей карты данных; согласие отдельное, но галочка у одной из двух форм.
Второй домен для зарубежной аудитории (другой язык, цены не в рублях) — не «~»: статус по российскому домену и
строка юристу [спорно]. «✓ со слов владельца» — ✓, который подтвердил человек, а не код.
Кто: код (rkn-fixer) · документы (rkn-docs) · ты · юрист.

## Находки по приоритету (штраф × вероятность)
1. ID — что, где, статья и штраф из fines.md

## Уже сделано правильно

## Тебе и юристу
- подать: … · подтвердить: … · показать юристу: … (все пункты [спорно])

## Повторная проверка (этап 5)
| ID | Было | Стало | Как проверил |
```

## plan.md

```markdown
# BeRKN · план · ГГГГ-ММ-ДД
Статус: ждёт «ок» | в работе | готово
Одобрено: —

Как ответить: «ок» — все строки А; «ок А1, А3» — только эти строки. Строки С и Ю «ок» не одобряет:
их делаешь ты сам или решает юрист.

## А · делает агент (код и черновики документов)
| № | ID | Что сделать | Кто | Отметка | Заметка |
|---|---|---|---|---|---|
| А1 | Р3 | Черновик отдельного согласия | документы | [ ] | |
| А2 | В1 | Убрать кнопки Google и Apple, оставить вход по телефону | код | [ ] | после С2 |

## С · делаешь ты сам
| № | ID | Что сделать | Отметка | Заметка |
|---|---|---|---|---|
| С1 | З1 | Выбрать базу в РФ и перенести данные | [ ] | после решения агент подготовит план переезда |
| С2 | В2 | Завести вход по телефону или Яндекс ID / VK ID (кабинет и ключи — твои) | [ ] | |
| С3 | Р9 | Подать уведомление в РКН | [ ] | черновик полей — drafts/rkn-notice-fields.md |

## Ю · решает юрист
| № | ID | Что решить | Отметка | Заметка |
|---|---|---|---|---|
| Ю1 | В4 | Оставлять ли вход по почте и паролю | [ ] | [спорно] |

Отметки: [ ] не начато · [x] сделано · [~] сделано частично · [-] отложено · [!] не вышло (почему — в заметке).
Правка в коде есть, но на сайт ещё не выложена — `[x]` и в заметке «ждёт выкладки». Такую строку не переделывают;
её снимает повторная проверка после выкладки.
```

Plan numbering rules:
- Three separate counts: **А1, А2…** — the agent's rows (`код` and `документы`), **С1, С2…** — what you do yourself,
  **Ю1, Ю2…** — the lawyer's decisions. This way «ок А1, А3» always means rows the agent can do.
  The letter С («сам»), not Т: Т1–Т12 are the Telegram items in the checklist, they are easy to mix up.
- A «код + ты» row is split into two: the agent's part is an А row, your part is a С row; in the note — «после С2».
- A row number does not change until the end of the plan. A new row gets the next number of its letter.
- The «Одобрено» field records the person's answer as is: «ок» or «ок А1, А3».

Rules for all stages:
- Do not put ✓ by default. Not found — ✗ or «?», not «probably there».
- The fine amount — only from [fines.md](fines.md), with a link to the article.
- The marks [спорно] and [не проверено] are passed on as they are, not presented as fact.
- No full names, ИНН, passports, keys or database rows in the `.berkn/` files.
