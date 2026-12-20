# Document templates

> For rkn-docs and for you. A draft is assembled from the template **and the project's data map**: purposes, fields,
> services, countries and periods are taken from the map, not made up. Not legal advice — show every draft to a lawyer.

| Template | Items | When needed |
|---|---|---|
| [privacy-policy.md](privacy-policy.md) | Р2, Т4 | always |
| [consent-pd.md](consent-pd.md) | Р3, Т5 | always |
| [consent-ads.md](consent-ads.md) | Р6 | you send advertising emails, SMS or bot messages |
| [terms-offer.md](terms-offer.md) | Р4, О1, Т7 | there is sign-up, a personal account or payment |
| [refund-rules.md](refund-rules.md) | О2, О3 | you take money |
| [rkn-notice-fields.md](rkn-notice-fields.md) | Р9, З4, Т6 | before filing notifications with РКН |
| [leak-plan.md](leak-plan.md) | У2 | always |
| [recommendation-rules.md](recommendation-rules.md) | Р11 | you pick materials or goods for people based on their actions |

## Rules

1. **Legal details («реквизиты») are never made up.** Full name («ФИО»), company name («наименование»), ИНН, ОГРН,
   ОГРНИП, address, passport — only placeholders `{{ИНН}}`. Plausible numbers instead of a placeholder are a gross
   error. The agent does not ask for them.
2. **Facts come from the data map.** Field, purpose, service, country, period. Not in the map — do not write it; you do
   not know — `{{УТОЧНИТЬ: …}}`.
3. **Debatable points are marked** `[спорно]` right in the draft text, and next to it — what to decide with a lawyer.
4. **The banner at the top** «Черновик. Не юридическая консультация — покажи юристу» stays until a lawyer has looked.
5. **Version and date** on every document. Changed the text — changed the version; the checkboxes in the code refer to
   the version.
6. Unneeded blocks (for example, «трансграничная передача» (cross-border transfer) if there is none) are deleted, not
   left empty.
7. **A document does not claim what the audit found false.** Claims about the database in Russia, login, counters and
   notifications come as variants: a paragraph marked `**[ЕСЛИ <пункт> ✓]**` and a paragraph `**[ЕСЛИ <пункт> ✗ или «?»]**`
   with «НЕ ПУБЛИКОВАТЬ». The variant is chosen by the item's status in the latest `.berkn/report-*.md` (З1, З2, З4, З8, В1,
   В3, Р7, З6): keep one paragraph, remove the `**[ЕСЛИ …]**` marker. Item ✗ or «?» — the draft keeps
   «НЕ ПУБЛИКОВАТЬ» and a link to the plan line that will fix it. After the fix and the recheck, the draft is
   assembled again.
8. **The owner's word is ✓ too.** What cannot be seen from the code (the database country, a filed notification), the
   owner confirms: they ticked the С line `[x]` and answered in one line («Postgres на VPS Timeweb, Москва»). The answer
   is recorded in `.berkn/state.md` («Со слов владельца: …», [format](../formats.md#statemd)), in the report —
   «✓ со слов владельца». Then the ✓ variant is chosen, and next to it in the draft — `<!-- со слов владельца, ГГГГ-ММ-ДД -->`.
   No answer — «?», we wait. The answer «база за рубежом» (database abroad) is ✗, not ✓.
9. **A placeholder is one value.** Inside `{{…}}` there are no other `{{…}}` and no variants. An optional part of a
   phrase (bot, ОГРН) is explained by a hint `<!-- rkn-docs: … -->` next to it: needed — keep it, not needed — remove it.
10. **The document already exists** (a page on the site or a file in the project) — the draft does not replace it: the
    owner's own text is usually more accurate than the template. Check it against the data map and the template and
    write a list of edits — what to add, fix, remove, quoting the place — into `.berkn/drafts/<шаблон>-pravki.md`.
11. **Address the reader with «вы»** (or impersonally: «Пользователь», «я» in the consent), unless the site itself uses
    «ты». Hints to the owner (`<!-- … -->`, [спорно]) stay on «ты».

## Placeholders

| Placeholder | What | Who fills it in |
|---|---|---|
| `{{ФИО_ИЛИ_НАИМЕНОВАНИЕ}}` | full name of the self-employed person («самозанятый») or sole proprietor («ИП»), company name | you |
| `{{СТАТУС}}` | «плательщик НПД», «индивидуальный предприниматель», «ООО» | you |
| `{{ИНН}}`, `{{ОГРН_ИЛИ_ОГРНИП}}` | legal details («реквизиты»); a self-employed person has no ОГРН | you |
| `{{АДРЕС}}` | address for legally significant messages **[спорно для самозанятого]** | you |
| `{{EMAIL}}` | email for requests about data | you |
| `{{САЙТ}}`, `{{НАЗВАНИЕ_СЕРВИСА}}`, `{{БОТ}}` | site address, name, the bot's @name | the agent from the code, you check |
| `{{ВЕРСИЯ}}`, `{{ДАТА}}` | document version and date | the agent |
| `{{ОТВЕТСТВЕННЫЙ}}` | the person responsible for personal data processing («ответственный за обработку ПД») (usually you yourself) | you |
| `{{ЦЕНА}}`, `{{ТАРИФЫ}}` | prices as on the site | the agent from the code, you check |
| `{{СРОК_ВОЗВРАТА_ДНЕЙ}}` | within how many days you return the money | you with a lawyer |
| other `{{…}}` | clear from the text: `{{ПЛАТЁЖКА}}`, `{{КАНАЛ}}`, `{{ПРОВАЙДЕР_БАЗЫ}}`, `{{ССЫЛКА_НА_ПОЛИТИКУ}}`, paths in the personal account | the agent from the code, if visible; otherwise you |
| `{{УТОЧНИТЬ: …}}` | the fact is not in the data map | you |
| `**[ЕСЛИ …]**` | paragraph variant marker: which one to keep — by the item's status in the audit report (rules 7, 8); the marker itself does not go into the draft | the agent, from the report |
