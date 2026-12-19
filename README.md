# BeRKN — закон РФ для твоего онлайн-сервиса

[![Русский](https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-FB5E01?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/English-555555?style=for-the-badge)](README.en.md)

Ты запускаешь сайт, SaaS или Telegram-бота в России. Если сервис собирает хотя бы почту или Telegram ID, ты
оператор персональных данных (ПД — любые сведения о человеке) — самозанятый, ИП или компания, неважно.
BeRKN — набор скиллов и агентов для Claude Code (и Codex, Cursor), который проверяет твой проект по закону:
находит нарушения в коде и на сайте, составляет план, после твоего «ок» исправляет код и готовит черновики
документов, а потом проверяет, что всё закрыто.

> **Не юридическая консультация.** BeRKN собирает факты и черновики. Документы перед запуском покажи юристу.
> Спорное помечено [спорно], не сверенное с первоисточником — [не проверено]. Нормы и штрафы — на 02.12.2026, дополнено 08.12 и 19.12.2026.

## Зачем

Несколько штрафов для ИП и компаний (КоАП, на 08.12.2026; полная таблица — [knowledge/fines.md](knowledge/fines.md)):

| Нарушение | Статья | Штраф |
|---|---|---|
| Обработка данных без согласия | 13.11 ч. 1 | ИП 50–100 тыс. ₽, компания 150–300 тыс. ₽ |
| Вход через Google, Apple и другие иностранные сервисы | 13.55 | компания 500–700 тыс. ₽ |
| Лента «Для вас» по действиям пользователя без правил и пометки | 13.56 | компания 500–700 тыс. ₽ |
| База с данными россиян за рубежом | 13.11 ч. 8 | 1–6 млн ₽ |
| Не сообщил в РКН об утечке | 13.11 ч. 11 | 1–3 млн ₽ |
| Утечка | 13.11 ч. 12–15 | от 3 млн ₽ до оборотного штрафа |

## Установка

### 1. Claude Code — одной командой

```
/plugin marketplace add mo184-daniil/BeRKN
/plugin install berkn@berkn
```

Команда — `/berkn:berkn` (у плагинов перед именем скилла стоит имя плагина). Можно и просто написать
«проверь проект по РКН».

### 2. Claude Code — вручную

Скачай репозиторий рядом с проектом и скопируй папки. Из корня своего проекта:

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

Для всех проектов сразу — то же самое, но в `~/.claude/` вместо `.claude/`. Команда — `/berkn`.

### 3. Codex и Cursor

Оба читают скиллы из `.agents/skills/`, а правила — из `AGENTS.md` в корне проекта.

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

Уже есть свой `AGENTS.md` — не затирай его, допиши содержимое BeRKN в конец.

## Как пользоваться

Скажи ИИ одно из:

- `/berkn` — пройти всё по шагам;
- «проверь проект по РКН, ничего не меняя»;
- «можно ли оставить вход через Google?»;
- «шлю тексты клиентов в ChatGPT — это законно?»;
- «сделай политику конфиденциальности по моему коду»;
- «я делаю Telegram-бота с Mini App — что нужно по закону?»;
- «проверь, что исправлено».

Что будет:

| Этап | Что | Где результат |
|---|---|---|
| 0 | Скрипт `scripts/rkn_scan.py` ищет по коду и сайту без ИИ, бесплатно | `.berkn/scan-<дата>.md` |
| 1 | Аудит по чек-листу: карта данных, что нарушено и где | `.berkn/report-<дата>.md` |
| 3 | План: строки А — исправит агент, С — делаешь сам, Ю — решает юрист | `.berkn/plan.md` |
| — | **Стоп: ждёт твоё «ок»** — «ок» (все строки А) или «ок А1, А3» (только эти) | |
| 4 | Правки в коде и черновики документов | код, `.berkn/drafts/` |
| 5 | Повторная проверка исправленного | `.berkn/report-<дата>.md` |

Статусы в отчёте: ✓ есть · ~ частично · ✗ нет или нарушение · ? не проверить отсюда · — не относится.
У скрипта свои пометки: ✗ — скорее всего нарушение · ! — проверь глазами · i — для карты данных.

Папка `.berkn/` создаётся в корне той рабочей копии, где открыт агент (в git worktree — в нём, а не в главной копии).
Внутри сразу лежит `.gitignore` со строкой `*`: карта данных и найденные дыры в git не попадут, а сам репозиторий
не меняется. Хочешь иначе — допиши `.berkn/` в `.git/info/exclude` (только у тебя) или в `.gitignore` проекта.

Скрипт можно запустить и сам, без ИИ (Python 3.10+, ничего ставить не нужно). Где он лежит:
- скачал репозиторий — `scripts/rkn_scan.py` в его папке;
- поставил плагином — `~/.claude/plugins/cache/berkn/berkn/<версия>/scripts/rkn_scan.py` (в Windows
  `%USERPROFILE%\.claude\plugins\cache\berkn\berkn\<версия>\scripts\rkn_scan.py`);
- скопировал вручную — `scripts/` рядом с папкой `knowledge/`.

```
python путь/к/rkn_scan.py путь/к/проекту
python путь/к/rkn_scan.py путь/к/проекту --url https://сайт.ru --url https://сайт.com --out .berkn/scan.md
python путь/к/rkn_scan.py путь/к/проекту --url https://сайт.ru --page /api/auth/methods
python путь/к/rkn_scan.py путь/к/проекту --exclude drafts --exclude "content/old/*"
```

- `--url` — только свой сайт, только GET и HEAD (без входа и форм); сайтов несколько — `--url` на каждый. С `--url`
  проверка идёт 1–3 минуты. `--page` — ещё одна публичная страница или публичный адрес API на каждом сайте.
- В PowerShell 5.1 не добавляй `2>&1`: ход работы идёт в stderr, и каждая строка станет красной «ошибкой».
- Папки документации, тестов и заметок (`docs`, `tests`, `notes` …) и заметки `.md` вне страниц скрипт по умолчанию
  не сканирует — иначе треть находок ложные. Что пропущено — в начале вывода. Свои исключения — `--exclude` или файл
  `.berkn/ignore`, вернуть всё — `--no-default-excludes`.
- Страницы документов, которые собирает код (`/legal/[slug]`), помечаются «собирается динамически». Сайт-SPA без
  JavaScript пустой — скрипт так и пишет: «не видно без JS».
- В Windows кириллица не ломается, ход работы виден сразу: `PYTHONIOENCODING` и `python -u` не нужны. Код выхода 0 и
  при находках — находка не поломка скрипта.

## Что внутри

```
BeRKN/
  skills/berkn/          главный скилл: ведёт по этапам, стоп перед правками
  skills/berkn-audit/    этапы 0–1: скрипт и аудит
  skills/berkn-plan/     этап 3: план
  skills/berkn-fix/      этап 4: правки в коде
  skills/berkn-docs/     этап 4: черновики документов
  skills/berkn-recheck/  этап 5: повторная проверка
  agents/                rkn-auditor (только чтение), rkn-fixer (код), rkn-docs (документы) — для Claude Code
  knowledge/checklist/   чек-лист: индекс + 8 групп (регистрация, оплата, реклама, вход, данные за рубежом,
                         утечка, ИИ-сервисы, Telegram-бот / Mini App)
  knowledge/templates/   шаблоны документов с плейсхолдерами
  knowledge/             штрафы, карта данных, как исправлять, реклама, форматы, источники норм
  scripts/rkn_scan.py    бесплатная проверка без ИИ
  tests/                 автотесты скрипта, шаблонов и ссылок — для тех, кто правит BeRKN
```

## Чего BeRKN не делает

- Не подаёт уведомления в РКН, не подтверждает домен на Госуслугах, не заключает договоры — это делаешь ты.
  BeRKN готовит черновик полей.
- Не просит паспорт, ИНН, ФИО. В документах — плейсхолдеры `{{ИНН}}`, их заполняешь ты.
- Не открывает `.env` и файлы с ключами, не выгружает данные пользователей из базы.
- Не коммитит, не деплоит, не ставит пакеты.
- Не заменяет юриста.
- Не ищет уязвимости и не атакует сайт — это BeSecurity. Правила площадок и SEO — BeSEO.

## Источники

- Нормы и штрафы — [knowledge/law-sources.md](knowledge/law-sources.md).
- Рилсы и репозитории, из которых собрано, — [SOURCES.md](SOURCES.md).
- Чужие части и лицензии — [THIRD_PARTY.md](THIRD_PARTY.md).

Лицензия — MIT, [LICENSE](LICENSE).

## Об авторе

Привет! Я моушен-дизайнер, тимлид в performance-рекламе. Не программист: продукты собираю с ИИ-агентами — как и те, для кого этот набор.

В Telegram-канале [беЦк](https://t.me/danil_betsk) рассказываю, как делаю продукты с ИИ, и выкладываю бесплатные материалы.

[![Telegram: беЦк](https://img.shields.io/badge/Telegram-%D0%B1%D0%B5%D0%A6%D0%BA-26A5E4?logo=telegram&logoColor=white)](https://t.me/danil_betsk)

Этот набор — один из шагов перед запуском: защита — [BeSecurity](https://github.com/mo184-daniil/BeSecurity), закон РФ — [BeRKN](https://github.com/mo184-daniil/BeRKN), SEO и продвижение — [BeSEO](https://github.com/mo184-daniil/BeSEO).
