# Как участвовать

## Окружение

```bash
cd cardbot
python3 -m venv .venv
.venv/bin/pip install -e ".[whisper]"
cp .env.example .env        # BOT_TOKEN от @BotFather
.venv/bin/python -m cardbot
```

Для кружков нужен `ffmpeg` в `PATH`. Модель Whisper скачивается при первом распознавании
(≈30 секунд на 4 CPU) и кэшируется в `data/models`.

## Перед PR

```bash
.venv/bin/ruff check src tests
.venv/bin/python -m pytest -q -m "not slow"     # быстрые, ~40 секунд
.venv/bin/python -m pytest -q -rs               # всё, включая ffmpeg/whisper, ~2 минуты
```

CI гоняет то же самое и порог покрытия 80 % для `service.py`, `sources.py`, `quota.py`, `limits.py`.

## Правила

- Новая логика — с тестом. Если тест отражает старое поведение, а задачу меняет, тест правится в
  том же коммите, и это сказано в сообщении коммита.
- Пользовательские тексты — по-русски, коротко, с причиной отказа. Никаких «что-то пошло не так».
- Секреты только в `.env`, в репозиторий не попадают.
- Стиль: `ruff` с настройками из `pyproject.toml`; типы — по возможности, `Any` не по умолчанию.
- Коммит: `cardbot: что сделано` в повелительном наклонении, одна мысль на коммит.
- Документация рядом с кодом обновляется в том же PR: `README.md`, `IMPROVEMENTS.md`.

## Перед релизом

1. Полный прогон `pytest`.
2. `python -m cardbot.healthcheck` — код 0.
3. Запись в `CHANGELOG.md` и тег `vX.Y.Z`.
