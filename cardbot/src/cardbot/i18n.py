"""Локализация интерфейса: русский, английский, польский.

Язык хранится на пользователя в той же sqlite-базе. При первом обращении
берём язык из профиля Telegram (language_code), иначе — русский.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .db import open_db

LANGUAGES: dict[str, str] = {
    "ru": "Русский",
    "en": "English",
    "pl": "Polski",
}

DEFAULT_LANGUAGE = "ru"

STRINGS: dict[str, dict[str, str]] = {
    "menu.carousel": {
        "ru": "📸 Карусель из текста",
        "en": "📸 Carousel from text",
        "pl": "📸 Karuzela z tekstu",
    },
    "menu.circle": {
        "ru": "🎬 Кружок с субтитрами",
        "en": "🎬 Video note with captions",
        "pl": "🎬 Kółeczko z napisami",
    },
    "menu.styles": {
        "ru": "🎨 Шаблоны",
        "en": "🎨 Templates",
        "pl": "🎨 Szablony",
    },
    "menu.pro": {
        "ru": "💎 PRO",
        "en": "💎 PRO",
        "pl": "💎 PRO",
    },
    "menu.ref": {
        "ru": "🎁 Пригласить друга",
        "en": "🎁 Invite a friend",
        "pl": "🎁 Zaproś znajomego",
    },
    "menu.lang": {
        "ru": "🌍 Язык",
        "en": "🌍 Language",
        "pl": "🌍 Język",
    },
    "menu.brand": {
        "ru": "🏷 Бренд",
        "en": "🏷 Brand",
        "pl": "🏷 Marka",
    },
    "menu.admin": {
        "ru": "🛠 Админ-панель",
        "en": "🛠 Admin panel",
        "pl": "🛠 Panel administratora",
    },
    "menu.cancel": {
        "ru": "✖️ Отмена",
        "en": "✖️ Cancel",
        "pl": "✖️ Anuluj",
    },
    "start.body": {
        "ru": (
            "Привет. Я делаю две вещи за 10 секунд:\n\n"
            "📸 Карусель — пришли заметку, получишь 5–7 карточек 1080×1350 "
            "в одном из {themes} шаблонов.\n"
            "🎬 Кружок — пришли видео, получишь кружок с крупными субтитрами и рамкой."
        ),
        "en": (
            "Hi. I make two things in 10 seconds:\n\n"
            "📸 Carousel — send a note and get 5–7 cards 1080×1350 "
            "in one of {themes} templates.\n"
            "🎬 Video note — send a video and get a round note with big captions and a frame."
        ),
        "pl": (
            "Cześć. Robię dwie rzeczy w 10 sekund:\n\n"
            "📸 Karuzela — wyślij notatkę, dostaniesz 5–7 kart 1080×1350 "
            "w jednym z {themes} szablonów.\n"
            "🎬 Kółeczko — wyślij wideo, dostaniesz kółeczko z dużymi napisami i ramką."
        ),
    },
    "start.admin": {
        "ru": "\n\n🛠 Ты админ: /admin — панель с цифрами и данными.",
        "en": "\n\n🛠 You are an admin: /admin — the panel with numbers and data.",
        "pl": "\n\n🛠 Jesteś adminem: /admin — panel z liczbami i danymi.",
    },
    "help.body": {
        "ru": (
            "Как пользоваться:\n"
            "1. «Карусель из текста» → пришли заметку, голосовое или ссылку на статью "
            "(от 40 символов) → выбери шаблон и формат (4:5, 1:1, 9:16).\n"
            "2. «Кружок с субтитрами» → пришли видео до 60 секунд → выбери рамку.\n"
            "3. В любом чате: @{bot} → свои карусели.\n\n"
            "Команды: /styles — все шаблоны картинками, /history — мои карусели, "
            "/limit — остаток на сегодня, /pro — активировать PRO, /lang — сменить язык, "
            "/brand — свой цвет и логотип, /privacy — что я храню, /mydata — копия "
            "твоих данных файлом, /cancel — отмена."
        ),
        "en": (
            "How to use:\n"
            "1. Carousel from text → send a note, a voice message or an article link "
            "(40+ characters) → pick a template and a format (4:5, 1:1, 9:16).\n"
            "2. Video note with captions → send a video up to 60 seconds → pick a frame.\n"
            "3. In any chat: @{bot} → your carousels.\n\n"
            "Commands: /styles — all templates as pictures, /history — your carousels, "
            "/limit — what is left today, /pro — activate PRO, /lang — change language, "
            "/brand — your colour and logo, /privacy — what I keep, /mydata — a copy "
            "of your data as a file, /cancel — cancel."
        ),
        "pl": (
            "Jak korzystać:\n"
            "1. Karuzela z tekstu → wyślij notatkę, głosówkę lub link do artykułu "
            "(od 40 znaków) → wybierz szablon i format (4:5, 1:1, 9:16).\n"
            "2. Kółeczko z napisami → wyślij wideo do 60 sekund → wybierz ramkę.\n"
            "3. W dowolnym czacie: @{bot} → swoje karuzele.\n\n"
            "Komendy: /styles — wszystkie szablony obrazkami, /history — moje karuzele, "
            "/limit — ile zostało na dziś, /pro — aktywuj PRO, /lang — zmień język, "
            "/brand — własny kolor i logo, /privacy — co przechowuję, /mydata — kopia "
            "twoich danych plikiem, /cancel — anuluj."
        ),
    },
    "quota.free": {
        "ru": "Бесплатно: осталось {remaining} из {limit} на сегодня (UTC).",
        "en": "Free plan: {remaining} of {limit} left today (UTC).",
        "pl": "Za darmo: zostało {remaining} z {limit} na dziś (UTC).",
    },
    "quota.pro": {
        "ru": "PRO{until}: {used} из {limit} сегодня.",
        "en": "PRO{until}: {used} of {limit} today.",
        "pl": "PRO{until}: {used} z {limit} dziś.",
    },
    "limit.title": {
        "ru": "Тариф: {plan}",
        "en": "Plan: {plan}",
        "pl": "Plan: {plan}",
    },
    "refusal": {
        "ru": (
            "Лимит на сегодня закончился: {limit} генераций в сутки. "
            "Счётчик обнулится в 00:00 UTC.\n\n"
            "PRO снимает лимит: пришли /pro, если у тебя есть код."
        ),
        "en": (
            "Daily limit reached: {limit} generations per day. "
            "The counter resets at 00:00 UTC.\n\n"
            "PRO lifts the limit: send /pro if you have a code."
        ),
        "pl": (
            "Dzienny limit się skończył: {limit} generacji na dobę. "
            "Licznik zeruje się o 00:00 UTC.\n\n"
            "PRO znosi limit: wyślij /pro, jeśli masz kod."
        ),
    },
    "sub.need": {
        "ru": (
            "Бесплатно бот работает по подписке на канал {url}.\n"
            "Подпишись и пришли материал снова.\n\n"
            "PRO подписку не требует."
        ),
        "en": (
            "The bot is free with a subscription to the channel {url}.\n"
            "Subscribe and send your material again.\n\n"
            "PRO needs no subscription."
        ),
        "pl": (
            "Bot jest darmowy przy subskrypcji kanału {url}.\n"
            "Zasubskrybuj i wyślij materiał jeszcze raz.\n\n"
            "PRO nie wymaga subskrypcji."
        ),
    },
    "sub.button": {
        "ru": "📣 Подписаться",
        "en": "📣 Subscribe",
        "pl": "📣 Subskrybuj",
    },
    "sub.check_button": {
        "ru": "✅ Я подписался",
        "en": "✅ I subscribed",
        "pl": "✅ Zasubskrybowałem",
    },
    "sub.missing": {
        "ru": "Подписки пока не видно — проверь канал и нажми ещё раз.",
        "en": "No subscription yet — check the channel and tap again.",
        "pl": "Nie widzę subskrypcji — sprawdź kanał i naciśnij jeszcze raz.",
    },
    "sub.ok": {
        "ru": "Подписка видна. Пришли материал — соберу карусель или кружок.",
        "en": "Subscription found. Send your material — I will make a carousel or a note.",
        "pl": "Subskrypcja widoczna. Wyślij materiał — zrobię karuzelę lub kółeczko.",
    },
    "sub.seen": {
        "ru": "Подписка видна",
        "en": "Subscription found",
        "pl": "Subskrypcja widoczna",
    },
    "sub.none": {
        "ru": "Подписки на каналы не прошу — просто пользуйся.",
        "en": "No channel subscription needed — just use the bot.",
        "pl": "Nie wymagam subskrypcji kanału — po prostu korzystaj.",
    },
    "sub.line": {
        "ru": "Бесплатно — по подписке на канал {url}.",
        "en": "Free with a subscription to the channel {url}.",
        "pl": "Za darmo przy subskrypcji kanału {url}.",
    },
    "cancelled": {
        "ru": "Отменил.",
        "en": "Cancelled.",
        "pl": "Anulowane.",
    },
    "styles.empty": {
        "ru": "Превью шаблонов на этом сервере ещё не собраны.",
        "en": "Template previews are not built on this server yet.",
        "pl": "Podglądy szablonów nie są jeszcze zbudowane na tym serwerze.",
    },
    "styles.hint": {
        "ru": "Пришли заметку — и выбери любой из этих шаблонов, карточки соберутся в нём.",
        "en": "Send a note — then pick any of these templates and the cards will be made in it.",
        "pl": "Wyślij notatkę — potem wybierz dowolny z tych szablonów, a karty powstaną w nim.",
    },
    "history.empty": {
        "ru": "История пуста: покажи мне заметку — и карусель появится здесь.",
        "en": "History is empty: send me a note and your carousel will appear here.",
        "pl": "Historia jest pusta: wyślij notatkę, a karuzela pojawi się tutaj.",
    },
    "history.header": {
        "ru": (
            "Последние карусели. 📤 — переслать заново, 🗜 ZIP — файлы для загрузки "
            "в Threads/Insta.\nХраню 20 штук, старые уходят сами."
        ),
        "en": (
            "Recent carousels. 📤 — send again, 🗜 ZIP — files to upload to Threads/Insta.\n"
            "I keep 20, older ones are removed automatically."
        ),
        "pl": (
            "Ostatnie karuzele. 📤 — wyślij ponownie, 🗜 ZIP — pliki do Threads/Insta.\n"
            "Trzymam 20, starsze usuwają się same."
        ),
    },
    "theme.prompt": {
        "ru": "Текст принят: {chars} символов. Выбери шаблон:\n",
        "en": "Text received: {chars} characters. Pick a template:\n",
        "pl": "Tekst przyjęty: {chars} znaków. Wybierz szablon:\n",
    },
    "too_short": {
        "ru": "Мало текста: {chars} символов. Пришли хотя бы {min}.",
        "en": "Too little text: {chars} characters. Send at least {min}.",
        "pl": "Za mało tekstu: {chars} znaków. Wyślij co najmniej {min}.",
    },
    "too_long": {
        "ru": (
            "Слишком много: {chars} символов. Пришли до {max} — "
            "остальное уйдёт в следующую карусель."
        ),
        "en": (
            "Too much: {chars} characters. Send up to {max} — "
            "the rest goes into the next carousel."
        ),
        "pl": (
            "Za dużo: {chars} znaków. Wyślij do {max} — "
            "reszta trafi do następnej karuzeli."
        ),
    },
    "too_short_hint": {
        "ru": " — из такого получится одна карточка-цитата.",
        "en": " — that makes a single quote card.",
        "pl": " — z tego powstanie jedna karta-cytat.",
    },
    "theme.formats": {
        "ru": "\nФормат можно сменить кнопками ниже.",
        "en": "\nYou can change the format with the buttons below.",
        "pl": "\nFormat zmienisz przyciskami poniżej.",
    },
    "lang.title": {
        "ru": "🌍 Язык интерфейса. Сейчас: {current}.",
        "en": "🌍 Interface language. Now: {current}.",
        "pl": "🌍 Język interfejsu. Teraz: {current}.",
    },
    "lang.saved": {
        "ru": "Готово, интерфейс на языке: {name}.",
        "en": "Done, the interface is now in {name}.",
        "pl": "Gotowe, interfejs jest teraz w języku: {name}.",
    },
    "after.other_theme": {
        "ru": "🔁 Другая тема",
        "en": "🔁 Another template",
        "pl": "🔁 Inny szablon",
    },
    "after.circle": {
        "ru": "🎬 Сделать кружок",
        "en": "🎬 Make a video note",
        "pl": "🎬 Zrób kółeczko",
    },
    "after.inline": {
        "ru": "📤 В инлайн-режиме",
        "en": "📤 In inline mode",
        "pl": "📤 W trybie inline",
    },
    "after.make": {
        "ru": "🤝 Сделать так же",
        "en": "🤝 Make one like this",
        "pl": "🤝 Zrób tak samo",
    },
    "forget.done": {
        "ru": (
            "Стёр всё, что у меня было про тебя: карусели и файлы, тариф, реферальные "
            "коды и чеки. Начнём заново — /start."
        ),
        "en": (
            "I erased everything I had about you: carousels and files, plan, referral "
            "codes and receipts. Let's start over — /start."
        ),
        "pl": (
            "Usunąłem wszystko, co o tobie miałem: karuzele i pliki, plan, kody poleceń "
            "i paragony. Zaczynamy od nowa — /start."
        ),
    },
    "privacy.body": {
        "ru": (
            "Что я храню: твой id, тариф, счётчик действий за сутки, до 20 последних "
            "каруселей (картинки и file_id), реферальные коды и номера чеков, язык "
            "интерфейса. Тексты заметок и голосовые не сохраняю: обработал и забыл.\n"
            "Чего не делаю: не передаю данные третьим лицам, не читаю чужие чаты.\n"
            "/forget удаляет всё личное сразу, /mydata присылает копию файлом."
        ),
        "en": (
            "What I store: your id, plan, daily action counter, up to 20 recent "
            "carousels (images and file_id), referral codes and receipt numbers, "
            "interface language. I do not keep note texts or voice messages: "
            "processed and forgotten.\n"
            "What I never do: share data with third parties, read other people's chats.\n"
            "/forget erases everything personal at once."
        ),
        "pl": (
            "Co przechowuję: twoje id, plan, dzienny licznik akcji, do 20 ostatnich "
            "karuzel (obrazki i file_id), kody poleceń i numery paragonów, język "
            "interfejsu. Nie zapisuję tekstów notatek ani głosówek: przetworzone i zapomniane.\n"
            "Czego nie robię: nie przekazuję danych osobom trzecim, nie czytam cudzych czatów.\n"
            "/forget od razu usuwa wszystko osobiste, /mydata wysyła kopię plikiem."
        ),
    },
    "spam.duplicate": {
        "ru": (
            "Похоже на дубль: это же сообщение уже приходило несколько раз. "
            "Соберу карусель, но дальше лучше присылать новую заметку."
        ),
        "en": (
            "Looks like a duplicate: this message already came in a few times. "
            "I'll build the carousel, but next time send a new note."
        ),
        "pl": (
            "To wygląda na duplikat: ta wiadomość już kilka razy przychodziła. "
            "Zrobię karuzelę, ale następnym razem wyślij nową notatkę."
        ),
    },
    "spam.rude": {
        "ru": "Давай без грубости — так дело пойдёт быстрее. Карусель собираю.",
        "en": "Let's keep it civil — things go faster that way. Building the carousel.",
        "pl": "Bez obraźliwych słów — tak idzie szybciej. Robię karuzelę.",
    },
    "mydata.caption": {
        "ru": (
            "📄 Копия твоих данных файлом: профиль, действия по дням, карусели, "
            "платежи и реферальные итоги. Чужих данных в файле нет."
        ),
        "en": (
            "📄 A copy of your data: profile, daily actions, carousels, payments "
            "and referral totals. No one else's data is in the file."
        ),
        "pl": (
            "📄 Kopia twoich danych: profil, dzienne akcje, karuzele, płatności "
            "i wyniki poleceń. W pliku nie ma cudzych danych."
        ),
    },
    "mydata.failed": {
        "ru": "Не смог собрать файл. Попробуй ещё раз чуть позже.",
        "en": "Could not build the file. Please try again a bit later.",
        "pl": "Nie udało się zbudować pliku. Spróbuj ponownie później.",
    },
    "bot.chek_ne_nayden": {
        "ru": "Чек не найден.",
        "en": "Receipt not found.",
        "pl": "Nie znaleziono potwierdzenia.",
    },
    "bot.chitayu_fayl": {
        "ru": "⏳ Читаю файл…",
        "en": "⏳ Reading the file…",
        "pl": "⏳ Czytam plik…",
    },
    "bot.chitayu_tekst_so": {
        "ru": "⏳ Читаю текст со скриншота…",
        "en": "⏳ Reading text from the screenshot…",
        "pl": "⏳ Czytam tekst ze zrzutu ekranu…",
    },
    "bot.chitayu_tekst_so2": {
        "ru": "⏳ Читаю текст со скриншотов…",
        "en": "⏳ Reading text from the screenshots…",
        "pl": "⏳ Czytam tekst ze zrzutów ekranu…",
    },
    "bot.chto_delaem": {
        "ru": "Что делаем?",
        "en": "What are we doing?",
        "pl": "Co robimy?",
    },
    "bot.chtoto_slomalos_na": {
        "ru": "Что-то сломалось на моей стороне. Ошибку записал — попробуй ещё раз или пришли другой текст.",
        "en": "Something broke on my side. I logged the error — try again or send another text.",
        "pl": "Coś się zepsuło po mojej stronie. Zapisałem błąd — spróbuj jeszcze raz albo wyślij inny tekst.",
    },
    "bot.cvet_i_logotip": {
        "ru": "Цвет и логотип убраны, карточки снова с родным акцентом.",
        "en": "Color and logo removed, cards are back to their native accent.",
        "pl": "Kolor i logo usunięte, karty wróciły do rodzimego akcentu.",
    },
    "bot.dostup_k_botu": {
        "ru": "Доступ к боту закрыт.",
        "en": "Access to the bot is closed.",
        "pl": "Dostęp do bota jest zamknięty.",
    },
    "bot.eta_karusel_ne": {
        "ru": "Эта карусель не твоя или уже удалена.",
        "en": "This carousel is not yours or has been deleted.",
        "pl": "Ta karuzela nie jest twoja albo została usunięta.",
    },
    "bot.eta_karusel_sohranena": {
        "ru": "Эта карусель сохранена без раскладки — собери её заново.",
        "en": "This carousel was saved without its layout — build it again.",
        "pl": "Ta karuzela została zapisana bez układu — zbuduj ją ponownie.",
    },
    "bot.eta_karusel_uzhe": {
        "ru": "Эта карусель уже удалена.",
        "en": "This carousel has already been deleted.",
        "pl": "Ta karuzela została już usunięta.",
    },
    "bot.eta_tema_seychas": {
        "ru": "Эта тема сейчас недоступна — выбери другую.",
        "en": "This theme is unavailable right now — pick another one.",
        "pl": "Ten motyw jest teraz niedostępny — wybierz inny.",
    },
    "bot.eto_komanda_admina": {
        "ru": "Это команда админа бота.",
        "en": "This is a bot admin command.",
        "pl": "To polecenie administratora bota.",
    },
    "bot.eto_ne_cvet": {
        "ru": "Это не цвет. Нужен HEX из шести цифр: #FF4A2E.",
        "en": "That's not a color. Need a six-digit HEX: #FF4A2E.",
        "pl": "To nie jest kolor. Potrzebny sześciocyfrowy HEX: #FF4A2E.",
    },
    "bot.eto_ne_video": {
        "ru": "Это не видео — пришли ролик или кружок.",
        "en": "That's not a video — send a clip or a video note.",
        "pl": "To nie jest wideo — wyślij klip lub wiadomość wideo.",
    },
    "bot.etot_chek_uzhe": {
        "ru": "Этот чек уже возвращён.",
        "en": "This receipt has already been refunded.",
        "pl": "To potwierdzenie zostało już zwrócone.",
    },
    "bot.etot_shablon_bolshe": {
        "ru": "Этот шаблон больше недоступен.",
        "en": "This template is no longer available.",
        "pl": "Ten szablon nie jest już dostępny.",
    },
    "bot.etu_karusel_uzhe": {
        "ru": "Эту карусель уже убрали из витрины.",
        "en": "This carousel has already been removed from the showcase.",
        "pl": "Ta karuzela została już usunięta z witryny.",
    },
    "bot.fayl_bolshe_5": {
        "ru": "Файл больше 5 МБ — пришли поменьше.",
        "en": "File is over 5 MB — send a smaller one.",
        "pl": "Plik jest większy niż 5 MB — wyślij mniejszy.",
    },
    "bot.fayl_ne_skachalsya": {
        "ru": "Файл не скачался. Пришли его ещё раз или текстом.",
        "en": "The file didn't download. Send it again or as text.",
        "pl": "Plik się nie pobrał. Wyślij go jeszcze raz albo tekstem.",
    },
    "bot.fayly_karuseli_uzhe": {
        "ru": "Файлы карусели уже стёрты.",
        "en": "Carousel files have already been erased.",
        "pl": "Pliki karuzeli zostały już wymazane.",
    },
    "bot.gonka_chek_uzhe": {
        "ru": "Гонка: чек уже отмечен возвращённым.",
        "en": "Race: receipt already marked as refunded.",
        "pl": "Wyścig: potwierdzenie już oznaczone jako zwrócone.",
    },
    "bot.horosho_napominaniya_vyklyucheny": {
        "ru": "Хорошо, напоминания выключены. Оплаченные дни PRO остаются в силе.",
        "en": "Alright, reminders are off. Your paid PRO days stay active.",
        "pl": "Dobrze, przypomnienia wyłączone. Opłacone dni PRO pozostają aktywne.",
    },
    "bot.ishodnik_udaln_prishli": {
        "ru": "Исходник удалён — пришли видео заново.",
        "en": "Source deleted — send the video again.",
        "pl": "Źródło usunięte — wyślij wideo ponownie.",
    },
    "bot.istoriya_pusta_pokazhi": {
        "ru": "История пуста: покажи мне заметку — и карусель появится здесь.",
        "en": "History is empty: show me a note — and the carousel will appear here.",
        "pl": "Historia jest pusta: pokaż mi notatkę — a karuzela pojawi się tutaj.",
    },
    "bot.karusel_skryta_zhaloba": {
        "ru": "Карусель скрыта, жалоба закрыта.",
        "en": "Carousel hidden, report closed.",
        "pl": "Karuzela ukryta, zgłoszenie zamknięte.",
    },
    "bot.karusel_uzhe_nedostupna": {
        "ru": "Карусель уже недоступна — собери её заново.",
        "en": "Carousel no longer available — build it again.",
        "pl": "Karuzela nie jest już dostępna — zbuduj ją ponownie.",
    },
    "bot.karusel_v_vitrine": {
        "ru": "Карусель в витрине — спасибо! Убрать можно в /history.",
        "en": "Carousel is in the showcase — thanks! You can remove it in /history.",
        "pl": "Karuzela jest w witrynie — dzięki! Możesz ją usunąć w /history.",
    },
    "bot.knopka_ustarela": {
        "ru": "Кнопка устарела.",
        "en": "Button is outdated.",
        "pl": "Przycisk jest nieaktualny.",
    },
    "bot.kod_ne_podoshl": {
        "ru": "Код не подошёл: он одноразовый, чужой или уже активирован. Пришли /pro и попробуй другой.",
        "en": "Code didn't work: it's single-use, someone else's, or already activated. Send /pro and try another.",
        "pl": "Kod nie pasuje: jest jednorazowy, cudzy albo już aktywowany. Wyślij /pro i spróbuj inny.",
    },
    "bot.kod_uzhe_aktivirovan": {
        "ru": "Код уже активирован или не существует. Без кода тоже можно: бесплатные генерации остаются.",
        "en": "Code already activated or doesn't exist. You can go without it: free generations stay.",
        "pl": "Kod już aktywowany albo nie istnieje. Można bez niego: darmowe generacje zostają.",
    },
    "bot.logotip_sohrann_poyavitsya": {
        "ru": "Логотип сохранён — появится на финальной карточке.",
        "en": "Logo saved — it will appear on the final card.",
        "pl": "Logo zapisane — pojawi się na ostatniej karcie.",
    },
    "bot.na_kartinke_pochti": {
        "ru": "На картинке почти нет текста. Пришли заметку сообщением.",
        "en": "Almost no text in the picture. Send the note as a message.",
        "pl": "Prawie nie ma tekstu na obrazku. Wyślij notatkę wiadomością.",
    },
    "bot.na_skrinshote_pochti": {
        "ru": "На скриншоте почти нет текста. Пришли заметку сообщением или другой скриншот.",
        "en": "Almost no text in the screenshot. Send the note as a message or another screenshot.",
        "pl": "Prawie nie ma tekstu na zrzucie ekranu. Wyślij notatkę wiadomością albo inny zrzut.",
    },
    "bot.napishi_slovo_posle": {
        "ru": "Напиши слово после команды: /find кофе — найду карусели с ним в заголовке.",
        "en": "Write a word after the command: /find coffee — I'll find carousels with it in the title.",
        "pl": "Napisz słowo po poleceniu: /find kawa — znajdę karuzele z nim w tytule.",
    },
    "bot.napishi_tekst_posle": {
        "ru": "Напиши текст после команды или ответь на сообщение: /share Пять книг о том, как начать — дам ссылку, которая сразу открывает выбор темы.",
        "en": "Write text after the command or reply to a message: /share Five books about starting — and I'll make a share link.",
        "pl": "Napisz tekst po poleceniu albo odpowiedz na wiadomość: /share Pięć książek o tym, jak zacząć — a zrobię link do udostępnienia.",
    },
    "bot.ne_nashl_raskladku": {
        "ru": "Не нашёл раскладку этой карусели — собери её заново.",
        "en": "Couldn't find this carousel's layout — build it again.",
        "pl": "Nie znalazłem układu tej karuzeli — zbuduj ją ponownie.",
    },
    "bot.ne_poluchilos_pererisovat": {
        "ru": "Не получилось перерисовать карточку — попробуй ещё раз.",
        "en": "Couldn't redraw the card — try again.",
        "pl": "Nie udało się przerysować karty — spróbuj jeszcze raz.",
    },
    "bot.ne_poluchilos_peresobrat": {
        "ru": "Не получилось пересобрать, пришли видео заново.",
        "en": "Couldn't rebuild, send the video again.",
        "pl": "Nie udało się złożyć ponownie, wyślij wideo jeszcze raz.",
    },
    "bot.ne_poluchilos_prochitat": {
        "ru": "Не получилось прочитать текст со скриншота. Пришли заметку сообщением или картинку побольше.",
        "en": "Couldn't read text from the screenshot. Send the note as a message or a bigger picture.",
        "pl": "Nie udało się odczytać tekstu ze zrzutu ekranu. Wyślij notatkę wiadomością albo większy obrazek.",
    },
    "bot.ne_poluchilos_prochitat2": {
        "ru": "Не получилось прочитать текст с картинки. Пришли заметку сообщением.",
        "en": "Couldn't read text from the picture. Send the note as a message.",
        "pl": "Nie udało się odczytać tekstu z obrazka. Wyślij notatkę wiadomością.",
    },
    "bot.ne_ponyal_datu": {
        "ru": "Не понял дату. Формат: 31.12.2026",
        "en": "Didn't understand the date. Format: 31.12.2026",
        "pl": "Nie zrozumiałem daty. Format: 31.12.2026",
    },
    "bot.ne_ponyal_deystvie": {
        "ru": "Не понял действие, открой /admin заново",
        "en": "Didn't understand the action, open /admin again",
        "pl": "Nie zrozumiałem akcji, otwórz /admin ponownie",
    },
    "bot.ne_smog_narezat": {
        "ru": "Не смог нарезать видео. Пришли другой ролик.",
        "en": "Couldn't slice the video. Send another clip.",
        "pl": "Nie udało się pociąć wideo. Wyślij inny klip.",
    },
    "bot.ne_smog_skachat": {
        "ru": "Не смог скачать файл, попробуй ещё раз.",
        "en": "Couldn't download the file, try again.",
        "pl": "Nie udało się pobrać pliku, spróbuj jeszcze raz.",
    },
    "bot.ne_smog_sobrat": {
        "ru": "Не смог собрать кружок: файл не читается. Пришли другой.",
        "en": "Couldn't build the video note: file unreadable. Send another one.",
        "pl": "Nie udało się złożyć wiadomości wideo: plik nieczytelny. Wyślij inny.",
    },
    "bot.ne_uspel_obrabotat": {
        "ru": "Не успел обработать видео за отведённое время. Пришли покороче.",
        "en": "Didn't process the video in time. Send a shorter one.",
        "pl": "Nie zdążyłem przetworzyć wideo w czasie. Wyślij krótsze.",
    },
    "bot.ne_uspel_sobrat": {
        "ru": "Не успел собрать за отведённое время. Попробуй ещё раз.",
        "en": "Didn't finish building in time. Try again.",
        "pl": "Nie zdążyłem złożyć w czasie. Spróbuj jeszcze raz.",
    },
    "bot.neizvestnyy_format": {
        "ru": "Неизвестный формат.",
        "en": "Unknown format.",
        "pl": "Nieznany format.",
    },
    "bot.neizvestnyy_preset": {
        "ru": "Неизвестный пресет.",
        "en": "Unknown preset.",
        "pl": "Nieznane ustawienie.",
    },
    "bot.neizvestnyy_rezhim": {
        "ru": "Неизвестный режим.",
        "en": "Unknown mode.",
        "pl": "Nieznany tryb.",
    },
    "bot.net_dostupa": {
        "ru": "Нет доступа.",
        "en": "No access.",
        "pl": "Brak dostępu.",
    },
    "bot.net_karuseli_dlya": {
        "ru": "Нет карусели для правки",
        "en": "No carousel to edit",
        "pl": "Brak karuzeli do edycji",
    },
    "bot.nuzhna_kartinka_png": {
        "ru": "Нужна картинка: PNG, JPG или WEBP.",
        "en": "Need a picture: PNG, JPG or WEBP.",
        "pl": "Potrzebny obrazek: PNG, JPG lub WEBP.",
    },
    "bot.ochered_zanyata_nazhmi": {
        "ru": "Очередь занята — нажми рамку через минуту.",
        "en": "Queue is busy — tap the frame in a minute.",
        "pl": "Kolejka zajęta — naciśnij ramkę za minutę.",
    },
    "bot.ostanavlivayu_posle_tekuschego": {
        "ru": "Останавливаю после текущего сообщения",
        "en": "Stopping after the current message",
        "pl": "Zatrzymuję po bieżącej wiadomości",
    },
    "bot.otmeneno": {
        "ru": "Отменено.",
        "en": "Cancelled.",
        "pl": "Anulowano.",
    },
    "bot.otmeneno2": {
        "ru": "Отменено",
        "en": "Cancelled",
        "pl": "Anulowano",
    },
    "bot.otmenil": {
        "ru": "Отменил.",
        "en": "Cancelled.",
        "pl": "Anulowałem.",
    },
    "bot.otpravlyayu": {
        "ru": "Отправляю",
        "en": "Sending",
        "pl": "Wysyłam",
    },
    "bot.otvet_komandoy_report": {
        "ru": "Ответь командой /report на карточку карусели.",
        "en": "Reply with the /report command to a carousel card.",
        "pl": "Odpowiedz poleceniem /report na kartę karuzeli.",
    },
    "bot.peresborka_ne_ulozhilas": {
        "ru": "Пересборка не уложилась в лимит времени. Попробуй ещё.",
        "en": "Rebuild didn't fit the time limit. Try again.",
        "pl": "Ponowne złożenie nie zmieściło się w limicie czasu. Spróbuj jeszcze raz.",
    },
    "bot.peresobirayu": {
        "ru": "Пересобираю…",
        "en": "Rebuilding…",
        "pl": "Składam ponownie…",
    },
    "bot.platzh_prishl_no": {
        "ru": "Платёж пришёл, но счёт не распознан — напиши в поддержку.",
        "en": "Payment arrived but the receipt is unrecognized — contact support.",
        "pl": "Płatność dotarła, ale potwierdzenie nie jest rozpoznane — napisz do wsparcia.",
    },
    "bot.poslednie_karuseli_pereslat": {
        "ru": "Последние карусели. 📤 — переслать заново, 🗜 ZIP — файлы для загрузки в Threads/Insta.\nХраню 20 штук, старые уходят сами.",
        "en": "Recent carousels. 📤 — resend, 🗜 ZIP — files for Threads/Instagram upload.\n\nStored for a week, then erased.",
        "pl": "Ostatnie karuzele. 📤 — wyślij ponownie, 🗜 ZIP — pliki do wrzucenia w Threads/Instagram.\n\nPrzechowywane tydzień, potem wymazywane.",
    },
    "bot.prinimayu_tekst_faylom": {
        "ru": "Принимаю текст файлом в .txt, .md, .srt или .vtt — пришли такой файл или просто вставь заметку сообщением.",
        "en": "I accept text as a .txt, .md, .srt or .vtt file — send one or just paste the note.",
        "pl": "Przyjmuję tekst plikiem .txt, .md, .srt lub .vtt — wyślij taki plik albo po prostu wklej notatkę.",
    },
    "bot.prishli_cvet_v": {
        "ru": "Пришли цвет в HEX, например #FF4A2E или FF4A2E.\nПроверю, на каких шаблонах он читается, и поставлю туда.",
        "en": "Send a color in HEX, e.g. #FF4A2E or FF4A2E.\nI'll check which templates it reads well on and reply.",
        "pl": "Wyślij kolor w HEX, np. #FF4A2E lub FF4A2E.\nSprawdzę, na których szablonach się czyta, i odpowiem.",
    },
    "bot.prishli_logotip_kartinkoy": {
        "ru": "Пришли логотип картинкой или файлом PNG (до 5 МБ).\nОн встанет в правый нижний угол финальной карточки.",
        "en": "Send the logo as a picture or PNG file (up to 5 MB).\nIt will sit in the bottom-right corner of the final card.",
        "pl": "Wyślij logo obrazkiem albo plikiem PNG (do 5 MB).\nStanie w prawym dolnym rogu ostatniej karty.",
    },
    "bot.prishli_novuyu_zametku": {
        "ru": "Пришли новую заметку, ссылку или голосовое — соберу следующую карусель.",
        "en": "Send a new note, link or voice message — I'll build the next carousel.",
        "pl": "Wyślij nową notatkę, link albo wiadomość głosową — zbuduję następną karuzelę.",
    },
    "bot.prishli_svoy_zagolovok": {
        "ru": "Пришли свой заголовок одной строкой — до 80 символов. Длиннее обрежу с многоточием.",
        "en": "Send your own title in one line — up to 80 characters. Longer gets trimmed with an ellipsis.",
        "pl": "Wyślij własny tytuł jedną linią — do 80 znaków. Dłuższy przytnę z wielokropkiem.",
    },
    "bot.prishli_tekst_karusel": {
        "ru": "Пришли текст (карусель) или видео (кружок) — или выбери в меню.",
        "en": "Send text (carousel) or video (video note) — or pick from the menu.",
        "pl": "Wyślij tekst (karuzela) albo wideo (wiadomość wideo) — lub wybierz z menu.",
    },
    "bot.prishli_tekst_rassylki": {
        "ru": "📣 Пришли текст рассылки — сначала покажу превью тебе. /cancel отменяет.",
        "en": "📣 Send the broadcast text — I'll show you a preview first. /cancel cancels.",
        "pl": "📣 Wyślij tekst rozesłania — najpierw pokażę ci podgląd. /cancel anuluje.",
    },
    "bot.prishli_tekst_zametku": {
        "ru": "Пришли текст: заметку, пост, расшифровку голосового — или ссылку на статью.\n\nОт 40 символов. Я достану заголовок и разложу суть на 5–7 карточек, а из короткой заметки сделаю одну карточку-цитату.",
        "en": "Send text: a note, post, voice transcript — or a link to an article.\n\nFrom 40 characters; shorter works too, as a single quote card.",
        "pl": "Wyślij tekst: notatkę, post, transkrypcję wiadomości głosowej — albo link do artykułu.\n\nOd 40 znaków; krótszy też zadziała, jako pojedyncza karta cytatu.",
    },
    "bot.prishli_video_ili": {
        "ru": "Пришли видео или кружок до 60 секунд.\n\nРаспознаю речь, наложу крупные субтитры (караоке-подсветка) и рамку.",
        "en": "Send a video or video note up to 60 seconds.\n\nI'll recognize speech, overlay big karaoke-style subtitles and return a circle.",
        "pl": "Wyślij wideo lub wiadomość wideo do 60 sekund.\n\nRozpoznam mowę, nałożę duże napisy w stylu karaoke i zwrócę kółeczko.",
    },
    "bot.priyatnoy_raboty": {
        "ru": "Приятной работы!",
        "en": "Enjoy your work!",
        "pl": "Przyjemnej pracy!",
    },
    "bot.pustoy_tekst_prishli": {
        "ru": "Пустой текст — пришли саму рассылку.",
        "en": "Empty text — send the actual broadcast.",
        "pl": "Pusty tekst — wyślij właściwe rozesłanie.",
    },
    "bot.pustoy_tekst_prishli2": {
        "ru": "Пустой текст — пришли, что написать на карточке.",
        "en": "Empty text — send what to write on the card.",
        "pl": "Pusty tekst — wyślij, co napisać na karcie.",
    },
    "bot.pustoy_zagolovok_prishli": {
        "ru": "Пустой заголовок. Пришли текст или выбери вариант кнопкой.",
        "en": "Empty title. Send text or pick a variant with a button.",
        "pl": "Pusty tytuł. Wyślij tekst albo wybierz wariant przyciskiem.",
    },
    "bot.pustoy_zagolovok_prishli2": {
        "ru": "Пустой заголовок — пришли текст.",
        "en": "Empty title — send text.",
        "pl": "Pusty tytuł — wyślij tekst.",
    },
    "bot.ramku_mozhno_pomenyat": {
        "ru": "Рамку можно поменять:",
        "en": "The frame can be changed:",
        "pl": "Ramkę można zmienić:",
    },
    "bot.raspoznayu_rech": {
        "ru": "🎧 Распознаю речь…",
        "en": "🎧 Recognizing speech…",
        "pl": "🎧 Rozpoznaję mowę…",
    },
    "bot.rech_ne_rasslyshal": {
        "ru": "Речь не расслышал. Пришли голосовое ближе к микрофону или просто текстом.",
        "en": "Couldn't make out the speech. Send a voice message closer to the mic or just text.",
        "pl": "Nie dosłyszałem mowy. Wyślij wiadomość głosową bliżej mikrofonu albo po prostu tekst.",
    },
    "bot.scht_v_chate": {
        "ru": "Счёт в чате выше.",
        "en": "Count in the chat is higher.",
        "pl": "Licznik w czacie jest wyższy.",
    },
    "bot.seychas_sobirayu_tvoyu": {
        "ru": "Сейчас собираю твою же карусель — дождись и нажми шаблон снова.",
        "en": "I'm currently building your carousel — wait and tap the template again.",
        "pl": "Właśnie składam twoją karuzelę — poczekaj i naciśnij szablon ponownie.",
    },
    "bot.skachivayu_i_slushayu": {
        "ru": "⏳ Скачиваю и слушаю голосовое…",
        "en": "⏳ Downloading and listening to the voice message…",
        "pl": "⏳ Pobieram i słucham wiadomości głosowej…",
    },
    "bot.skachivayu_video": {
        "ru": "⏳ Скачиваю видео…",
        "en": "⏳ Downloading video…",
        "pl": "⏳ Pobieram wideo…",
    },
    "bot.snachala_vyberi_shablon": {
        "ru": "Сначала выбери шаблон",
        "en": "Pick a template first",
        "pl": "Najpierw wybierz szablon",
    },
    "bot.sobirayu_csv": {
        "ru": "Собираю CSV",
        "en": "Building CSV",
        "pl": "Składam CSV",
    },
    "bot.sobirayu_kartochki": {
        "ru": "Собираю карточки…",
        "en": "Building cards…",
        "pl": "Składam karty…",
    },
    "bot.ssylka_na_vitrinu": {
        "ru": "Ссылка на витрину протухла или битая — живут они 30 дней. Свежая подборка: /showcase",
        "en": "Showcase link expired or broken — they live 30 days. Fresh selection: /showcase",
        "pl": "Link do witryny wygasł albo jest zepsuty — żyją 30 dni. Świeży wybór: /showcase",
    },
    "bot.stil_subtitrov_dlya": {
        "ru": "Стиль субтитров для твоих кружков:",
        "en": "Subtitle style for your video notes:",
        "pl": "Styl napisów dla twoich wiadomości wideo:",
    },
    "bot.takoy_cvet_slivaetsya": {
        "ru": "Такой цвет сливается с фоном на всех шаблонах — карточки будут нечитаемы. Выбери посветлее или потемнее.",
        "en": "This color blends into the background on every template — cards would be unreadable. Pick a lighter one.",
        "pl": "Ten kolor zlewa się z tłem na wszystkich szablonach — karty byłyby nieczytelne. Wybierz jaśniejszy.",
    },
    "bot.takoy_kartochki_v": {
        "ru": "Такой карточки в этой карусели нет.",
        "en": "No such card in this carousel.",
        "pl": "Nie ma takiej karty w tej karuzeli.",
    },
    "bot.tekst_dlya_ssylki": {
        "ru": "Текст для ссылки длинный: Telegram пропускает в неё не больше 64 символов — это примерно 45 латинских или 22 кириллических. Такое лучше прислать сообщением, карусель соберётся сразу.",
        "en": "Text too long for a link: Telegram allows no more than 64 characters — that's about 4-5 words.",
        "pl": "Tekst za długi do linku: Telegram przepuszcza nie więcej niż 64 znaki — to około 4-5 słów.",
    },
    "bot.tekst_poteryalsya_prishli": {
        "ru": "Текст потерялся. Пришли его ещё раз.",
        "en": "Text got lost. Send it again.",
        "pl": "Tekst się zgubił. Wyślij go jeszcze raz.",
    },
    "bot.trial_uzhe_byl": {
        "ru": "Триал уже был использован.",
        "en": "Trial has already been used.",
        "pl": "Trial został już wykorzystany.",
    },
    "bot.tvoy_kruzhok_esch": {
        "ru": "Твой кружок ещё собирается — дождись его.",
        "en": "Your video note is still building — wait for it.",
        "pl": "Twoja wiadomość wideo jeszcze się składa — poczekaj na nią.",
    },
    "bot.ubral_cvet_i": {
        "ru": "Убрал цвет и логотип",
        "en": "Removed color and logo",
        "pl": "Usunąłem kolor i logo",
    },
    "bot.udaleno": {
        "ru": "Удалено",
        "en": "Deleted",
        "pl": "Usunięte",
    },
    "bot.v_albome_net": {
        "ru": "В альбоме нет ни подписи, ни читаемого текста. Пришли текст заметки сообщением — соберу карусель из него.",
        "en": "No caption and no readable text in the album. Send the note text as a message — I'll build the carousel.",
        "pl": "W albumie nie ma ani podpisu, ani czytelnego tekstu. Wyślij tekst notatki wiadomością — zbuduję karuzelę.",
    },
    "bot.v_fayle_ne": {
        "ru": "В файле не нашёл текста. Пришли заметку сообщением.",
        "en": "Found no text in the file. Send the note as a message.",
        "pl": "Nie znalazłem tekstu w pliku. Wyślij notatkę wiadomością.",
    },
    "bot.v_ssylke_net": {
        "ru": "В ссылке нет читаемого текста — Telegram пропускает в неё не больше 64 символов. Пришли заметку сообщением или файлом .txt/.srt.",
        "en": "No readable text in the link — Telegram allows no more than 64 characters in it. Send the note as a message or a .txt/.srt file.",
        "pl": "Brak czytelnego tekstu w linku — Telegram przepuszcza w nim nie więcej niż 64 znaki. Wyślij notatkę wiadomością albo plikiem .txt/.srt.",
    },
    "bot.video_uzhe_ne": {
        "ru": "Видео уже не актуально — пришли его снова.",
        "en": "Video is no longer relevant — send it again.",
        "pl": "Wideo nie jest już aktualne — wyślij je ponownie.",
    },
    "bot.video_uzhe_ne2": {
        "ru": "Видео уже не в памяти — пришли его заново.",
        "en": "Video is no longer in memory — send it again.",
        "pl": "Wideo nie jest już w pamięci — wyślij je ponownie.",
    },
    "bot.vitrina_poka_pusta": {
        "ru": "Витрина пока пуста: собери карусель и нажми «📢 В витрину» — твоя станет первой.",
        "en": "Showcase is empty so far: build a carousel and tap «📢 To showcase» — yours will be first.",
        "pl": "Witryna póki co pusta: zbuduj karuzelę i naciśnij «📢 Do witryny» — twoja będzie pierwsza.",
    },
    "bot.vozvrat_otpravlen": {
        "ru": "Возврат отправлен.",
        "en": "Refund sent.",
        "pl": "Zwrot wysłany.",
    },
    "bot.vyberi_zagolovok": {
        "ru": "Выбери заголовок",
        "en": "Pick a title",
        "pl": "Wybierz tytuł",
    },
    "bot.zagolovok_dlinnee_80": {
        "ru": "Заголовок длиннее 80 символов — обрезал и поставил многоточие.",
        "en": "Title over 80 characters — trimmed with an ellipsis.",
        "pl": "Tytuł dłuższy niż 80 znaków — przycięty z wielokropkiem.",
    },
    "bot.zagolovok_dlinnee_802": {
        "ru": "Заголовок длиннее 80 символов — обрезал с многоточием.",
        "en": "Title over 80 characters — trimmed with an ellipsis.",
        "pl": "Tytuł dłuższy niż 80 znaków — przycięty z wielokropkiem.",
    },
    "bot.zhaloba_otklonena": {
        "ru": "Жалоба отклонена.",
        "en": "Report rejected.",
        "pl": "Zgłoszenie odrzucone.",
    },
    "bot.zhaloba_prinyata_moderator": {
        "ru": "Жалоба принята — модератор посмотрит. Спасибо.",
        "en": "Report accepted — a moderator will look. Thanks.",
        "pl": "Zgłoszenie przyjęte — moderator zobaczy. Dzięki.",
    },
    "bot.zhdu_kartinku_ili": {
        "ru": "Жду картинку или PNG-файл, а не текст. /cancel — отмена.",
        "en": "Waiting for a picture or PNG file, not text. /cancel — cancel.",
        "pl": "Czekam na obrazek albo plik PNG, nie tekst. /cancel — anuluj.",
    },
    "bot.zvuk_tvoih_kruzhkov": {
        "ru": "Звук твоих кружков:",
        "en": "Sound of your video notes:",
        "pl": "Dźwięk twoich wiadomości wideo:",
    },
    "bot.kartochka_peredelana_ostalnye": {
        "ru": "Карточка {position} переделана, остальные не тронуты.",
        "en": "Card {position} redone, the rest untouched.",
        "pl": "Karta {position} przerobiona, reszta nietknięta.",
    },
    "bot.prishli_novyy_tekst": {
        "ru": "Пришли новый текст для карточки {text}. Остальные не трону.",
        "en": "Send the new text for card {text}. I won't touch the rest.",
        "pl": "Wyślij nowy tekst dla karty {text}. Reszty nie tknę.",
    },
    "bot.kakuyu_kartochku_peredelat": {
        "ru": "Какую карточку переделать? Пришли номер от 1 до {total}.",
        "en": "Which card to redo? Send a number from 1 to {total}.",
        "pl": "Którą kartę przerobić? Wyślij numer od 1 do {total}.",
    },
    "bot.video_s_dolshe": {
        "ru": "Видео {exc.duration} с — дольше лимита {exc.limit} с.",
        "en": "Video is {exc.duration}s — over the {exc.limit}s limit.",
        "pl": "Wideo ma {exc.duration} s — dłużej niż limit {exc.limit} s.",
    },
    "bot.raspoznavanie_rechi_ne": {
        "ru": "Распознавание речи не подключено на сервере: {exc}\nКружок без субтитров не делаю — в этом весь смысл.",
        "en": "Speech recognition is not enabled on the server: {exc}\nI don't make notes without subtitles — send text instead.",
        "pl": "Rozpoznawanie mowy nie jest włączone na serwerze: {exc}\nNie robię kółeczek bez napisów — wyślij tekst.",
    },
    "bot.video_bolshe_mb": {
        "ru": "Видео больше {app.settings.max_upload_mb} МБ — не скачаю. Обрежь до минуты.",
        "en": "Video over {app.settings.max_upload_mb} MB — won't download. Trim to a minute.",
        "pl": "Wideo większe niż {app.settings.max_upload_mb} MB — nie pobiorę. Przytnij do minuty.",
    },
    "bot.zvuk_kruzhkov_primenitsya": {
        "ru": "Звук кружков: {sound_label}. Применится к следующим.",
        "en": "Video note sound: {sound_label}. Applies to the next ones.",
        "pl": "Dźwięk kółeczek: {sound_label}. Zastosuje się do następnych.",
    },
    "bot.ne_hvatilo_materiala": {
        "ru": "Не хватило материала: {exc.reason}. Пришли заметку подробнее.",
        "en": "Not enough material: {exc.reason}. Send a more detailed note.",
        "pl": "Za mało materiału: {exc.reason}. Wyślij obszerniejszą notatkę.",
    },
    "bot.nashl_po_pereslat": {
        "ru": "Нашёл по «{query}»: 📤 — переслать, 🗑 — удалить.",
        "en": "Found by «{query}»: 📤 — resend, 🗑 — delete.",
        "pl": "Znalezione po «{query}»: 📤 — wyślij ponownie, 🗑 — usuń.",
    },
    "bot.raspoznavanie_rechi_ne2": {
        "ru": "Распознавание речи не подключено на сервере: {exc}\nПришли заметку текстом — карусель соберу из него.",
        "en": "Speech recognition is not enabled on the server: {exc}\nSend the note as text — I'll build a carousel.",
        "pl": "Rozpoznawanie mowy nie jest włączone na serwerze: {exc}\nWyślij notatkę tekstem — zbuduję karuzelę.",
    },
    "bot.fayl_bolshe_mb": {
        "ru": "Файл больше {app.settings.max_upload_mb} МБ — такое не беру. Запиши короткую заметку или пришли текстом.",
        "en": "File is over {app.settings.max_upload_mb} MB — can't take that. Write a short note as a message.",
        "pl": "Plik jest większy niż {app.settings.max_upload_mb} MB — nie przyjmę. Napisz krótką notatkę wiadomością.",
    },
    "bot.fayl_bolshe_mb2": {
        "ru": "Файл больше {app.settings.max_upload_mb} МБ — такое не беру. Пришли заметку текстом или коротким файлом.",
        "en": "File is over {app.settings.max_upload_mb} MB — can't take that. Send the note as text.",
        "pl": "Plik jest większy niż {app.settings.max_upload_mb} MB — nie przyjmę. Wyślij notatkę tekstem.",
    },
    "bot.fayl_bolshe_mb3": {
        "ru": "Файл больше {app.settings.max_upload_mb} МБ — такое не беру. Пришли скриншот поменьше.",
        "en": "File is over {app.settings.max_upload_mb} MB — can't take that. Send a smaller screenshot.",
        "pl": "Plik jest większy niż {app.settings.max_upload_mb} MB — nie przyjmę. Wyślij mniejszy zrzut ekranu.",
    },
    "bot.ssylku_ne_poluchilos": {
        "ru": "Ссылку не получилось прочитать: {exc}\n\nПришли текст заметки сообщением — соберу карусель из него.",
        "en": "Couldn't read the link: {exc}\n\nSend the note text as a message — I'll build the carousel.",
        "pl": "Nie udało się odczytać linku: {exc}\n\nWyślij tekst notatki wiadomością — zbuduję karuzelę.",
    },
    "bot.shablon_vybran_prishli": {
        "ru": "Шаблон «{theme_name}» выбран. Пришли текст — соберу такую же.",
        "en": "Template «{theme_name}» picked. Send text — I'll build one like it.",
        "pl": "Szablon «{theme_name}» wybrany. Wyślij tekst — zbuduję taką samą.",
    },
    "bot.gotovo_kruzhka_iz": {
        "ru": "✅ Готово: {total} кружка из одного видео, тайминги исходные.",
        "en": "✅ Done: {total} video notes from one video, original timings.",
        "pl": "✅ Gotowe: {total} wiadomości wideo z jednego wideo, oryginalne timingu.",
    },
    "bot.raspoznayu_rech_odin": {
        "ru": "🎧 Распознаю речь один раз — дальше рендер {total} кружков…",
        "en": "🎧 Recognizing speech once — then rendering {total} video notes…",
        "pl": "🎧 Rozpoznaję mowę raz — potem renderuję {total} wiadomości wideo…",
    },
    "bot.oplata_prinyata_pro": {
        "ru": "✅ Оплата принята: {payment.total_amount} ⭐.\nPRO на {days} дней до {until}. {receipt_line}",
        "en": "✅ Payment accepted: {payment.total_amount} ⭐.\nPRO for {days} days until {until}. {receipt_line}",
        "pl": "✅ Płatność przyjęta: {payment.total_amount} ⭐.\nPRO na {days} dni do {until}. {receipt_line}",
    },
    "bot.oplata_prinyata_paket": {
        "ru": "✅ Оплата принята: {payment.total_amount} ⭐.\nПакет зачислен: на балансе {balance} генераций. {receipt_line}",
        "en": "✅ Payment accepted: {payment.total_amount} ⭐.\nPack credited: balance is {balance} generations. {receipt_line}",
        "pl": "✅ Płatność przyjęta: {payment.total_amount} ⭐.\nPakiet zaksięgowany: na saldzie {balance} generowań. {receipt_line}",
    },
    "bot.trial_aktivirovan_pro": {
        "ru": "🎁 Триал активирован: PRO до {until}.\nБез лимита на карусели и кружки, без подписи на карточках.",
        "en": "🎁 Trial activated: PRO until {until}.\nNo limits on carousels and video notes, no watermark.",
        "pl": "🎁 Trial aktywowany: PRO do {until}.\nBez limitów na karuzele i kółeczka, bez podpisu.",
    },
    "bot.pro_vklyuchn_limit": {
        "ru": "PRO включён: лимит на генерации снят, подпись на карточках больше не ставится.\nДействует до {until}.",
        "en": "PRO enabled: generation limit removed, watermark no longer added to cards.\nExpires: {until}.",
        "pl": "PRO włączone: limit generowań zdjęty, podpis na kartach nie jest już stawiany.\nWygasa: {until}.",
    },
    "bot.kod_prinyat_pro": {
        "ru": "🎁 Код принят: PRO на {days} дней до {until}.\nЛимит на генерации снят, подпись на карточках больше не ставится.",
        "en": "🎁 Code accepted: PRO for {days} days until {until}.\nGeneration limit removed, no watermark on cards.",
        "pl": "🎁 Kod przyjęty: PRO na {days} dni do {until}.\nLimit generowań zdjęty, bez podpisu na kartach.",
    },
    "bot.prevyu_tak_uvidyat": {
        "ru": "👀 Превью — так увидят остальные. Получателей: {total}.\n\n{text}",
        "en": "👀 Preview — this is what others will see. Recipients: {total}.\n\n{text}",
        "pl": "👀 Podgląd — tak zobaczą inni. Odbiorców: {total}.\n\n{text}",
    },
    "bot.prishli_datu_do": {
        "ru": "📅 Пришли дату, до которой дать PRO для {target}, например 31.12.2026.",
        "en": "📅 Send the date until which to grant PRO for {target}, e.g. 31.12.2026.",
        "pl": "📅 Wyślij datę, do której dać PRO dla {target}, np. 31.12.2026.",
    },
    "bot.prishli_tekst_dlya": {
        "ru": "✉️ Пришли текст для {target} — отправлю как есть. /cancel отменяет.",
        "en": "✉️ Send the text for {target} — I'll send it as is. /cancel cancels.",
        "pl": "✉️ Wyślij tekst dla {target} — wyślę jak jest. /cancel anuluje.",
    },
    "bot.spasibo_chto_prishl": {
        "ru": "🎁 Спасибо, что пришёл по ссылке: PRO на {days} дней до {until}.",
        "en": "🎁 Thanks for coming via the link: PRO for {days} days until {until}.",
        "pl": "🎁 Dzięki, że przyszedłeś z linku: PRO na {days} dni do {until}.",
    },
    "bot.iz_vitriny_soberu": {
        "ru": "Из витрины: «{item.title}». Соберу такую же — /showcase, кнопка под альбомом.",
        "en": "From the showcase: «{item.title}». I'll build one like it — /showcase, button under the album.",
        "pl": "Z witryny: «{item.title}». Zbuduję taką samą — /showcase, przycisk pod albumem.",
    },
    "bot.narezayu_na_kruzhka": {
        "ru": "⏳ Нарезаю на {total} кружка. Скачиваю видео…",
        "en": "⏳ Slicing into {total} video notes. Downloading video…",
        "pl": "⏳ Tnę na {total} wiadomości wideo. Pobieram wideo…",
    },
    "bot.ne_dostavleno": {
        "ru": "Не доставлено: {exc.message}",
        "en": "Not delivered: {exc.message}",
        "pl": "Nie dostarczono: {exc.message}",
    },
    "bot.ne_poluchilos_prishli": {
        "ru": "Не получилось: {exc}. Пришли другую картинку.",
        "en": "Didn't work: {exc}. Send another picture.",
        "pl": "Nie udało się: {exc}. Wyślij inny obrazek.",
    },
    "bot.nuzhen_nomer_ot": {
        "ru": "Нужен номер от 1 до {total}.",
        "en": "Need a number from 1 to {total}.",
        "pl": "Potrzebny numer od 1 do {total}.",
    },
    "bot.otpravleno": {
        "ru": "✉️ Отправлено {target}.",
        "en": "✉️ Sent to {target}.",
        "pl": "✉️ Wysłano do {target}.",
    },
    "bot.po_nichego_ne": {
        "ru": "По «{query}» ничего не нашёл. /history покажет всё.",
        "en": "Found nothing for «{query}». /history shows everything.",
        "pl": "Nic nie znalazłem po «{query}». /history pokazuje wszystko.",
    },
    "bot.slishkom_chasto_podozhdi": {
        "ru": "Слишком часто. Подожди {wait} с.",
        "en": "Too often. Wait {wait}s.",
        "pl": "Za często. Poczekaj {wait} s.",
    },
    "bot.slishkom_chasto_podozhdi2": {
        "ru": "Слишком часто: подожди {wait} с и пришли видео снова.",
        "en": "Too often: wait {wait}s and send the video again.",
        "pl": "Za często: poczekaj {wait} s i wyślij wideo ponownie.",
    },
    "bot.ssylka_otkryvaet_bota": {
        "ru": "Ссылка: {link}\nОткрывает бота с готовым текстом.",
        "en": "Link: {link}\nOpens the bot with ready text.",
        "pl": "Link: {link}\nOtwiera bota z gotowym tekstem.",
    },
    "bot.telegram_otklonil_vozvrat": {
        "ru": "Telegram отклонил возврат: {exc}",
        "en": "Telegram rejected the refund: {exc}",
        "pl": "Telegram odrzucił zwrot: {exc}",
    },
    "bot.gotovo_fraz_subtitrov": {
        "ru": "Готово: {phrases} фраз субтитров. Подпись {app.handle} — в кадре.",
        "en": "Done: {phrases} subtitle phrases. Watermark {app.handle} — in frame.",
        "pl": "Gotowe: {phrases} fraz napisów. Podpis {app.handle} — w kadrze.",
    },
    "bot.ochered_na_kruzhki": {
        "ru": "Очередь на кружки занята — попробуй через минуту.{hint}",
        "en": "Video note queue is busy — try in a minute.{hint}",
        "pl": "Kolejka kółeczek zajęta — spróbuj za minutę.{hint}",
    },
    "bot.slishkom_dlinnoe_video": {
        "ru": "Слишком длинное видео: {media.duration} с. Нужно до {limit_seconds} секунд — или нарежь сам.",
        "en": "Video too long: {media.duration}s. Needs to be under {limit_seconds} seconds — trim it or send a shorter one.",
        "pl": "Wideo za długie: {media.duration} s. Musi być do {limit_seconds} sekund — przytnij albo wyślij krótsze.",
    },
    "bot.video_s_dlinnee": {
        "ru": "Видео {media.duration} с — длиннее минуты. Могу нарезать на {parts} кружка с исходными таймингами; лимит спишется за каждый.",
        "en": "Video is {media.duration}s — over a minute. I can slice it into {parts} video notes with original timings.",
        "pl": "Wideo ma {media.duration} s — dłużej niż minutę. Mogę pociąć na {parts} kółeczek z oryginalnymi timingami.",
    },
    "bot.stil_subtitrov_primenitsya": {
        "ru": "Стиль субтитров: {style_label}. Применится к следующим кружкам.",
        "en": "Subtitle style: {style_label}. Applies to the next video notes.",
        "pl": "Styl napisów: {style_label}. Zastosuje się do następnych kółeczek.",
    },
    "bot.video_sobirayu": {
        "ru": "Собираю видео из карточек…",
        "en": "Building the video from your cards…",
        "pl": "Składam wideo z kart…",
    },
    "bot.video_gotovo": {
        "ru": "Видео-карусель: {cards} слайдов, {seconds} с. Озвучка — в следующих версиях.",
        "en": "Video carousel: {cards} slides, {seconds}s. Voiceover coming in a future version.",
        "pl": "Wideo-karuzela: {cards} slajdów, {seconds} s. Lektor w następnych wersjach.",
    },
    "bot.video_net_dannyh": {
        "ru": "Не нашёл файлы этой карусели — собери её заново, и видео получится.",
        "en": "Can't find this carousel's files — rebuild it and the video will work.",
        "pl": "Nie znajduję plików tej karuzeli — zbuduj ją od nowa i wideo się uda.",
    },
    "bot.video_ne_sobral": {
        "ru": "Не собралось видео — попробуй ещё раз чуть позже.",
        "en": "Video build failed — try again in a bit.",
        "pl": "Wideo się nie złożyło — spróbuj ponownie za chwilę.",
    },
    "bot.gotovo_kartochek_shablon": {
        "ru": "Готово: {cards} карточек {size_text}, шаблон «{theme_name}».\n{quota_line}\n\nВ инлайне: @{app.settings.bot_username} в любом чате отдаст эту карусель.\nЗабрать позже — /history.",
        "en": "Done: {cards} cards {size_text}, template «{theme_name}».\n{quota_line}\n\nInline: @{app.settings.bot_username}",
        "pl": "Gotowe: {cards} kart {size_text}, szablon «{theme_name}».\n{quota_line}\n\nInline: @{app.settings.bot_username}",
    },
    "bot.format": {
        "ru": "Формат {label}: {size_text}",
        "en": "Format {label}: {size_text}",
        "pl": "Format {label}: {size_text}",
    },
    "bot.rasslyshal_simvolov": {
        "ru": "Расслышал: {chars} символов.",
        "en": "Heard: {chars} characters.",
        "pl": "Dosłyszałem: {chars} znaków.",
    },
    "bot.golosovoe_dlinnoe_s": {
        "ru": "Голосовое длинное: {duration} с. Нужно до {limit_seconds} секунд — иначе заметка не влезет в одну карусель.",
        "en": "Voice message too long: {duration}s. Needs to be under {limit_seconds} seconds — otherwise I can't hear it all.",
        "pl": "Wiadomość głosowa za długa: {duration} s. Musi być do {limit_seconds} sekund — inaczej nie dosłyszę.",
    },
    "bot.iz_fayla_dostal": {
        "ru": "Из файла достал {words} слов.",
        "en": "Got {words} words from the file.",
        "pl": "Wyciągnąłem {words} słów z pliku.",
    },
    "bot.so_skrinshota_prochital": {
        "ru": "Со скриншота прочитал {words} слов.",
        "en": "Read {words} words from the screenshot.",
        "pl": "Przeczytałem {words} słów ze zrzutu ekranu.",
    },
    "bot.so_skrinshota_prochital2": {
        "ru": "Со скриншота прочитал {words} слов.",
        "en": "Read {words} words from the screenshot.",
        "pl": "Przeczytałem {words} słów ze zrzutu ekranu.",
    },
    "bot.limit_ischerpan_na": {
        "ru": "Лимит исчерпан на {position}-м кружке — отправил {sent} из {total}.",
        "en": "Limit hit at video note {position} — sent {sent} of {total}.",
        "pl": "Limit wyczerpany na {position}. kółeczku — wysłałem {sent} z {total}.",
    },
    "bot.ochered_na_kruzhki2": {
        "ru": "Очередь на кружки занята — попробуй через минуту.{hint}",
        "en": "Video note queue is busy — try in a minute.{hint}",
        "pl": "Kolejka kółeczek zajęta — spróbuj za minutę.{hint}",
    },
    "bot.gotovo_chitaetsya_na": {
        "ru": "Готово: #{color[0]}{color[1]}{color[2]}.\nЧитается на {readable} из {total} шаблонов, там и будет; на остальных — родной цвет.",
        "en": "Done: #{color[0]}{color[1]}{color[2]}.\nReadable on {readable} of {total} templates — it'll be there; on others I keep the native accent.",
        "pl": "Gotowe: #{color[0]}{color[1]}{color[2]}.\nCzytelny na {readable} z {total} szablonów — tam będzie; na pozostałych zostawiam rodzimy akcent.",
    },
    "bot.pro_dlya_do": {
        "ru": "💎 PRO для {target} до {until}.",
        "en": "💎 PRO for {target} until {until}.",
        "pl": "💎 PRO dla {target} do {until}.",
    },
    "bot.shlyu_mozhno_ostanovit": {
        "ru": "📣 Шлю {total} — можно остановить кнопкой ниже.",
        "en": "📣 Sending to {total} — can be stopped with the button below.",
        "pl": "📣 Wysyłam do {total} — można zatrzymać przyciskiem poniżej.",
    },
    "bot.inlayn_v_lyubom": {
        "ru": "Инлайн: в любом чате набери <code>@{bot_username}</code> — и выбери свою карусель из последних. Ничего искать не нужно.",
        "en": "Inline: in any chat type <code>@{bot_username}</code> — and pick your carousel.",
        "pl": "Inline: w dowolnym czacie wpisz <code>@{bot_username}</code> — i wybierz swoją karuzelę.",
    },
    "bot.post_prochitan": {
        "ru": "Пост прочитан: {chars} символов. Дальше — как с обычным текстом.",
        "en": "Post read: {chars} characters. Continuing as with regular text.",
        "pl": "Post przeczytany: {chars} znaków. Dalej — jak ze zwykłym tekstem.",
    },
    "bot.statya_prochitana": {
        "ru": "Статья прочитана: {chars} символов. Дальше — как с обычным текстом.",
        "en": "Article read: {chars} characters. Continuing as with regular text.",
        "pl": "Artykuł przeczytany: {chars} znaków. Dalej — jak ze zwykłym tekstem.",
    },
    "bot.vozvrat_vypolnen": {
        "ru": "↩️ Возврат выполнен: {stars} ⭐ пользователю {user_id}.\n\n{screen_text}",
        "en": "↩️ Refund done: {stars} ⭐ to user {user_id}.\n\n{screen_text}",
        "pl": "↩️ Zwrot wykonany: {stars} ⭐ użytkownikowi {user_id}.\n\n{screen_text}",
    },
    "bot.vitrina_karuseli_ot": {
        "ru": "Витрина: {count} каруселей от авторов. Понравилась — жми кнопку, соберу твою на том же шаблоне.\n\nПоделиться витриной (ссылки живут 30 дней):\n{links}",
        "en": "Showcase: {count} carousels by authors. Liked one — hit the button, I'll build yours on the same template.\n\nShare the showcase (links live 30 days):\n{links}",
        "pl": "Witryna: {count} karuzeli od autorów. Podoba się — naciśnij przycisk, zbuduję twoją na tym samym szablonie.\n\nUdostępnij witrynę (linki żyją 30 dni):\n{links}",
    },

    "menu.team": {
        "ru": "👥 Команда",
        "en": "👥 Team",
        "pl": "👥 Zespół",
    },
    "team.ask_name": {
        "ru": "Пришли название команды — одним сообщением, до 64 символов.",
        "en": "Send the team name — one message, up to 64 characters.",
        "pl": "Wyślij nazwę zespołu — jedną wiadomością, do 64 znaków.",
    },
    "team.bad_name": {
        "ru": "Название не подошло: {exc}. Пришли другое.",
        "en": "The name did not fit: {exc}. Send another one.",
        "pl": "Nazwa nie pasuje: {exc}. Wyślij inną.",
    },
    "team.created": {
        "ru": "Команда «{name}» создана и уже активна. Пригласи участников ссылкой.",
        "en": "Team \"{name}\" is created and active. Invite members with the link.",
        "pl": "Zespół \"{name}\" utworzony i aktywny. Zaproś uczestników linkiem.",
    },
    "team.not_member": {
        "ru": "Вы не участник этой команды.",
        "en": "You are not a member of this team.",
        "pl": "Nie jesteś uczestnikiem tego zespołu.",
    },
    "team.no_active": {
        "ru": "Нет активной команды — выбери её на экране /team.",
        "en": "No active team — pick one on the /team screen.",
        "pl": "Brak aktywnego zespołu — wybierz go na ekranie /team.",
    },
    "team.invite_link": {
        "ru": (
            "Ссылка-приглашение в «{name}»:\n{link}\n\n"
            "Каждый, кто пройдёт по ней, станет участником. Если ссылка ушла не тем — "
            "пересоздай её (старая перестанет работать)."
        ),
        "en": (
            "Invite link to \"{name}\":\n{link}\n\n"
            "Everyone who follows it becomes a member. If it leaks — reset it."
        ),
        "pl": (
            "Link zaproszenia do \"{name}\":\n{link}\n\n"
            "Każdy, kto go użyje, zostanie uczestnikiem."
        ),
    },
    "team.owner_only": {
        "ru": "Это может делать только владелец команды.",
        "en": "Only the team owner can do this.",
        "pl": "Tylko właściciel zespołu może to zrobić.",
    },
    "team.limit_set": {
        "ru": "Лимит команды: {limit} в день.",
        "en": "Team limit: {limit} per day.",
        "pl": "Limit zespołu: {limit} dziennie.",
    },
    "team.left": {
        "ru": "Ты вышел из команды. Рабочее пространство — снова личное.",
        "en": "You left the team. Your workspace is personal again.",
        "pl": "Wyszedłeś z zespołu. Obszar roboczy znów jest osobisty.",
    },
    "team.invite_dead": {
        "ru": "Эта ссылка-приглашение больше не работает — попроси свежую.",
        "en": "This invite link no longer works — ask for a fresh one.",
        "pl": "Ten link zaproszenia już nie działa — poproś o nowy.",
    },
    "team.joined": {
        "ru": "Добро пожаловать в «{name}»! Команда уже активна: её бренд и лимит — твои.",
        "en": "Welcome to \"{name}\"! The team is active: its brand and limit are yours.",
        "pl": "Witamy w \"{name}\"! Zespół jest aktywny: jego marka i limit są twoje.",
    },
    "team.pro_paid": {
        "ru": (
            "Оплата принята: PRO команды «{name}» на {days} дн., "
            "действует до {until}. Спасибо!"
        ),
        "en": (
            "Payment accepted: team PRO for \"{name}\" for {days} days, "
            "active until {until}. Thank you!"
        ),
        "pl": (
            "Płatność przyjęta: PRO zespołu \"{name}\" na {days} dni, "
            "aktywne do {until}. Dziękujemy!"
        ),
    },
    "kit.ask_name": {
        "ru": "Пришли название кита — например, «Клиент А» или «Личный».",
        "en": "Send the kit name — e.g. \"Client A\" or \"Personal\".",
        "pl": "Wyślij nazwę zestawu — np. \"Klient A\" lub \"Osobisty\".",
    },
    "kit.created": {
        "ru": "Кит создан. Первый кит становится активным сам.",
        "en": "Kit created. The first kit becomes active automatically.",
        "pl": "Zestaw utworzony. Pierwszy zestaw staje się aktywny automatycznie.",
    },
    "kit.deleted": {
        "ru": "Кит «{name}» удалён.",
        "en": "Kit \"{name}\" deleted.",
        "pl": "Zestaw \"{name}\" usunięty.",
    },
    "kit.active_now": {
        "ru": "Активный кит: «{name}».",
        "en": "Active kit: \"{name}\".",
        "pl": "Aktywny zestaw: \"{name}\".",
    },
    "kit.not_found": {
        "ru": "Этот кит не найден или принадлежит не тебе.",
        "en": "This kit was not found or does not belong to you.",
        "pl": "Nie znaleziono zestawu lub nie należy do ciebie.",
    },
    "kit.locked": {
        "ru": "Ты в пространстве команды — её бренд редактирует владелец команды.",
        "en": "You are in a team workspace — its brand is edited by the team owner.",
        "pl": "Jesteś w obszarze zespołu — jego markę edytuje właściciel zespołu.",
    },
}


def normalize(code: str | None) -> str:
    """«en-US» → «en»; незнакомый язык → русский."""
    base = (code or "").strip().lower().replace("_", "-").split("-")[0]
    return base if base in LANGUAGES else DEFAULT_LANGUAGE


def detect(language_code: str | None) -> str:
    return normalize(language_code)


def t(lang: str, key: str, **values) -> str:
    variants = STRINGS[key]
    text = variants.get(lang) or variants[DEFAULT_LANGUAGE]
    return text.format(**values) if values else text


SCHEMA = """
CREATE TABLE IF NOT EXISTS user_lang (
    user_id INTEGER PRIMARY KEY,
    lang TEXT NOT NULL
);
"""


class Languages:
    """Выбор языка на пользователя; без записи — язык профиля Telegram."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        return open_db(self.path)

    def get(self, user_id: int) -> str | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT lang FROM user_lang WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row["lang"] if row else None

    def set(self, user_id: int, lang: str) -> str:
        chosen = normalize(lang)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO user_lang(user_id, lang) VALUES(?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET lang = excluded.lang",
                (user_id, chosen),
            )
        return chosen

    def forget(self, user_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM user_lang WHERE user_id = ?", (user_id,))

    def counts(self) -> dict[str, int]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT lang, COUNT(*) AS n FROM user_lang GROUP BY lang"
            ).fetchall()
        return {row["lang"]: row["n"] for row in rows}
