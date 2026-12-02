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
