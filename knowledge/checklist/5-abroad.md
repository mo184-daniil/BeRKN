# З · Data abroad

> Where Russians' data is kept and who it goes to. The most expensive fines after those for a leak. Laws as of
> 02.12.2026.
> Not legal advice. Fines — [../fines.md](../fines.md).

### З1 · Database with Russians' data — in Russia · critical
- **What.** From 01.07.2025 (ч. 5 ст. 18 152-ФЗ as supplemented, in the wording of 23-ФЗ of 28.02.2025) recording,
  systematisation, accumulation, storage, clarification and retrieval («запись, систематизация, накопление, хранение,
  уточнение и извлечение») of data of citizens of Russia «с использованием баз данных, находящихся за пределами» РФ
  (using databases located outside Russia) are not allowed. Exceptions — п. 2, 3, 4, 8 ч. 1 ст. 6 (they do not fit an
  ordinary service).
- **Not suitable** as a database for Russians if the servers are abroad: Supabase, Firebase, Neon, Vercel Postgres /
  KV, Cloudflare D1 / KV / Workers, PlanetScale, MongoDB Atlas, Upstash. **Suitable:** Яндекс Облако, VK Cloud,
  Selectel, Timeweb Cloud, etc.
- **You can split:** Russians — into a Russian database, everyone else — anywhere.
- **Law and fine.** 13.11 ч. 8: citizen («гражданин») 30–50 тыс. ₽, sole proprietor («ИП») and legal entity
  («юрлицо») 1–6 млн ₽; repeat offence (ч. 9) — 6–18 млн ₽.
- **How to check.** The script (`З1`) finds the provider from the code. The agent — from configs and addresses, without
  reading `.env` or secret values. The country of the database is almost always known only to the person — give them a
  question for their case:
  - **cloud database with a panel** (Supabase, Neon, Яндекс Облако, Selectel …) — the region is in the project settings
    in the panel;
  - **own database without a panel** (Postgres or MySQL on a VPS, in `docker-compose` next to the site) — the country of
    the database = the country of the server it runs on. Where the server is — in the hosting dashboard, at the server
    (data centre: city, country), or the hosting support's answer to the question «в какой стране дата-центр моего
    сервера?». A database on the same server as the site (`localhost`, the `db` service in `docker-compose`) — that is
    the country of the site's server;
  - **don't know where the server is** — open the dashboard where you pay for the server: its address and data centre
    are there.

  The person's answer in one line («Postgres на VPS Timeweb, Москва») — into `state.md`, «Со слов владельца»
  ([format](../formats.md#statemd)); З1 — «✓ со слов владельца». No answer — «?».
- **How to fix.** You choose and pay for the provider. Moving is a separate task: rkn-fixer prepares a migration plan
  and script only after «ок», and checks that nothing was lost.

### З2 · Copies and backups · important
- **[спорно]** Whether you may keep a copy of a Russian database abroad. Earlier the answer was: primary recording in
  Russia, the copy is formalised as a cross-border transfer («трансграничная передача»). After 23-ФЗ the safe answer is
  stricter: backups and replicas — also in Russia.
- **How to check.** Agent: where backups are written (S3, Backblaze, Google Drive), replicas, logs with personal data
  («ПД») (Sentry, Datadog).

### З3 · All foreign data recipients · critical
- **What.** Data goes abroad if it is received by an AI API, function hosting, an email mailing service, SMS,
  analytics, an error service, a foreign payment provider, a file storage. This is cross-border transfer
  («трансграничная передача») (ст. 12 152-ФЗ; definition — п. 11 ст. 3). Each such service is a row in the data map
  with its country.
- **How to check.** The script (`З3`) finds known services; the agent — all external addresses in the code, proxies and
  relays in front of foreign APIs (that is one more recipient).
- **How to fix.** For each flow, three options: remove the data from the flow → move to a Russian provider → formalise
  the transfer (legal basis («основание»), policy, notification — З4).

### З4 · Notification of cross-border transfer · critical
- **What.** The notification («уведомление о трансграничной передаче») is filed with РКН **before** the transfer starts
  (ч. 3 ст. 12): countries, recipients, what data and why. To countries that are not on the list «с адекватной защитой»
  (with adequate protection), the transfer starts no earlier than 10 working days after filing; РКН may ban or restrict
  it (ч. 8, 9, 11, 12 ст. 12).
- **List of countries.** РКН order («приказ») of 16.09.2026 № 253, in force from 30.10.2026 (basis — 265-ФЗ of
  26.07.2026): 88 countries, **no USA**, Ukraine was excluded. Check the country of each recipient against this order.
- **Fine.** There is no separate part for cross-border transfer («трансграничная передача») in ст. 13.11 КоАП. Failure
  to file the notification is classified under ч. 10 (legal entity («юрлицо») and sole proprietor («ИП») 100–300 тыс. ₽)
  [спорно], transfer without a legal basis («основание») — under ч. 1. Details —
  [../fines.md](../fines.md#cross-border-transfer).
- **Who.** You file it yourself on pd.rkn.gov.ru. rkn-docs prepares a draft of the fields
  ([template](../templates/rkn-notice-fields.md)).

### З5 · Assignment to processors · important
- **What.** Hosting, a cloud database, an email service, a payment provider, an AI API process data under your
  assignment («поручение»). Under ч. 3 ст. 6 152-ФЗ, an assignment is a contract with mandatory content: list of
  actions, purposes, confidentiality, the requirements of ст. 19, notification of incidents. Standard data processing
  terms (DPA) do not replace it, and the terms of foreign services usually do not provide it.
- **What to do.** With Russian providers, look for a contract or public offer («оферта») with an assignment to process
  personal data («поручение на обработку ПД»). Processors — into the policy.

### З6 · No Google Analytics or foreign pixels · critical
- **What.** Google Analytics, Google Tag Manager with GA, Meta, TikTok pixels, Hotjar, Microsoft Clarity send visitor
  data to foreign servers. This is a transfer abroad (ст. 12) — without a notification and a legal basis («основание»)
  it is a violation. Whether the counter itself is also "collection into a foreign database" («сбором в зарубежную
  базу», ч. 5 ст. 18) — **[спорно: прямой позиции РКН нет, это строгое толкование]**. For a Russian audience, do not
  install them in any case. PostHog or Plausible on your own server in Russia is a different matter.
- **How to check.** Script (`З6`).
- **How to fix.** rkn-fixer removes the counter code; replacement — Яндекс Метрика behind the banner (Р7) or your own
  server.

### З7 · Messages to customers via foreign messengers and email · important
- **What.** A notification to the **owner** «пришла оплата 990 ₽, ссылка» — there is nothing to transfer. A message to
  a **customer** via Telegram, WhatsApp or foreign email is already a transfer of personal data («ПД»): the recipient
  itself (chat_id, number, email) is personal data. РКН names the lack of personal data localisation («локализация ПД»)
  as one of the reasons for restricting Telegram (РБК, 10.02.2026). Attachments with data are better replaced with a
  link to your own site.
- **Not about you.** The ban on foreign messengers for informing citizens (41-ФЗ, from 01.06.2025) applies to state
  bodies, banks, telecom operators, aggregators and large social networks, not to a solo developer.
- **How to fix.** The recipient — into the data map, the policy and the notification (З4); where possible — a Russian
  mailing service.

### З8 · Customer data outside the code: spreadsheets, forms, CRM · critical
- **What.** The service's database may be in Russia, while the customer list lies next to it: in a Google Sheet, on
  Drive, in Notion, Airtable, a foreign CRM, in an export for the accountant or for a mailing. Names, phones and emails
  of Russians there are the same data as in З1, and the rule is the same: not in a foreign database. Google Forms on
  the site writes applications abroad right away.
- **Law and fine.** As in З1: ч. 5 ст. 18 152-ФЗ, 13.11 ч. 8, repeat offence ч. 9. At a «Гарант» seminar on 05.11.2026
  a РКН representative marked Google Forms on a slide with a red cross: primarily — the database in Russia (as retold by
  the media, the slide itself **[не проверено]**).
- **[спорно]** Whether a single file is a database. According to a 2019 review, РКН during inspections counts even an
  Excel spreadsheet as a database, while Минкомсвязь took a narrower definition (ст. 1260 ГК РФ). We found no direct
  clarification about Google Sheets. It is safer to treat the file as a database. Main database in Russia and only a
  copy abroad — З2.
- **Not about you.** The file has no data about people (expenses, plan, summary figures) or has only customers not from
  Russia.
- **How to check.** Script (`З8`): ✗ — a foreign form (Google Forms, Typeform, Tally, Formspree), «!» — a spreadsheet,
  drive or CRM (Google Sheets, Notion, HubSpot, Zapier); Airtable — in З1. Agent: which fields go there. No fields about
  people — not a finding. The rest is not visible from the code, and an empty script result does not mean "no": a
  question to the person: «Где ещё, кроме базы сервиса, лежат имена, телефоны или почты клиентов: таблицы, диск, формы,
  Notion, CRM, файлы у бухгалтера, чаты? Напиши сервис, страну и какие поля — или „нигде“». Do not ask for the files
  themselves or rows from them, and do not open them. The answer — into `state.md`, «Со слов владельца». Everything in
  Russia or «нигде» — «✓ со слов владельца»; abroad — ✗; no answer — «?».
- **How to fix.** You move the file: into the service's database or into a Russian spreadsheet and forms service —
  check the storage country in its terms. Then delete the old file, its copies and the trash. rkn-fixer changes the
  form on the site after «ок». Each file is a row in the data map with a retention period (У3). The accountant and
  other helpers — under an assignment («поручение», З5).
