# Р · Before registration opens

> If the service collects at least an email or a Telegram ID, you are a personal data (ПД) operator («оператор ПД»).
> Self-employed («самозанятый»), sole proprietor («ИП») or company — it does not matter: an individual («физлицо») can
> also be an operator (п. 2 ст. 3 152-ФЗ). Laws as of 02.12.2026.
> Not legal advice. Fines with amounts — [../fines.md](../fines.md).

### Р1 · Data map · critical
- **What.** A table: field → where it is stored (service, country) → why → basis → retention period → how it is
  deleted → who it goes to (service, country). Everything rests on it: the policy, the consent, the notifications to
  РКН. The documents are written from it, not from a builder's template.
- **How to check.** The script finds external services; the agent adds the fields from forms, database tables and
  migrations, logs, cookies and localStorage, emails, API calls. How to build it — [../data-map.md](../data-map.md).
- **How to fix.** The auditor agent builds it at stage 1; you check that nothing is forgotten.

### Р2 · Personal data processing policy · important
- **What.** A separate page. Inside — what is in the data map: which data, why, where it is stored, who it goes to
  (including abroad), when it is deleted. A link in the footer and next to every form. РКН compares the purposes in the
  policy («политика обработки ПД») with the purposes in the notification («уведомление об обработке ПД»).
- **Law.** ст. 18.1 ч. 2 152-ФЗ. Fine 13.11 ч. 3: sole proprietor («ИП») 10–20 тыс. ₽, legal entity («юрлицо»)
  30–60 тыс. ₽.
- **How to check.** Script: whether the page and the links exist (`Р2`). Agent: compares the text with the map line by
  line.
- **How to fix.** Draft — rkn-docs from the [template](../templates/privacy-policy.md). Links in the footer and next to
  forms — rkn-fixer. You publish it, after a lawyer.

### Р3 · Consent to personal data processing — as a separate document · critical
- **What.** Since 01.09.2025 consent («согласие на обработку ПД») is given
  «отдельно от иной информации (иных документов)» (separately from other information (other documents)): its own page
  with the text and its own checkbox. A «соглашаюсь с политикой» clause inside the public offer («оферта») no longer
  counts.
- **Law.** ст. 9 ч. 1 152-ФЗ as amended by 156-ФЗ от 24.06.2025. Processing without the required consent — 13.11 ч. 1:
  sole proprietor («ИП») 50–100 тыс. ₽, legal entity («юрлицо») 150–300 тыс. ₽. Часть 2 (up to 700 тыс. ₽) is about
  **written** consent («письменное согласие») where it is mandatory (special categories («спецкатегории»),
  biometrics); an ordinary checkbox is ч. 1.
- **[спорно]** Если данные нужны только для исполнения договора, согласие формально не обязательно (п. 5 ч. 1
  ст. 6). Спорна граница «необходимо для договора». На практике согласие берут: дешевле, чем спорить.
- **How to check.** Agent: a separate page, a separate checkbox, the purposes match the map.
- **How to fix.** rkn-docs — from the [template](../templates/consent-pd.md); rkn-fixer — the checkbox (Р5).

### Р4 · User agreement or public offer · important
- **What.** If there is registration or a personal account, you need a separate document («пользовательское
  соглашение»), not the policy. It is accepted with a checkbox. A paid service — a public offer («оферта») (group О).
- **Law.** ГК РФ ст. 435–438.
- **How to fix.** rkn-docs — from the [template](../templates/terms-offer.md).

### Р5 · Checkboxes in the registration form · critical
- **What.** Two mandatory ones (the agreement, consent to personal data processing («согласие на обработку ПД»)), one
  optional (advertising mailings). **None is pre-ticked.** The server does not create an account without the mandatory
  checkboxes — a check only in the browser does not count. The database records who accepted which version of which
  text, and when.
- **Law.** ст. 9 ч. 1 и ч. 3 152-ФЗ: the operator («оператор ПД») must prove consent. РКН, ФАС and the courts treat
  pre-ticked checkboxes as a violation.
- **How to check.** The script looks for pre-ticked checkboxes (`Р5`) and for the consent record. Agent: the check on
  the server, the consents table. Live: submit the form without the checkboxes — there must be an error.
- **How to fix.** rkn-fixer per [../fix-patterns.md](../fix-patterns.md#checkboxes-and-recording-consent).

### Р6 · Consent to advertising mailings · important
- **What.** Its own checkbox, optional for registration. Every advertising email has «отписаться» (unsubscribe).
  Service emails (login code, receipt, password change) are not advertising; they do not need separate consent
  («отдельное согласие»).
- **Law.** 38-ФЗ ст. 18 ч. 1. Fine 14.3 ч. 4.1: sole proprietor («ИП») 20–100 тыс. ₽, legal entity («юрлицо»)
  300 тыс. – 1 млн ₽. The sender proves consent: no record — it is treated as if there was no consent.
- **Where the base comes from.** Contacts collected from other people's sites and from social networks are not
  consent. Since 01.03.2021, the fact that an email is visible to everyone is not a basis for processing it (п. 10 ч. 1
  ст. 6 152-ФЗ lost force); the one who processes the data proves it is lawful (ч. 2 ст. 10.1). If the data was not
  received from the person themselves — before processing starts, tell them who you are, why you need it and where you
  got it (ч. 3 ст. 18 152-ФЗ; exceptions — ч. 4). A bought database —
  [У5](6-leak.md#у5--you-do-not-buy-or-keep-other-peoples-databases--critical).
- **Cold emails.** An offer to buy is advertising, even if an AI agent or a mailing service wrote and sent it.
  Writing to a company and addressing someone by name do not save you: Санкт-Петербургское УФАС on 09.04.2026
  (дело № 078/05/18-594/2026) found an offer to a firm's CEO to be improper advertising («ненадлежащая реклама») (per a
  retelling in «Адвокатская газета»; the decision itself is **[не проверено]**). A firm's general address like info@ —
  **[спорно]**.
- **How to check.** Agent: advertising emails go only to those who ticked the checkbox; the unsubscribe link works.
  The base and the emails outside the code are not visible — two questions to the person: «Откуда адреса и телефоны, по
  которым ты пишешь с предложениями: подписались сами, собраны с сайтов, куплены — или не пишешь?» and «Пишет ли за тебя
  холодные письма или сообщения ИИ-агент или сервис? Кому?» The answer goes to `state.md`, «Со слов владельца». You
  write without consent — ✗, even if everything in the code is right; no answer — «?» and the questions go into the
  report.
- **How to fix.** rkn-fixer (checkbox, mailing filter), rkn-docs ([template](../templates/consent-ads.md)). You: stop
  mailing to the collected base and delete the contacts without consent; leave the AI agent the search for companies and
  the drafts, and the sending — only to those who agreed.

### Р7 · Counters and cookies · important
- **What.** Яндекс Метрика and other Russian counters — only after «Принять» in a banner with two equal buttons;
  «Отказаться» really turns the counters off. Do not install Google Analytics and foreign pixels at all — this is no
  longer only a cookie question but a transfer of data abroad, and under a strict interpretation also collection into a
  foreign database **[спорно]** (item З6).
- **Law.** There is no direct rule on cookies **[спорно]**. Второй кассационный суд общей юрисдикции (дело
  № 16-9987/2022) classed cookies and device identifiers as personal data (ПД). If there is only a login cookie and no
  counters, a banner is not mandatory — a line in the policy is enough **[спорно]**.
- **How to check.** The script finds counters (`Р7`, `З6`). Live (human): incognito window → F12 → Network →
  reload the page and click nothing → no requests to `mc.yandex.ru`, `google-analytics.com`,
  `googletagmanager.com`. A common mistake: the banner stores the choice in localStorage, but the counter code does not
  read it.
- **How to fix.** rkn-fixer per [../fix-patterns.md](../fix-patterns.md#counters-only-after-consent).

### Р8 · Footer and business details · important
- **What.** Links to the documents and a contact email are visible from any page. If you sell — business details
  («реквизиты»): sole proprietor («ИП») and company — name («наименование»), ОГРН or ОГРНИП, address; self-employed
  («самозанятый») — full name («ФИО»), «плательщик НПД», ИНН **[спорно: ст. 9 ЗоЗПП прямо
  говорит об организациях и ИП]**.
- **Law.** Закон о защите прав потребителей (ЗоЗПП), ст. 8–9.
- **How to check.** The script looks for ИНН / ОГРН (`Р8`); the agent — that the details are not made up.
- **How to fix.** rkn-fixer puts placeholders `{{ИНН}}`, `{{ОГРНИП}}`; you fill in the numbers. **The agent does not
  make up business details and does not ask for a passport.**

### Р9 · Notification to РКН of personal data processing · critical
- **What.** The notification («уведомление об обработке ПД») is filed before processing starts, that is, before
  registration opens. pd.rkn.gov.ru, login via Госуслуги. Entry into the register takes up to 30 days. The purposes are
  listed **each separately** (the form under Приказ РКН № 180 requires information on each purpose). Something changed
  (a new service, a new purpose, the database moved) — a new notification no later than the 15th of the following
  month.
- **Who is exempt.** Only processing without automation tools, state information systems (ГИС) and transport security
  (п. 7–9 ч. 2 ст. 22; п. 1–6 lost force from 01.09.2022). This does not concern a site or a bot.
- **Law.** ст. 22 ч. 1, 4, 7 152-ФЗ. Fine 13.11 ч. 10: citizen («гражданин») 5–10 тыс. ₽, sole proprietor («ИП») and
  legal entity («юрлицо») 100–300 тыс. ₽.
- **How to check.** Human: you are in the register of operators («реестр операторов»). The РКН site may not open
  without a Russian IP.
- **How to fix.** **Only you file it.** rkn-docs prepares a draft of the fields without your ФИО, ИНН and passport —
  [template](../templates/rkn-notice-fields.md).

### Р10 · Domain .ru, .рф, .su · critical
- **What.** From 01.09.2026 the domain administrator («администратор домена») confirms their identity via Госуслуги
  (ЕСИА) in the registrar's account (569-ФЗ от 29.12.2025). Without confirmation registrars do not let you renew the
  domain or change the registrar, the administrator or DNS. According to reviews, the transition period lasts until the
  registrar is included in the state list («госперечень») or until **18.01.2027**; registrars already require
  confirmation now. Not renewed — the domain will be released.
- **Nuances.** The domain is registered to a contractor or a former partner — they will be the one to confirm;
  re-register it in advance. Confirmation is valid for a year (a rule of the registrar Timeweb; no provision in the law
  found). .com, .io — not affected.
- **How to check.** Human: registrar account → domain → administrator → «подтверждён через Госуслуги».
- **How to fix.** Only you. The agent only reminds you.

### Р11 · Recommendations based on user actions · critical
- **What.** A site, app or bot picks materials, products or people for people from Russia based on their behaviour: a
  «Для вас» feed, «Вам может понравиться», «Похожие» based on viewing history, a personal selection in an email. These
  are recommendation technologies («рекомендательные технологии») (ст. 10.2-2 149-ФЗ, from 01.10.2023). Three things are
  needed:
  - a label next to the block saying it was selected based on the user's actions;
  - a document «Правила применения рекомендательных технологий» — in Russian, free and without login: what information
    about preferences you collect and where from, how you analyse it, in what form you show recommendations;
  - an email for legally significant messages («юридически значимые сообщения») and the owner's name (full name
    («ФИО») or company name) on the site.

  Recommendations must not be used to violate people's rights or to show prohibited content. The form of the label is
  approved by РКН; we have not opened that act **[не проверено]**.
- **Fine 13.56** (from 07.07.2026, 199-ФЗ; КоАП text checked 08.12.2026): no label, rules, email or name —
  citizen («гражданин») 10–20 тыс. ₽, official («должностное лицо») 30–50 тыс. ₽, legal entity («юрлицо»)
  500–700 тыс. ₽; repeat offence, legal entity — 1–1,4 млн ₽. Sole proprietor («ИП») — as an official, same as under
  13.55 **[спорно]**. Table — [../fines.md](../fines.md).
- **Not about you.** A selection that is the same for everyone and put together by hand; search by query; sorting the
  person chose themselves. «Популярное» based on the views of all users and an AI chat that answers a question — a grey
  zone **[спорно]**: the definition in the law is broad, and one page of rules is cheaper than a dispute.
- **How to check.** Agent: looks in the code for output based on a specific user's history — `recommend`, `for_you`,
  `similar`, `personaliz`, view and click events with `user_id` by which the feed is then sorted, vector search by
  profile. Found — looks on the site for the rules page, the label next to the block, the owner's email and name
  (footer — [Р8](#р8--footer-and-business-details--important)).
- **How to fix.** rkn-docs — a draft from the template
  [recommendation-rules.md](../templates/recommendation-rules.md); rkn-fixer — a link to the rules in the footer and the
  label «Подобрано по вашим действиям» next to the block.

**Age labeling («возрастная маркировка»).** A mark is needed if the content is 18+. For sites that are not mass media
(«СМИ»), the mark is not mandatory according to the common position; there is no official clarification
**[не проверено]**.
