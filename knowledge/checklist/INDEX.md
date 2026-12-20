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

**Severity:** «критично» — a fine from a hundred thousand rubles, loss of data or of the domain; «важно» — a fine up to a
hundred thousand or a common cause of complaints; «желательно» — lowers the risk.
**Checked by:** script — `scripts/rkn_scan.py` (no tokens); agent — reads the code and texts; human — looks for
themselves: government sites, personal accounts, DevTools, the lawyer's decision.
**Marks:** [спорно] — practice or interpretations differ; [не проверено] — not checked against the primary source.
Fines with amounts — [../fines.md](../fines.md).

## Items

| ID | Title | Severity | Checked by |
|---|---|---|---|
| Р1 | Data map: field → where it is stored → why → basis → retention period → deletion | критично | agent + script |
| Р2 | Personal data processing policy («политика обработки ПД») — based on the data map, link in the footer and next to forms | важно | script + agent |
| Р3 | Consent to personal data processing («согласие на обработку ПД») — as a separate document | критично | agent |
| Р4 | User agreement («пользовательское соглашение») or public offer («оферта») | важно | script + agent |
| Р5 | Checkboxes in the form: not pre-ticked, checked on the server, recorded in the database | критично | script + agent |
| Р6 | Separate optional consent to advertising mailings («согласие на рекламные рассылки»), unsubscribe; where the contact base comes from and who sends cold emails | важно | agent + human |
| Р7 | Analytics counters — only after «Принять»; no foreign ones | важно | script + human |
| Р8 | Footer: documents, email, business details («реквизиты») (no made-up numbers) | важно | script + agent |
| Р9 | Notification to РКН of processing («уведомление об обработке ПД») (ст. 22) — before launch, every purpose | критично | human |
| Р10 | Domain .ru / .рф / .su verified via Госуслуги | критично | human |
| Р11 | Recommendations based on user actions: label, rules in Russian, owner's email and name | критично | agent |
| О1 | Public offer: subject, price, payment, refund, business details | критично | agent |
| О2 | Cancellation and refund at any time, no «возврата нет» (no refunds) | важно | agent |
| О3 | Auto-renewal («автопродление»): no charges after cancellation, cancellation — electronically | критично | script + agent |
| О4 | No pre-ticked paid options | важно | script + agent |
| О5 | Receipts («чеки»): «Мой налог» or an online cash register («онлайн-касса»), on time | важно | human |
| О6 | Do not accept cryptocurrency as payment | критично | script |
| О7 | Information for the buyer — in Russian | важно | agent |
| РК1 | You understand what is advertising on your side and what is not | важно | agent |
| РК2 | Advertising is labeled («маркировка»): «Реклама», advertiser, erid, ЕРИР | критично | agent + human |
| РК3 | Advertising on Telegram and YouTube — a risk from 01.01.2027; on Instagram — banned | критично | human |
| РК4 | A channel with 10 thousand subscribers or more — in the РКН list («перечень РКН»); if you buy advertising — only from such channels | важно | human |
| РК5 | No promises of income | важно | script + agent |
| РК6 | No VPN advertising | важно | script + agent |
| РК7 | Only real reviews; «лучший» (best) — with proof | важно | agent |
| РК8 | No advertising on resources of foreign agents («иноагенты») | желательно | human |
| РК9 | The 3% levy («сбор») — if you sell advertising yourself | желательно | human |
| В1 | No login via Google, Apple, GitHub, foreign email or social networks | критично | script + agent |
| В2 | There is a Russian login method: phone, Госуслуги, biometrics, Яндекс ID / VK ID | критично | script + agent |
| В3 | No Telegram login on the site | критично | script |
| В4 | Email-and-password login — decided with a lawyer | важно | human |
| В5 | Old accounts are not lost when the login method changes | важно | agent |
| З1 | The database with Russians' data — in Russia (23-ФЗ) | критично | script + agent + human |
| З2 | Copies and backups — also in Russia | важно | agent + human |
| З3 | A list of all foreign data recipients | критично | script + agent |
| З4 | Notification of cross-border transfer («уведомление о трансграничной передаче») — before it starts; for countries not on the list — wait 10 working days | критично | human |
| З5 | A processing assignment («поручение») is in place with processors (ч. 3 ст. 6) | важно | human |
| З6 | No Google Analytics or foreign pixels | критично | script |
| З7 | Messages to customers via foreign messengers and email — accounted for | важно | agent |
| З8 | Customers outside the code (Google Sheets and Forms, Notion, CRM, exports) — also in Russia | критично | script + agent + human |
| У1 | No exposed dumps, `.env`, `.git`, unprotected databases | критично | script + BeSecurity |
| У2 | Leak plan: 24 h and 72 h | критично | agent + human |
| У3 | Data is deleted when its period ends and on request (30 days) | важно | agent |
| У4 | You do not collect extra data | желательно | agent |
| У5 | You do not buy or keep other people's databases | критично | human |
| ИИ1 | All AI API calls and the fields sent to them are found | критично | script + agent |
| ИИ2 | No personal data goes to foreign AI | критично | agent |
| ИИ3 | Anonymization («обезличивание») before sending — if there is no way without the data | важно | agent |
| ИИ4 | A Russian model — as a processor under an assignment | желательно | agent |
| ИИ5 | If there is a transfer after all — fully formalized | критично | human |
| Т1 | `user_id`, username, name, `start_param` — personal data | важно | agent |
| Т2 | The bot's database and webhook server — in Russia | критично | agent + human |
| Т3 | Telegram is named as a data recipient [спорно] | важно | agent + human |
| Т4 | Policy: in the bot description, `/privacy`, the Mini App footer | важно | agent |
| Т5 | «Принимаю» in `/start`, recorded in the database | важно | agent |
| Т6 | РКН notification: the bot's purposes listed separately | критично | human |
| Т7 | The «free while subscribed» gate is set out in the agreement | важно | agent |
| Т8 | Login: only inside the Mini App; on the web version — Russian methods | критично | agent |
| Т9 | The bot's channel and advertising — per group РК | критично | human |
| Т10 | Money in the bot: Stars, crypto, receipts — to a lawyer before launch | критично | human |
| Т11 | Counters in the Mini App: no foreign ones, `tgWebAppData` not in the counter URL | важно | agent |
| Т12 | A backup channel in case Telegram is restricted | желательно | human |
