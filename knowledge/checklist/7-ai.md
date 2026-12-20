# ИИ · Personal data and AI services

> Automation sends customer data to ChatGPT, Claude, Gemini — a common story in vibe-coded services.
> Name, email, phone, correspondence, documents, photos with a face, voice that went to a foreign API — this is
> cross-border transfer («трансграничная передача») (п. 11 ст. 3 and ст. 12 152-ФЗ). Laws as of 02.12.2026. Not legal
> advice.

### ИИ1 · All AI API calls found · critical
- **What.** A list of calls to OpenAI, Anthropic, Google, Mistral, OpenRouter, etc. For each: which fields go out (the
  whole text, a file, only titles), whether the request has the user ID, history, metadata; whether there is a proxy or
  relay (one more recipient).
- **How to check.** The script (`ИИ1`) finds libraries and addresses. The agent goes back through the code from the
  call: where the request text comes from.

### ИИ2 · No personal data goes to a foreign AI · critical
- **What.** The best option is not to send personal data («ПД») at all: no user ID, no metadata, no history if it is
  not needed. Formalising OpenAI or Anthropic as a processor under an assignment («обработчик по поручению») (ч. 3
  ст. 6) is almost impossible: their standard terms do not give the mandatory content of an assignment. So the honest
  advice is: do not send personal data.
- **How to check.** Agent: the request has no name, email, phone, address, document numbers.
- **How to fix.** rkn-fixer: remove unnecessary fields from the request.

### ИИ3 · Depersonalisation before sending · important
- **What.** If there is no way around the user's text: the code replaces name, email, phone, address, document numbers
  with labels (`[ИМЯ_1]`, `[ТЕЛ_1]`). The mapping table stays in your database in Russia, the model's answer is put
  back together on your side.
- **Check the filter.** Filters usually catch phones and passports but miss **full names** («ФИО») and addresses.
  Whether it can be bypassed.
- **[спорно]** For an operator («оператор») that has the mapping table, masked data remain personal data («ПД»).
  Depersonalisation («обезличивание») lowers the risk but does not reduce it to zero.
- **How to fix.** rkn-fixer following [../fix-patterns.md](../fix-patterns.md#anonymization-before-ai).

### ИИ4 · Russian model · nice to have
- **What.** YandexGPT, GigaChat, etc., if the contract says that the data is processed in Russia. There is no
  cross-border transfer («трансграничная передача»), but the provider processes data under your assignment
  («поручение») (ч. 3 ст. 6) — this must be in the policy.

### ИИ5 · If there is a transfer after all — everything at once · critical
- Legal basis («основание»): the person's consent or a contract with them; the policy names the recipient and the
  country.
- Notification of cross-border transfer («уведомление о трансграничной передаче») — before it starts; for the USA (not
  on the list in РКН order («Приказ РКН») № 253) — wait 10 working days after filing (item
  [З4](5-abroad.md#з4--notification-of-cross-border-transfer--critical)).
- Primary recording of the data («первичная запись») — still into a database in Russia. Only what the request needs
  goes abroad.
- Storage and training on your data — check in the provider's terms and turn it off where possible. This is hygiene,
  not a requirement of Russian law; the providers' pricing plans were not checked here.

**AI content labelling («маркировка») — not about you.** The AI law (243-ФЗ of 26.07.2026, ст. 9 — from 01.03.2027)
obliges only large social networks (per reviews — from 500 тыс. users a day) and model developers to give users a
«создано ИИ» ("created by AI") button. The law does not tell an ordinary site or author to put a label, and there is no
separate fine. A bill on mandatory labelling was introduced to the Госдума in August 2026 and has not been adopted
**[не проверено: по обзорам]**.
