# Как участвовать

## Окружение

```bash
cd cardbot
python3 -m venv .venv
.venv/bin/pip install -e ".[whisper,dev]"
cp .env.example .env        # BOT_TOKEN от @BotFather
.venv/bin/python -m cardbot
```

Для кружков нужен `ffmpeg` в `PATH`. Модель Whisper скачивается при первом распознавании
(≈30 секунд на 4 CPU) и кэшируется в `data/models`.

## Перед PR

```bash
.venv/bin/ruff check src tests
TESSDATA_PREFIX=~/.tessdata .venv/bin/python -m pytest -m fast -q -n 8 --dist load   # быстрые, ~23 секунд
TESSDATA_PREFIX=~/.tessdata .venv/bin/python -m pytest -q -n 8 --dist load           # всё, ~1.5 минуты
```

Маркеры: `fast` ставится автоматически всем тестам, `slow` — осознанно тяжёлые (деплой-песочница),
`bench` — замеры железа/модели whisper, в пер-commit прогон не входят. Локально OCR-тестам нужен
`TESSDATA_PREFIX=~/.tessdata` (русские данные tesseract), иначе ложные падения.

CI гоняет то же самое плюс `scripts/check_coverage.py` — гейт покрытия по модулям
payments/referral/library/subscription (пороги 90/90/85/85, общий 85 %).

После изменения пользовательских текстов:

```bash
.venv/bin/python scripts/i18n_scan.py   # должно быть 0: все строки — в каталоге i18n на ru/en/pl
```

Русский литерал в `answer`/`edit_text`/`reply` не пройдёт CI — ратчет-тест в `test_i18n.py`
заперт на нуле. Новая строка = ключ в `STRINGS` (`src/cardbot/i18n.py`) с переводами на en/pl,
в хендлере `t(_lang(app, message.from_user), "ключ", ...)`. Шаблоны — `str.format`: помни,
что `{x[key]}` — это строковый ключ, а не переменная; вызовы функций в подстановках не работают —
выражение выносится в kwarg.

## Правила

- Новая логика — с тестом. Если тест отражает старое поведение, а задачу меняет, тест правится в
  том же коммите, и это сказано в сообщении коммита.
- Пользовательские тексты — только через каталог i18n (ru/en/pl), коротко, с причиной отказа.
  Никаких «что-то пошло не так».
- Секреты только в `.env`, в репозиторий не попадают.
- Стиль: `ruff` с настройками из `pyproject.toml`; типы — по возможности, `Any` не по умолчанию.
- Коммит: короткая тема в повелительном наклонении, одна мысль на коммит; для роадмапа —
  префикс пункта, например `R11.5: шаблоны issue и PR`.
- Документация рядом с кодом обновляется в том же PR: `README.md`, `IMPROVEMENTS.md`.

## Перед релизом

1. Полный прогон `pytest`.
2. `python -m cardbot.healthcheck` — код 0.
3. Запись в `CHANGELOG.md` и тег `vX.Y.Z`.
