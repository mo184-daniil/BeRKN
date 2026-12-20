# How to fix in code

> For rkn-fixer and for you. Only the items that have an «ок» in `.berkn/plan.md`. Fewer edits is better: one item —
> one clear edit. You do not touch `.env` and keys; leave new environment variables empty and tell the person what to
> put in them. New dependencies — only with permission.

## Checkboxes and recording consent

Items Р3, Р5, Р6, Т5.

1. **Form.** Two required checkboxes (agreement, consent to personal data processing («согласие на обработку ПД»))
   and one optional (advertising mailings). Each has a link to its own document. No `checked`, no `defaultChecked`,
   no `useState(true)`.
2. **Server.** The registration handler rejects a request without the required consents (a 400 response with clear
   text). A check only in the browser does not count.
3. **Record.** A consents table, not a flag in the profile. The `user_id` type is the same as the user id in the
   project: in Supabase it is the `uuid` from `auth.users`. Turn on RLS (row access rules) right away and give the
   owner only their own rows — as in BeSecurity, item Б1:

   ```sql
   -- Supabase: id пользователя — uuid из auth.users
   create table public.consents (
     id bigint generated always as identity primary key,
     user_id uuid not null references auth.users (id) on delete cascade,  -- хранить дольше аккаунта — реши с юристом
     doc text not null,                  -- 'terms' | 'pd' | 'ads'
     doc_version text not null,          -- '2026-12-02' или хеш текста
     accepted boolean not null,
     created_at timestamptz not null default now(),
     source text                         -- 'web_signup' | 'bot_start' | 'settings'
   );

   alter table public.consents enable row level security;

   create policy "consents: читать свои" on public.consents
     for select to authenticated using ((select auth.uid()) = user_id);
   create policy "consents: добавлять свои" on public.consents
     for insert to authenticated with check ((select auth.uid()) = user_id);
   -- Политик update и delete нет: запись согласия не меняют и не удаляют.
   ```

   - Withdrawing consent — a new row with `accepted = false`; old rows are not deleted.
   - When you record the consent at registration, when there is no login yet (`auth.uid()` is empty) — write from the
     server with the server key: it bypasses RLS, so it lives only in server code (BeSecurity, item Б6). Do not
     grant `anon` rights on the table.
   - Not Supabase: `user_id` of the same type as the id in your users table, and a foreign key to it. A Telegram bot
     without its own table: `user_id bigint` (the Telegram user_id is an integer), written only by the bot's server.
4. **Text version.** A constant or a field in the document (`PD_CONSENT_VERSION = '2026-12-02'`); you changed the
   text — change the version.
5. **Bot.** In `/start` — links to the three documents and the buttons «Принимаю» and «Получать новости» (the second
   is optional). Until «Принимаю», the bot saves nothing except what is needed to reply.
6. **Mailings.** The code that sends advertising emails filters by the latest consent `ads = true`; every email has
   an «отписаться» link that writes `accepted = false`.

## Counters only after consent

Items Р7, З6, Т11.

1. Remove Google Analytics, GTM with GA and foreign pixels (З6) — together with the scripts in `layout`, `_document`,
   `index.html`.
2. Connect Метрика **from code after consent**, not with a tag in `<head>`:

   ```js
   // одна функция, которую зовут и баннер, и загрузка страницы
   function loadMetrika() {
     if (window.__ymLoaded) return;
     if (localStorage.getItem('cookie_consent') !== 'accepted') return;
     window.__ymLoaded = true;
     const s = document.createElement('script');
     s.src = 'https://mc.yandex.ru/metrika/tag.js';
     s.async = true;
     document.head.appendChild(s);
     // дальше — обычная инициализация ym(ID, 'init', {...}) после загрузки скрипта
   }
   ```

3. Banner: «Принять» and «Отказаться» — equal buttons. «Принять» writes `accepted` and calls `loadMetrika()`;
   «Отказаться» writes `rejected` and loads nothing. The choice can be changed in the footer («Настройки cookie»).
4. A common mistake: the banner writes the choice, but the counter code does not read it. Check that the Метрика tag
   is not inserted anywhere else.
5. In a Mini App do not pass to the counter the address with `#tgWebAppData=...` — cut off the fragment before
   initialization.
6. Check: incognito → F12 → Network → reload → before «Принять» there are no requests to `mc.yandex.ru`.

## Cancelling a subscription and deleting a card

Item О3.

1. In the account — the buttons «Отменить подписку» and «Удалить карту». No calls or emails to support.
2. «Удалить карту» unbinds the saved payment method **at the payment provider** (its API), not only hides it in the
   interface. After that the code does not create repeat charges.
3. «Отменить подписку» turns off auto-renewal; access — until the end of the paid period or with a refund for the
   unused part (according to the refund rules).
4. The repeat-charge job checks before every charge: the subscription is not cancelled, the payment method is not
   deleted.
5. The «продлевать автоматически» checkbox on the payment screen is not pre-checked (О4).

## Login only by Russian methods

Items В1–В5, Т8.

1. First — the method that stays: login by a Russian phone number (code by SMS or call), Яндекс ID, VK ID or
   Госуслуги. Which one — the person decides: each has its own account and contract.
2. Then — linking for old accounts: a person who logged in through Google logs in by a code to their email and links
   a phone or Яндекс ID / VK ID. Accounts are not deleted.
3. Only after that — remove the Google, Apple, GitHub buttons and the Telegram Login Widget and turn off the
   providers in the settings (Supabase → Authentication → Providers and so on — the person does this in the panel).
4. A letter to users in advance: «вход через Google отключаем с такого-то числа, привяжи телефон».
5. Check: there are no foreign buttons on the login page; the script does not find `В1` and `В3`.

## Anonymization before AI

Item ИИ3.

1. Before the request, replace full names, emails, phones, addresses, document numbers with the labels `[ИМЯ_1]`,
   `[ПОЧТА_1]`, `[ТЕЛ_1]`. The «label → value» table lives only in the memory of the request or in a database in РФ.
2. Regular expressions catch emails and phones; full names are not caught this way — you need a dictionary of names
   or a Russian model for markup. Test the filter on examples with full names.
3. `user_id`, IP, chat history do not go into the request if they are not needed.
4. The model's answer is assembled back on your side: the labels are replaced with the values.
5. A note in the report: anonymization lowers the risk, but whether the data stops being personal data (ПД) is
   **[спорно]**.

## Details in the footer

Item Р8.

1. In the footer — links to the policy, the consent, the agreement or offer, the refund rules, a contact email.
2. The details — only placeholders: `{{ФИО_ИЛИ_НАИМЕНОВАНИЕ}}`, `{{ИНН}}`, `{{ОГРН_ИЛИ_ОГРНИП}}`, `{{АДРЕС}}`,
   `{{EMAIL}}`. For a self-employed person — full name, «плательщик НПД», ИНН **[спорно]**. The person fills in the
   numbers.
3. It is convenient to keep the placeholders in one site settings file, so that the footer, the offer and the policy
   take them from there.

## Links to documents

Items Р2, Р4, Т4.

1. A footer on every page and a link at every form where data is entered.
2. The documents are separate pages (`/privacy`, `/consent`, `/terms`, `/refund`), each with a date and a version.
3. Bot: a link to the policy in the description (BotFather — the person does this), the `/privacy` command, the
   Mini App footer.
