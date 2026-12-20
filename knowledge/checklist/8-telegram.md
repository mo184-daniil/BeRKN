# Т · If your product is a Telegram bot / Mini App (optional group)

> Read this if the product is a bot or Mini App (the script found `Т1`). The other groups still apply too: a bot
> collects personal data («ПД») the same way a site does. Laws as of 02.12.2026. Not legal advice: show a bot that
> handles money to a lawyer before launch.

### Т1 · What in the bot is personal data · important
- **Assume yes:** `first_name`, `last_name`, `username`, `photo_url` — no question. A bare `user_id` is debatable in
  theory, but together with the fact of a subscription and the reading history it is personal data («ПД»). КоАП
  explicitly counts «идентификаторы» (identifiers) in the system of the operator («оператор») when fining for leaks
  (примечание 4 к ст. 13.11). A `start_param` tied to a person is too.
- **Law.** п. 1 ст. 3 152-ФЗ; case № 16-9987/2022 (cookies and device ID are personal data).

### Т2 · Database and webhook server — in Russia · critical
- **What.** Store `user_id` and everything else in a database on the territory of Russia (ч. 5 ст. 18 as amended by
  23-ФЗ). Keep the webhook server there too: «запись» (recording) and «извлечение» (retrieval) happen on it. Cloudflare
  D1 / KV / Workers, Supabase, Vercel, Firebase, Neon outside Russia do not qualify. Fine — 13.11 ч. 8 (sole
  proprietor («ИП») 1–6 млн ₽). Details — [З1](5-abroad.md#з1--database-with-russians-data--in-russia--critical).

### Т3 · Telegram as a data recipient · important
- **[спорно]** The strict position: the data first lands on Telegram's servers abroad, so this is collection using a
  foreign database, and every bot message is a transfer («передача»). The soft one: the person gave the data to
  Telegram themselves, Telegram is an independent operator («самостоятельный оператор»), you receive the data and are
  the **first** to record it in your own database in Russia; a transfer arises when the bot sends the person messages
  with their data.
- **Practical minimum.** Name Telegram (a foreign company) as a recipient in the policy and in the notification of
  cross-border transfer («уведомление о трансграничной передаче»). Check the recipient's country against Приказ РКН
  № 253 (88 countries, no USA; about the UAE — **[не проверено]**). Not on the list — wait 10 working days after
  filing. Send the minimum of data through the bot.

### Т4 · Policy and Telegram's rules · important
- **What.** The personal data processing policy («Политика обработки ПД») — a link in the bot description (BotFather),
  the `/privacy` command, the Mini App footer. It is mandatory both by law (ст. 18.1) and by Telegram's rules (Bot
  Developer Terms, §4). Telegram's standard policy applies by default, but it does not name you as the operator and
  does not replace yours.

### Т5 · «Принимаю» in `/start` · important
- **What.** The bot's first message — links to the agreement («соглашение»), the policy and the separate consent
  («отдельное согласие»), a «Принимаю» button. Into the database: `user_id`, time, version of the texts (ст. 9 ч. 3 —
  you are the one who must prove consent). Consent to advertising messages — a separate optional button (38-ФЗ ст. 18;
  applicability to bots is not directly confirmed, but it is safer to ask).
- **How to fix.** rkn-fixer per [../fix-patterns.md](../fix-patterns.md#checkboxes-and-recording-consent) (the variant for
  a bot).

### Т6 · РКН notification with the bot's purposes · critical
- **What.** Each purpose («цель») separately: access to the library or service, channel subscription check, mailings,
  analytics. Data: `user_id`, username, name, language, subscription status, action history. Databases — only in
  Russia. A single purpose «исполнение договора» (performance of a contract) is not enough for a bot with a
  subscription check, mailings and analytics.
- **Who.** You file it; draft — [template](../templates/rkn-notice-fields.md).

### Т7 · The «free while subscribed to the channel» gate · important
- **No direct ban was found.** Whether ЗоЗПП applies to free access is debatable; the ban on making the purchase of one
  thing conditional on another (ст. 16 ЗоЗПП) is meant for paid goods.
- **Write the condition into the agreement** and warn that access closes when the person unsubscribes.
- **Do not make advertising consent a condition of access:** consent is given «своей волей и в своём интересе» (of
  one's own free will and in one's own interest) (ч. 1 ст. 9).
- **Subscription status** (`getChatMember`) is personal data («ПД») too; the purpose «проверка подписки»
  (subscription check) goes in the policy and the notification.
- **Do not spam** — Telegram's rules prohibit spam (Bot Developer Terms, §5.2).

### Т8 · Login · critical
- **Inside a Mini App** — a grey zone: login goes through Telegram, there is no enforcement practice under КоАП 13.55.
- **On a website** login via Telegram is not allowed (РКН's answer). Do not make a web version with a «Войти через
  Telegram» button; if you need web — login by a Russian phone number, via Госуслуги, Яндекс ID or VK ID. Details —
  group [В](4-login.md).

### Т9 · Channel and bot advertising · critical
- **Advertising in Telegram** — the ФАС moratorium on fines only until 31.12.2026: [РК3](3-ads.md#рк3--advertising-on-telegram-youtube-instagram--critical).
  If you buy paid placements («посевы») anyway — erid and ЕРИР ([РК2](3-ads.md#рк2--labeling--critical)).
- **A channel with 10k+ subscribers** — onto the РКН list ([РК4](3-ads.md#рк4--channels-with-10k-subscribers--important)).
- **Posts about your own bot in your own channel** — whether labeling («маркировка») is needed: ФАС has no official
  position **[не проверено]**.
- **Do not promise income** in the bot description ([РК5](3-ads.md#рк5--no-income-promises--important)) and do not advertise VPNs ([РК6](3-ads.md#рк6--no-vpn-advertising--important)).

### Т10 · Money in the bot · critical
- **Telegram Stars.** Under Telegram's rules, digital goods and services in a bot are sold only for Stars (Bot
  Developer Terms, §6.2). Stars are withdrawn via Fragment into TON **[не проверено]**.
- **Cryptocurrency.** Receiving cryptocurrency for your own goods and services in Russia is prohibited (282-ФЗ of
  04.08.2026, from 01.09.2026, according to reviews). The «Stars → TON» chain is **high risk**: show it to a lawyer
  before launching anything paid.
- **Receipts and subscription.** Self-employed («самозанятый»): a receipt in «Мой налог» for every payment ([О5](2-payment.md#о5--receipts--important)).
  Subscription — auto-renewal rules under 376-ФЗ ([О3](2-payment.md#о3--subscription-auto-renewal--critical)).

### Т11 · Analytics counters in a Mini App · important
- **What.** A Mini App is a web page: Метрика (Yandex Metrica) — only after consent **[спорно]**, Google Analytics and
  foreign pixels — no (ст. 12; ч. 5 ст. 18 — [спорно], see З6). Check that the URL fragment with `tgWebAppData` (it
  holds the user's id and name) does not end up in the URL the counter records — that is personal data («ПД»). A Mini
  App domain in the .ru or .рф zone — confirm it via Госуслуги ([Р10](1-registration.md#р10--domain-ru-рф-su--critical)).

### Т12 · Backup channel · nice to have
- **Not about the law, but it decides the product's fate.** Since 10.02.2026 РКН has officially been slowing down
  Telegram, in spring 2026 there were mass outages, in November — proxy blocking. ФАС links the advertising ban to
  these restrictions. Building your only channel to the Russian audience on Telegram is a risk: set up a site on your
  own domain in advance.
