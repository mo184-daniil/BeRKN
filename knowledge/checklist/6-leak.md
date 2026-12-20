# У · Leak

> The fine for having no policy is thousands of roubles, for a leak — millions. In vibe-coded services a leak usually
> looks like this: a database archive in the site root, a database without row protection (RLS), a key with access to
> the data in the repository or in the browser.
> Technical protection is checked by BeSecurity; here — what the law requires. Laws as of 02.12.2026.
> Not legal advice. Fines — [../fines.md](../fines.md).

### У1 · No open dumps, `.env`, `.git`, databases without protection · critical
- **What.** `/backup.zip`, `/db.sql`, `/dump.sql`, `/.env`, `/.git/config` are not served by the site; the database
  cannot be read with a public key from the browser; there are no keys with access to the data in the repository.
- **Fine.** A leak («утечка») — 13.11 ч. 12–14 (sole proprietor («ИП») and legal entity («юрлицо») from 3 to 15 млн ₽
  depending on the number of people), repeat offence — ч. 15 (1–3% of revenue, not less than 20 млн ₽). Special
  categories («спецкатегории») and biometrics — ч. 16–18.
- **How to check.** Script: `python scripts/rkn_scan.py --url твой-домен` — the 7 addresses above, only the response
  code (HEAD), it does not download the content. Response `200` and not `text/html` — the file is open. The site answers
  200 to any address (SPAs do this) — the script filters out such stubs itself. More addresses (≈45: `.git`, backups,
  admin panels, source maps) and database protection — BeSecurity, script `check_site.py` (groups «База данных» and
  «Открытые адреса»).
- **How to fix.** Closing the address and reissuing the keys — BeSecurity. If the file was open and had personal data
  («ПД») in it — this is already an incident («инцидент»): У2.

### У2 · Leak plan · critical
- **What.** One page in advance: who closes the hole, who reissues the keys, who writes what to РКН.
  - **24 hours** — the first notification to РКН about the incident («инцидент») that occurred: what happened, presumed
    causes and harm, measures taken, contact.
  - **72 hours** — notification of the results of the internal investigation («внутреннее расследование»).
  - The countdown runs **from the moment the incident is detected** — by you, by РКН **or by another interested
    person** («иным заинтересованным лицом») (ч. 3.1 ст. 21 152-ФЗ). If a journalist found the database before you,
    the 24 hours are already running.
- **Fine.** Did not report — 13.11 ч. 11: sole proprietor («ИП») and legal entity («юрлицо») 1–3 млн ₽, on top of the
  fine for the leak itself.
- **How to fix.** rkn-docs — from the [template](../templates/leak-plan.md). You file the notification.

### У3 · Retention periods and deletion · important
- **What.** Every field in the data map has a retention period («срок хранения»). Once the purpose is achieved (account
  deleted, contract performed) — the data is destroyed («уничтожаются») within 30 days (ч. 4 ст. 21 152-ФЗ). Consent
  withdrawn («отзыв согласия») — also 30 days (ч. 5 ст. 21), unless there is another legal basis («основание»). Logs
  with IPs and email addresses — not forever.
- **How to check.** The script (`У3`) looks for account deletion. Agent: whether there is deletion on request, log
  cleanup, what happens to backups.
- **How to fix.** rkn-fixer: a button or address for a deletion request, a cleanup job by retention period — after
  «ок».

### У4 · You do not collect unnecessary data · nice to have
- **What.** Fewer fields — a smaller leak, a shorter policy, a simpler notification. Do not ask for phone, date of
  birth, city if they are not needed for the service. Do not write users' emails, tokens and texts to the logs.
- **How to check.** Agent: fields in the data map without a clear purpose — candidates for removal.

### У5 · You do not buy or keep other people's databases · critical
- **What.** From 11.12.2024 ст. 272.1 УК РФ (421-ФЗ of 30.11.2024) is in force: illegal use, transfer, collection and
  storage of computer information with personal data («ПД») obtained illegally. ч. 1 — up to 4 years; with
  cross-border transfer («трансграничная передача») (ч. 4) — up to 8 years; creating a resource for illegal storage
  (ч. 6) — up to 5 years.
- **What to do.** Do not buy "databases for mailings", do not upload leaked dumps even "for a check".
