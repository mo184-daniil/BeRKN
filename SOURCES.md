# Sources: reels and repositories

> Reels are short videos by lawyers and developers on Instagram. Here only the code, our retelling of the topic, the author and the link;
> there are no transcripts. The authors' numbers and promises were rechecked against the texts of the laws on 02.12.2026: what was not
> confirmed is corrected or marked [не проверено] in the checklist. Texts of the laws — [knowledge/law-sources.md](knowledge/law-sources.md).

## Reels

| Code | What it is about (our retelling) | Author | Reel |
|---|---|---|---|
| `DYC0YjuIk_K` | What an online business is fined for: personal data and income promises | Полина Рылькова — юрист / Лицензия Оферта Договор Реклама | [open](https://www.instagram.com/p/DYC0YjuIk_K/) |
| `Db2vXVwsq70` | 4 more items for a site built with neural networks: agreement, cookie banner, requisites, age | Ирина Лис / Дизайнер / Сайты для бизнеса | [open](https://www.instagram.com/p/Db2vXVwsq70/) |
| `Db8j7GgIlrK` | Domains .ru/.рф/.su: the administrator must confirm through Госуслуги, otherwise the domain cannot be renewed | Максим Диденко / о маркетинге с любовью ☯ | [open](https://www.instagram.com/p/Db8j7GgIlrK/) |
| `DcBdg9JMasQ` | Which documents a site needs: the policy is not a template, the purposes must match the notification | САБИНА - ЮРИСТ БИЗНЕСА И ИНФОБИЗНЕСА | [open](https://www.instagram.com/p/DcBdg9JMasQ/) |
| `DcByXabMIjS` | РКН fines the self-employed too: 152-ФЗ does not depend on the form | САБИНА - ЮРИСТ БИЗНЕСА И ИНФОБИЗНЕСА | [open](https://www.instagram.com/p/DcByXabMIjS/) |
| `DgFlIFHiJab` | Top 3 ways to lose millions on vibe coding: a key in GitHub, personal data in ChatGPT without consent, no РКН notification | sakharov_tech | [open](https://www.instagram.com/p/DgFlIFHiJab/) |
| `DeuKBlMImL7` | An audit in 10 characters: /.env, /.git and an archive with the database in the site root are served to anyone | advanceservice2 | [open](https://www.instagram.com/p/DeuKBlMImL7/) |
| `DfMXGJSopsg` | A table with clients on Google Drive is a database of Russians abroad | dzhavatxanov | [open](https://www.instagram.com/p/DfMXGJSopsg/) |
| `Dgur2pGN8qV` | An AI agent finds companies by itself and writes them cold emails | alex.proreels | [open](https://www.instagram.com/p/Dgur2pGN8qV/) |
| `DfpVh8igjzP` | Collecting contacts from other people's sites | harsh.times | [open](https://www.instagram.com/p/DfpVh8igjzP/) |

## Where used

| Code | Checklist items | What we clarified against the law |
|---|---|---|
| `DYC0YjuIk_K` | Р2, Р3, Р6, Р9, О1, РК5 | An income promise is a sign of false advertising (ч. 3 ст. 5 38-ФЗ), no ФАС decisions about online courses specifically were found |
| `Db2vXVwsq70` | Р4, Р7, Р8; age labeling — a note in group Р | Banner: «Отказаться» must work — the counter does not load until «Принять» |
| `Db8j7GgIlrK` | Р10 | 569-ФЗ of 29.12.2025, from 01.09.2026; the transition period per reviews — until 18.01.2027, registrars already demand confirmation now |
| `DcBdg9JMasQ` | Р2, Р9, Т6 | Purposes in the policy = purposes in the notification; fine amounts — per the КоАП version after 420-ФЗ |
| `DcByXabMIjS` | header of group Р, [fines](knowledge/fines.md) | An operator can be an individual too (п. 2 ст. 3 152-ФЗ); a self-employed person answers as a citizen [спорно] |
| `DgFlIFHiJab` | ИИ1–ИИ5, З3, З4, Р9 | Transfer abroad — notification under ст. 12 and a check against the list of countries (Приказ РКН № 253) |
| `DeuKBlMImL7` | У1; leak addresses in `scripts/rkn_scan.py --url` | The script makes only HEAD requests and does not download the content; a full check is BeSecurity |
| `DfMXGJSopsg` | З8 | The amounts matched КоАП 13.11 ч. 8–9; whether one file counts as a "database" is [спорно] |
| `Dgur2pGN8qV` | Р6 | The sender proves the consent (ч. 1 ст. 18 38-ФЗ), whoever writes the email |
| `DfpVh8igjzP` | Р6, У5 | "Public availability" has not been a basis since 01.03.2021 (519-ФЗ) |

## Repositories

| Repository | License | What was taken | Where |
|---|---|---|---|
| [imnadsa/152fz-data-audit-skill](https://github.com/imnadsa/152fz-data-audit-skill) | MIT | Ideas: check by fact, all external addresses, a step about AI and full names, messengers, three options per flow, "what is already done right" | `rkn-auditor`, `berkn-audit` |
| [duduev/rkn-compliance](https://github.com/duduev/rkn-compliance) | MIT | Ideas: counter in the layout without a consent check, consent is not read, do not invent requisites, "fine × probability" | `rkn-auditor`, `berkn-audit`, `rkn-docs` |
| [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) → `engineering/engineering-privacy-engineer.md` | MIT | Data map "field → storage → purpose → basis → term → deletion" | `knowledge/data-map.md`, `rkn-auditor` |

Details on the licenses — [THIRD_PARTY.md](THIRD_PARTY.md).
