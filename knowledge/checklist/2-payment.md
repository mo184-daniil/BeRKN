# О · Before you take payments

> You take money from people — the Закон о защите прав потребителей (ЗоЗПП, Consumer Protection Law) applies to you.
> Laws as of 02.12.2026.
> Not legal advice: show the public offer («оферта») and the refund rules («правила возврата») to a lawyer before the
> first payment.
> Fines with amounts — [../fines.md](../fines.md).

### О1 · Public offer · critical
- **What.** The public offer («оферта») — wherever you take money: subject, price, how payment and the service are
  made, the subscription and how to cancel it, refunds, company details («реквизиты»). The person accepts it with a
  checkbox or by paying.
- **Law.** ГК РФ ст. 435–438.
- **How to fix.** rkn-docs — from the [template](../templates/terms-offer.md). Company details are placeholders; you
  fill in the numbers yourself.

### О2 · Cancellation and refund · important
- **What.** The person may refuse the service at any time and pay only for what they have already received. You must
  not write «возврата нет» or «возврат только 14 дней».
- **Law.** ЗоЗПП ст. 32, ГК РФ ст. 782. Terms that infringe consumer rights («условия, ущемляющие права
  потребителя») — 14.8 ч. 2: sole proprietor («ИП») 1–2 тыс. ₽, legal entity («юрлицо») 10–20 тыс. ₽.
- **[спорно]** Как считать «уже полученное» в цифровой подписке (по дням, по открытым материалам) — решай с юристом.
- **How to fix.** rkn-docs — [cancellation and refund rules («правила отказа и возврата»)](../templates/refund-rules.md).

### О3 · Subscription auto-renewal · critical
- **What the law requires.** From 01.03.2026 (376-ФЗ от 15.10.2025, п. 4.2 ст. 16.1 ЗоЗПП): if the person has
  withdrawn the saved payment details («сохранённые реквизиты») — including by deleting the card in their account —
  you must not charge them. The withdrawal must be accepted, including in electronic form.
- **What the law does not require.** Explicit consent to auto-renewal («явное согласие на автопродление») and a notice
  before the charge are not in 376-ФЗ. This is good practice, not a legal rule.
- **How to check.** The script finds recurring payments (`О3`). Agent: the account has the buttons «Отменить подписку»
  and «Удалить карту»; after a click the code really does not create the next charge (it unlinks the payment method
  at the payment provider).
- **How to fix.** rkn-fixer per [../fix-patterns.md](../fix-patterns.md#cancelling-a-subscription-and-deleting-a-card).
  Whether your payment provider has recurring payments for your legal form (for example, for the self-employed
  («самозанятые»)) — ask its support.

### О4 · No pre-ticked paid options · important
- **What.** The person turns on everything paid themselves: add-ons, «продлить автоматически», insurance, extended
  plans.
- **Law.** ЗоЗПП п. 3.1 ст. 16 — the ban on automatic consent marks («запрет автоматических отметок о согласии»).
  Fine 14.8 ч. 2.1: official («должностное лицо») 50–150 тыс. ₽, legal entity («юрлицо») 200–500 тыс. ₽.
- **How to check.** Script (`Р5` — pre-ticked checkboxes) + the agent looks at the payment screen.
- **How to fix.** rkn-fixer: remove `checked` / `defaultChecked`; the default state is off.

### О5 · Receipts · important
- **Self-employed** («самозанятый») — a receipt («чек») from «Мой налог» for every payment (422-ФЗ, ст. 14): for a card
  payment or a transfer — at the moment of settlement, for other non-cash payments — by the 9th of the following
  month. For a violation — a fine of 20% of the amount, 100% if repeated (ст. 129.13 НК РФ). Many payment providers
  issue the receipt themselves if you authorize them in «Мой налог» → Партнёры. Income limit — 2,4 млн ₽ a year.
- **Sole proprietor («ИП») and company** — an online cash register («онлайн-касса»), usually a cloud one from the
  payment provider (54-ФЗ) **[не проверено]**.
- **Who.** You connect it yourself. The agent checks that the code has no payments that bypass the payment provider
  with receipts.

### О6 · Cryptocurrency · critical
- **What.** You must not accept digital currency («цифровая валюта») as payment for your goods and services in the
  RF. Now this is 282-ФЗ от 04.08.2026 «О цифровых валютах и цифровых правах» (from 01.09.2026, some of the payment
  rules — from 01.07.2027, according to reviews); ст. 14 259-ФЗ is no longer in force. Telegram Stars → TON is a
  separate question, item [Т10](8-telegram.md#т10--money-in-the-bot--critical).
- **How to check.** Script (`О6`): crypto payment providers, TON Connect, USDT.
- **How to fix.** Remove crypto payments; the decision is yours, with a lawyer.

### О7 · Russian language · important
- **What.** From 01.03.2026 (168-ФЗ от 24.06.2025, ст. 10.1 ЗоЗПП) information for the consumer («информация для
  потребителя») is in Russian. A foreign word is allowed only if an equivalent Russian one stands next to it,
  identical in content and design (according to reviews). On 28.02.2026 Роспотребнадзор clarified that this applies
  to websites too; company names («фирменные наименования»), trademarks («товарные знаки») and service marks («знаки
  обслуживания») are an exception. Latin letters in the domain are allowed.
- **[спорно]** Как быть с англоязычной версией для иностранцев — решай с юристом.
- **How to check.** Agent: buttons, plans, the payment screen, emails — in Russian («Pro», «Upgrade» without a
  translation — no).
- **How to fix.** rkn-fixer: translate the labels; the English goes next to them, in the same font.

**Income promises** on a landing page are advertising: item [РК5](3-ads.md#рк5--no-income-promises--important).

**You sell physical goods** (not services and not a subscription) — the new Правила продажи товаров (Rules for the
Sale of Goods) also apply (постановление Правительства № 657 от 30.05.2026, from 01.09.2026, replaced № 2463).
According to reviews, when selling through a website the buyer is told how to send a claim («претензия»). A product
with a mandatory certificate or declaration — the product card has an active link to the entry in the Росаккредитация
or ЕАЭС register, not a file (546-ФЗ, from 01.09.2026); fine amounts differ between reviews. Первоисточники здесь не
открывали **[не проверено]**: карточки товаров — не основная область BeRKN, покажи их юристу.
