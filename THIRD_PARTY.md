# Third-party parts and their licenses

> The BeRKN skills, agents and checklist were written anew in Russian for our pipeline and the norms as of 02.12.2026. From open
> repositories we took ideas and individual rules — only from repositories under MIT; they are retold, not
> copied. The comment at the start of each agent says what was taken from where. Licenses were checked on 02.12.2026 against the
> LICENSE file in the root of each repository.

## What was taken from where

| Source | Files | License, copyright holder | Where in BeRKN | What was taken |
|---|---|---|---|---|
| [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) | `engineering/engineering-privacy-engineer.md` | MIT, (c) 2025 AgentLand Contributors | `agents/rkn-auditor.md`, `knowledge/data-map.md` | Data map: field → storage → purpose → basis → term → deletion |
| [imnadsa/152fz-data-audit-skill](https://github.com/imnadsa/152fz-data-audit-skill) | `skills/data-privacy-audit` | MIT, (c) 2026 imnadsa | `agents/rkn-auditor.md`, `skills/berkn-audit` | Check by fact; all external addresses; a step about AI and full names; messengers; three options per flow; "what is already done right" |
| [duduev/rkn-compliance](https://github.com/duduev/rkn-compliance) | `skills/compliance/ru-website-legal-compliance` | MIT, (c) 2026 duduev | `agents/rkn-auditor.md`, `agents/rkn-docs.md`, `skills/berkn-audit` | Counter in the layout without a consent check; consent is written but not read; do not invent requisites; "fine × probability" |

## If you want to install them separately

Both RKN skills are good, but their best parts are already inside `rkn-auditor`. Before installing any third-party skill, read
its files: a skill with terminal access has the same rights as you.

| Skill | Our rating (out of 5) | How to install | Why |
|---|---|---|---|
| [152fz-data-audit-skill](https://github.com/imnadsa/152fz-data-audit-skill) → `skills/data-privacy-audit` | 5 | copy the skill folder into `.claude/skills/` | A second look at the data map |
| [rkn-compliance](https://github.com/duduev/rkn-compliance) → `ru-website-legal-compliance` | 4 | `npx skills add duduev/rkn-compliance` | A second look at the site and documents |

## Links only, no text borrowed

| Source | License | Why not taken |
|---|---|---|
| [contains-studio/agents](https://github.com/contains-studio/agents) → `legal-compliance-checker` | no license | Abandoned since 07.2025; without a license the text cannot be carried over |
| [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) → `legal-advisor` | not checked: text not taken | The report template has ready-made numbers, the agent would repeat them |
| Reels from [SOURCES.md](SOURCES.md) | no license | Only topics, retelling and links; no transcripts |

## MIT license text

The same for all sources in the first table, only the copyright holder line differs:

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
