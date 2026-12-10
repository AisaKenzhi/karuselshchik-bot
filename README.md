# karuselshchik-bot

Репозиторий с Telegram-ботом **«Карусельщик»** (`@karuselshchik_bot`) — главным проектом — и двумя
вспомогательными папками из ранних работ.

## cardbot — «Карусельщик»

Бот собирает контент из сырого текста, голосового, ссылки на статью или пересланного поста:

- **карусель** — 5–7 карточек PNG, восемь шаблонов (минимализм, заметки, тёмный, неон,
  закат, брутал, терминал, пастель), форматы 4:5, 1:1 и 9:16; заголовок на выбор из трёх
  вариантов, перерисовка любой карточки, фирменный цвет и логотип;
- **кружок** (video note 1:1, до 60 с) — крупные субтитры с караоке-подсветкой слова, рамка,
  стиль и фоновая музыка на выбор; длинное видео нарезается на серию кружков;
- **история** — последние 20 каруселей: переслать заново или ZIP с PDF;
- **витрина** — публичная подборка каруселей авторов с чужими шаблонами в один тап;
- **языки** — русский, английский, польский: интерфейс следует за языком пользователя;
- **доступ** — 5 действий в сутки бесплатно по подписке на канал, PRO (200/сутки, без подписи)
  за звёзды Telegram, по коду, за приглашённого друга, триалом на 3 дня или пакетами генераций;
- **админ-панель** `/admin` — сводка, пользователи, деньги, система, выдача PRO и стирание данных.

| минимализм | заметки | тёмный | кружок |
|---|---|---|---|
| ![](cardbot/docs/carousel-minimal.png) | ![](cardbot/docs/carousel-notes.png) | ![](cardbot/docs/carousel-dark.png) | ![](cardbot/docs/circle.png) |

Быстрый старт:

```bash
cd cardbot
python3 -m venv .venv
.venv/bin/pip install -e ".[whisper]"
cp .env.example .env        # BOT_TOKEN от @BotFather, ADMIN_IDS, REQUIRED_CHANNEL
.venv/bin/python -m cardbot
```

Нужен `ffmpeg` в `PATH`. Весь разбор — команды, переменные `.env`, устройство модулей, проверки,
Docker и ограничения — в **[cardbot/README.md](cardbot/README.md)**, план работ — в
[cardbot/ROADMAP.md](cardbot/ROADMAP.md), план улучшений — в
[cardbot/IMPROVEMENTS.md](cardbot/IMPROVEMENTS.md).

Внутри `cardbot/`:

| Путь | Что там |
|---|---|
| `src/cardbot/` | код бота: хендлеры, рендер карточек и кружков, квоты, платежи, админка |
| `tests/` | pytest: юниты, рендер, квоты, бот-обвязка, slow ffmpeg/whisper |
| `docs/` | скриншоты README и подборка `docs/gallery/` |
| `assets/` | шрифты Inter и Caveat (OFL) |
| `Dockerfile`, `docker-compose.yml` | запуск в контейнере с healthcheck и томами |

Проверки:

```bash
cd cardbot
.venv/bin/ruff check src tests
.venv/bin/python -m pytest -q -rs
```

CI — `.github/workflows/tests.yml` (корень репозитория, `working-directory: cardbot`): линтер,
быстрые и slow-тесты, порог покрытия 80 % для `service.py`, `sources.py`, `quota.py`.

## Вспомогательные папки

- `preview/` — статический лендинг «WorthIt?» (калькулятор импульсивных покупок): `npm start`
  поднимает `python3 -m http.server` на порту 3000 из папки `preview/`. К боту не относится.
- `cartoon/` — исходники анимации пилота «Нано-поисковик чермета»: сцены, кадры, звук, скрипт
  сборки аниматика (`build_animatic.sh`, план — `PRODUCTION_NOTES.md`). К боту не относится.
