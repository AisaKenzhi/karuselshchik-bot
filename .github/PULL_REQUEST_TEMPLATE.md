## Что меняется

- 

## Пункт роадмапа

R… / вне роадмапа — почему:

## Проверки

- [ ] `.venv/bin/ruff check src tests` зелёный
- [ ] `TESSDATA_PREFIX=~/.tessdata .venv/bin/python -m pytest -m fast -q -n 8 --dist load` зелёный
- [ ] пользовательские строки идут через каталог i18n (`scripts/i18n_scan.py` печатает 0)
- [ ] `README.md`, `IMPROVEMENTS.md` и `CHANGELOG.md` обновлены, если поведение изменилось

## Риски и откат

Что может сломаться, как заметить, как откатить.
