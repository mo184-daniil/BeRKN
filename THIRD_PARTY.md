# Чужие части и их лицензии

> Скиллы, агенты и чек-лист BeRKN написаны заново по-русски под наш конвейер и нормы на 02.12.2026. Из открытых
> репозиториев взяты идеи и отдельные правила — только из репозиториев под MIT; они пересказаны, а не
> скопированы. В комментарии в начале каждого агента сказано, что откуда взято. Лицензии сверены 02.12.2026 по
> файлу LICENSE в корне каждого репозитория.

## Что откуда взято

| Источник | Файлы | Лицензия, правообладатель | Куда в BeRKN | Что взято |
|---|---|---|---|---|
| [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) | `engineering/engineering-privacy-engineer.md` | MIT, (c) 2025 AgentLand Contributors | `agents/rkn-auditor.md`, `knowledge/data-map.md` | Карта данных: поле → хранилище → цель → основание → срок → удаление |
| [imnadsa/152fz-data-audit-skill](https://github.com/imnadsa/152fz-data-audit-skill) | `skills/data-privacy-audit` | MIT, (c) 2026 imnadsa | `agents/rkn-auditor.md`, `skills/berkn-audit` | Проверять по факту; все внешние адреса; шаг про ИИ и ФИО; мессенджеры; три варианта на поток; «что уже сделано правильно» |
| [duduev/rkn-compliance](https://github.com/duduev/rkn-compliance) | `skills/compliance/ru-website-legal-compliance` | MIT, (c) 2026 duduev | `agents/rkn-auditor.md`, `agents/rkn-docs.md`, `skills/berkn-audit` | Счётчик в layout без проверки согласия; согласие пишется, но не читается; не выдумывать реквизиты; «штраф × вероятность» |

## Если хочешь поставить их отдельно

Оба RKN-скилла хорошие, но их лучшие части уже внутри `rkn-auditor`. Перед установкой любого чужого скилла прочитай
его файлы: у скилла с доступом к терминалу те же права, что у тебя.

| Скилл | Наша оценка (из 5) | Как поставить | Зачем |
|---|---|---|---|
| [152fz-data-audit-skill](https://github.com/imnadsa/152fz-data-audit-skill) → `skills/data-privacy-audit` | 5 | скопировать папку скилла в `.claude/skills/` | Второй взгляд на карту данных |
| [rkn-compliance](https://github.com/duduev/rkn-compliance) → `ru-website-legal-compliance` | 4 | `npx skills add duduev/rkn-compliance` | Второй взгляд на сайт и документы |

## Только ссылки, без заимствования текста

| Источник | Лицензия | Почему не взяли |
|---|---|---|
| [contains-studio/agents](https://github.com/contains-studio/agents) → `legal-compliance-checker` | нет лицензии | Заброшен с 07.2025; без лицензии текст переносить нельзя |
| [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) → `legal-advisor` | не сверяли: текст не брали | В шаблоне отчёта — готовые цифры, агент будет их повторять |
| Рилсы из [SOURCES.md](SOURCES.md) | нет лицензии | Только темы, пересказ и ссылки; расшифровок нет |

## Текст лицензии MIT

Одинаков для всех источников из первой таблицы, отличается только строка правообладателя:

```
Copyright (c) 2025 AgentLand Contributors
Copyright (c) 2026 imnadsa
Copyright (c) 2026 duduev
```

```
MIT License

Copyright (c) <год> <правообладатель — см. список выше>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
