# BeRKN · checklist · index

> One line per item. The agent reads this file and only the groups it needs, not everything.
> Laws and fines — as of 02.12.2026, updated 08.12 and 19.12.2026. Not legal advice: disputed points are marked, show the documents to a lawyer.

## Which groups to read

| Group | File | When to read |
|---|---|---|
| Р · before registration | [1-registration.md](1-registration.md) | always, if you collect at least an email or a Telegram ID |
| З · data abroad | [5-abroad.md](5-abroad.md) | always |
| У · leak | [6-leak.md](6-leak.md) | always |
| В · login | [4-login.md](4-login.md) | the site or app has login or sign-up |
| О · before payment | [2-payment.md](2-payment.md) | you take money or will start soon |
| РК · advertising | [3-ads.md](3-ads.md) | only if the site or bot has ad slots or affiliate links (the script found `РК1`), or you buy or plan paid advertising and seeding posts («посевы»). Otherwise do not read; the script found `РК5` or `РК6` — only those items |
| ИИ · AI services | [7-ai.md](7-ai.md) | the code calls AI APIs (the script found `ИИ1`) |
| Т · Telegram bot / Mini App | [8-telegram.md](8-telegram.md) | optional: the product is a bot or a Mini App (the script found `Т1`); only `З7` about the Bot API — if the bot writes to users, not only to you |

**Severity:** critical — a fine from a hundred thousand rubles, loss of data or of the domain; important — a fine up to a
hundred thousand or a common cause of complaints; nice to have — lowers the risk.
**Checked by:** script — `scripts/rkn_scan.py` (no tokens); agent — reads the code and texts; human — looks for
themselves: government sites, personal accounts, DevTools, the lawyer's decision.
**Marks:** [спорно] — practice or interpretations differ; [не проверено] — not checked against the primary source.
Fines with amounts — [../fines.md](../fines.md).

## Items

| ID | Title | Severity | Checked by |
|---|---|---|---|
| Р1 | Data map: field → where it is stored → why → basis → retention period → deletion | critical | agent + script |
| Р2 | Personal data processing policy («политика обработки ПД») — based on the data map, link in the footer and next to forms | important | script + agent |
| Р3 | Consent to personal data processing («согласие на обработку ПД») — as a separate document | critical | agent |
| Р4 | User agreement («пользовательское соглашение») or public offer («оферта») | important | script + agent |
| Р5 | Checkboxes in the form: not pre-ticked, checked on the server, recorded in the database | critical | script + agent |
| Р6 | Separate optional consent to advertising mailings («согласие на рекламные рассылки»), unsubscribe; where the contact base comes from and who sends cold emails | important | agent + human |
| Р7 | Analytics counters — only after «Принять»; no foreign ones | important | script + human |
| Р8 | Footer: documents, email, business details («реквизиты») (no made-up numbers) | important | script + agent |
| Р9 | Notification to РКН of processing («уведомление об обработке ПД») (ст. 22) — before launch, every purpose | critical | human |
| Р10 | Domain .ru / .рф / .su verified via Госуслуги | critical | human |
| Р11 | Recommendations based on user actions: label, rules in Russian, owner's email and name | critical | agent |
| О1 | Public offer: subject, price, payment, refund, business details | critical | agent |
| О2 | Cancellation and refund at any time, no «возврата нет» (no refunds) | important | agent |
| О3 | Auto-renewal («автопродление»): no charges after cancellation, cancellation — electronically | critical | script + agent |
| О4 | No pre-ticked paid options | important | script + agent |
| О5 | Receipts («чеки»): «Мой налог» or an online cash register («онлайн-касса»), on time | important | human |
| О6 | Do not accept cryptocurrency as payment | critical | script |
| О7 | Information for the buyer — in Russian | important | agent |
| РК1 | You understand what is advertising on your side and what is not | important | agent |
| РК2 | Advertising is labeled («маркировка»): «Реклама», advertiser, erid, ЕРИР | critical | agent + human |
| РК3 | Advertising on Telegram and YouTube — a risk from 01.01.2027; on Instagram — banned | critical | human |
| РК4 | A channel with 10 thousand subscribers or more — in the РКН list («перечень РКН»); if you buy advertising — only from such channels | important | human |
| РК5 | No promises of income | important | script + agent |
| РК6 | No VPN advertising | important | script + agent |
| РК7 | Only real reviews; «лучший» (best) — with proof | important | agent |
| РК8 | No advertising on resources of foreign agents («иноагенты») | nice to have | human |
| РК9 | The 3% levy («сбор») — if you sell advertising yourself | nice to have | human |
| В1 | No login via Google, Apple, GitHub, foreign email or social networks | critical | script + agent |
| В2 | There is a Russian login method: phone, Госуслуги, biometrics, Яндекс ID / VK ID | critical | script + agent |
| В3 | No Telegram login on the site | critical | script |
| В4 | Email-and-password login — decided with a lawyer | important | human |
| В5 | Old accounts are not lost when the login method changes | important | agent |
| З1 | The database with Russians' data — in Russia (23-ФЗ) | critical | script + agent + human |
| З2 | Copies and backups — also in Russia | important | agent + human |
| З3 | A list of all foreign data recipients | critical | script + agent |
| З4 | Notification of cross-border transfer («уведомление о трансграничной передаче») — before it starts; for countries not on the list — wait 10 working days | critical | human |
| З5 | A processing assignment («поручение») is in place with processors (ч. 3 ст. 6) | important | human |
| З6 | No Google Analytics or foreign pixels | critical | script |
| З7 | Messages to customers via foreign messengers and email — accounted for | important | agent |
| З8 | Customers outside the code (Google Sheets and Forms, Notion, CRM, exports) — also in Russia | critical | script + agent + human |
| У1 | No exposed dumps, `.env`, `.git`, unprotected databases | critical | script + BeSecurity |
| У2 | Leak plan: 24 h and 72 h | critical | agent + human |
| У3 | Data is deleted when its period ends and on request (30 days) | important | agent |
| У4 | You do not collect extra data | nice to have | agent |
| У5 | You do not buy or keep other people's databases | critical | human |
| ИИ1 | All AI API calls and the fields sent to them are found | critical | script + agent |
| ИИ2 | No personal data goes to foreign AI | critical | agent |
| ИИ3 | Anonymization («обезличивание») before sending — if there is no way without the data | important | agent |
| ИИ4 | A Russian model — as a processor under an assignment | nice to have | agent |
| ИИ5 | If there is a transfer after all — fully formalized | critical | human |
| Т1 | `user_id`, username, name, `start_param` — personal data | important | agent |
| Т2 | The bot's database and webhook server — in Russia | critical | agent + human |
| Т3 | Telegram is named as a data recipient [спорно] | important | agent + human |
| Т4 | Policy: in the bot description, `/privacy`, the Mini App footer | important | agent |
| Т5 | «Принимаю» in `/start`, recorded in the database | important | agent |
| Т6 | РКН notification: the bot's purposes listed separately | critical | human |
| Т7 | The «free while subscribed» gate is set out in the agreement | important | agent |
| Т8 | Login: only inside the Mini App; on the web version — Russian methods | critical | agent |
| Т9 | The bot's channel and advertising — per group РК | critical | human |
| Т10 | Money in the bot: Stars, crypto, receipts — to a lawyer before launch | critical | human |
| Т11 | Counters in the Mini App: no foreign ones, `tgWebAppData` not in the counter URL | important | agent |
| Т12 | A backup channel in case Telegram is restricted | nice to have | human |
