# В · Login to the website and the app

> From 07.07.2026 КоАП 13.55 is in force (199-ФЗ от 26.06.2026): the owner of a website or app with a login authorizes
> users from Russia only by the methods from 149-ФЗ (в ред. 406-ФЗ). Laws as of 02.12.2026.
> Not legal advice. For vibe coders with Supabase Auth and a Google button — the most common hole of this year.

**Fine 13.55** (КоАП text as amended on 01.10.2026): citizen («гражданин») 10–20 тыс. ₽, official («должностное лицо»)
30–50 тыс. ₽, legal entity («юрлицо») 500–700 тыс. ₽. Sole proprietor («ИП») — 30–50 тыс. ₽ as an official under the
note to ст. 2.4 КоАП **[спорно: часть обзоров приравнивает ИП к гражданам — 10–20 тыс. ₽]**. There is no separate
part on a repeat violation in ст. 13.55; the figure «до 1,4 млн ₽» from reviews is a repeat violation under the
neighboring ст. 13.56 on recommendations (checked against the КоАП text on 08.12.2026, item
[Р11](1-registration.md#р11--рекомендации-по-действиям-пользователя--критично)).

### В1 · No login through foreign services · critical
- **What.** For users from the RF the following are not allowed: «Войти через Google», Apple ID, GitHub, Facebook, X,
  Microsoft, Discord, foreign social networks and foreign email as a login method.
- **How to check.** Script (`В1`): `signInWithOAuth({ provider: 'google' })`, `GoogleProvider`, `next-auth/providers/*`,
  Firebase `GoogleAuthProvider`, button texts. The agent checks the login provider settings (Supabase → Authentication →
  Providers, Clerk, Auth0) — from the config in the code, without reading `.env`.
- **Login by domain or country.** Sometimes the server picks the login methods itself: on `.ru` — only Russian ones, on
  `.com` — Google as well (`host.endsWith('.ru')`, `hostname === '…ru'`, headers `cf-ipcountry`,
  `x-vercel-ip-country`, `request.geo`). The script sees such places near the login and gives В1 «!» (check by eye)
  instead of ✗; a region condition elsewhere (database, language) does not change В1. The agent reads the condition:
  what exactly is turned off and for whom. What is visible on `.ru` — a public address with the login methods
  (`--page`) or a line for the person «открой сайт.ru → Войти → какие кнопки видишь?». The status is set by the
  Russian domain: no foreign methods on `.ru` — ✓. A second domain for a foreign audience (another language, prices
  not in rubles) — not ✗ and not «~», but a line for the lawyer [спорно: закон говорит о пользователях из РФ, а не о
  домене]. The second domain is also for Russians (Russian language, rubles) and has Google — **~ частично** and a
  line for the lawyer. Checking the country by IP (`cf-ipcountry` = RU → only Russian methods) is closer to the law,
  but is bypassed with a VPN — also [спорно].
- **How to fix.** rkn-fixer: remove the buttons and providers for users from the RF and provide a Russian method (В2)
  without losing old accounts (В5). The procedure — [../fix-patterns.md](../fix-patterns.md#login-only-by-russian-methods).

### В2 · There is a Russian login method · critical
- **What.** Allowed: a Russian phone number, Госуслуги (ЕСИА), Единая биометрическая система (Unified Biometric
  System), a Russian information system («российская информационная система») — for example, Яндекс ID, VK ID.
- **How to check.** The script (`В2`) sees Яндекс ID, VK ID, ЕСИА. Agent: phone login with code verification, the
  number is Russian.
- **How to fix.** rkn-fixer connects the method you chose. You set up the keys and access to the Яндекс, VK and SMS
  gateway dashboards yourself; the agent writes the code and leaves the environment variables empty.

### В3 · No Telegram login on the website · critical
- **What.** According to a РКН answer (ppc.world, 21.07.2026), authorization («авторизация») on a **website** by
  Telegram ID is not allowed: Telegram Login Widget and «Войти через Telegram» are banned. Inside a Mini App it is a
  gray area: according to one of the authors of the law, "there is no authorization" («авторизации нет»), it is on
  Telegram's side. There is no enforcement practice yet — item [Т8](8-telegram.md#т8--login--critical).
- **How to check.** Script (`В3`): `telegram-widget.js`, `data-telegram-login`, `oauth.telegram.org`.
- **How to fix.** The web version — login by a Russian number, through Госуслуги, Яндекс ID or VK ID.

### В4 · Email and password login · important
- **[спорно]** В списке способов из 149-ФЗ почты нет, но и прямого запрета входа «почта + пароль» в тексте нет.
  Обзоры расходятся: одни относят к запрещённым любую иностранную почту (Gmail, Outlook), другие считают, что ручной
  ввод почты как логина под запрет не попадает. Разъяснений РКН не нашлось.
- **What to do.** Decide with a lawyer. The safest option — the main login through a method from В2, email — for
  messages.

### В5 · Old accounts are not lost · important
- **What.** You removed the Google button — people who logged in only through it will not be able to log in. The law
  does not require deleting their accounts.
- **How to fix.** rkn-fixer: link a phone or Яндекс ID / VK ID to the existing account (by a matching verified email or
  through a code), an email to users in advance. The agent does not export real users' data.
