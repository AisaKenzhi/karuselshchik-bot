"""R4.10: недельная сводка и подсказки про шаблоны, которые не пробовали.

Сводка — раз в неделю активным: сколько сделал за неделю и сколько осталось
на сегодня. Подсказка — не чаще раза в 72 часа и только про незнакомый шаблон.
Оба сообщения отмечаются в базе до отправки, поэтому сбой сети или перезапуск
бота не превращаются в очередь повторов.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from aiogram import Bot

from .cards.themes import THEMES
from .db import open_db
from .plans import Plan

if TYPE_CHECKING:
    from .service import App

log = logging.getLogger(__name__)

DEFAULT_INTERVAL = 6 * 3600.0
WEEK_DAYS = 7
HINT_GAP = timedelta(hours=72)


def _plural(count: int, one: str, few: str, many: str) -> str:
    """Русское склонение: 1 карусель, 2 карусели, 5 каруселей, 11 каруселей.

    Это правило языка, а не частный случай: форму «одна» берут числа с последней
    цифрой 1, кроме 11; форму «две» — с последней цифрой 2–4, кроме 12–14;
    всё остальное — «пять».
    """
    tail = abs(int(count)) % 100
    if 11 <= tail <= 14:
        return many
    last = tail % 10
    if last == 1:
        return one
    if 2 <= last <= 4:
        return few
    return many


def carousels_word(count: int) -> str:
    return _plural(count, "карусель", "карусели", "каруселей")


def weekly_text(made: int, remaining: int, plan: str) -> str:
    if made == 0:
        body = "📊 Неделя: новых каруселей не было. Всё в порядке — начнём, когда захочешь."
    else:
        body = (
            f"📊 Неделя: ты собрал {made} {carousels_word(made)}. "
            f"На сегодня осталось {remaining}."
        )
    if plan == Plan.PRO:
        return body + "\nPRO действует, лимит большой — можно не экономить."
    return body + "\nОдно сообщение с текстом — и карусель готова за минуту."


def hint_text(theme_label: str) -> str:
    return (
        f"💡 Ты ещё не пробовал шаблон «{theme_label}». "
        "Пришли любую заметку — соберу на нём, посмотришь, как смотрится."
    )


class Nudges:
    """Отметки: когда ушла недельная сводка и какая подсказка была последней."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        with open_db(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS nudges ("
                " user_id INTEGER PRIMARY KEY,"
                " weekly_at TEXT,"
                " hint_theme TEXT,"
                " hint_at TEXT)"
            )
            columns = {
                str(row[1]) for row in conn.execute("PRAGMA table_info(nudges)").fetchall()
            }
            if "renew_at" not in columns:
                conn.execute("ALTER TABLE nudges ADD COLUMN renew_at TEXT")
            if "renew_optout" not in columns:
                conn.execute(
                    "ALTER TABLE nudges ADD COLUMN renew_optout INTEGER NOT NULL DEFAULT 0"
                )

    def _row(self, user_id: int) -> tuple[str | None, str | None, str | None]:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT weekly_at, hint_theme, hint_at FROM nudges WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        if row is None:
            return (None, None, None)
        return (row["weekly_at"], row["hint_theme"], row["hint_at"])

    def weekly_due(self, user_id: int, *, now: datetime | None = None) -> bool:
        moment = now or datetime.now(UTC)
        weekly_at, _, _ = self._row(user_id)
        if not weekly_at:
            return True
        try:
            last = datetime.fromisoformat(weekly_at)
        except ValueError:
            return True
        if last.tzinfo is None:
            last = last.replace(tzinfo=UTC)
        return moment - last >= timedelta(days=WEEK_DAYS)

    def mark_weekly(self, user_id: int, *, now: datetime | None = None) -> None:
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO nudges(user_id, weekly_at) VALUES(?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET weekly_at = excluded.weekly_at",
                (user_id, moment),
            )

    def renewal_opted_out(self, user_id: int) -> bool:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT renew_optout FROM nudges WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is not None and int(row["renew_optout"] or 0) == 1

    def optout_renewal(self, user_id: int) -> None:
        """Пользователь отказался от напоминаний; оплаченные дни это не трогает."""
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO nudges(user_id, renew_optout) VALUES(?, 1)"
                " ON CONFLICT(user_id) DO UPDATE SET renew_optout = 1",
                (user_id,),
            )

    def renewal_due(self, user_id: int, until: datetime, *, now: datetime | None = None) -> bool:
        """Напоминание нужно, если до конца PRO ≤ 3 дней и в этот срок ещё не слали."""
        moment = now or datetime.now(UTC)
        if until.tzinfo is None:
            until = until.replace(tzinfo=UTC)
        remaining = until - moment
        if remaining <= timedelta(0) or remaining > timedelta(days=3):
            return False
        if self.renewal_opted_out(user_id):
            return False
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT renew_at FROM nudges WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["renew_at"]:
            return True
        try:
            last = datetime.fromisoformat(row["renew_at"])
        except ValueError:
            return True
        if last.tzinfo is None:
            last = last.replace(tzinfo=UTC)
        # не чаще раза в сутки, даже если срок всё ещё подходит
        return moment - last >= timedelta(days=1)

    def mark_renewal(self, user_id: int, *, now: datetime | None = None) -> None:
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO nudges(user_id, renew_at) VALUES(?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET renew_at = excluded.renew_at",
                (user_id, moment),
            )

    def next_hint(
        self, user_id: int, used: set[str], *, now: datetime | None = None
    ) -> str | None:
        """Незнакомый шаблон по кругу; None — все изучены или недавно была подсказка."""
        moment = now or datetime.now(UTC)
        _, last_theme, hint_at = self._row(user_id)
        if hint_at:
            try:
                last = datetime.fromisoformat(hint_at)
                if last.tzinfo is None:
                    last = last.replace(tzinfo=UTC)
                if moment - last < HINT_GAP:
                    return None
            except ValueError:
                pass
        fresh = [key for key in THEMES if key not in used]
        if not fresh:
            return None
        if last_theme in fresh:
            start = fresh.index(last_theme) + 1
            fresh = fresh[start:] + fresh[:start]
        return fresh[0]

    def mark_hint(
        self, user_id: int, theme: str, *, now: datetime | None = None
    ) -> None:
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO nudges(user_id, hint_theme, hint_at) VALUES(?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET hint_theme = excluded.hint_theme,"
                " hint_at = excluded.hint_at",
                (user_id, theme, moment),
            )


async def send_nudges(bot: Bot, app: App, *, now: datetime | None = None) -> int:
    """Один проход: сводка недели, иначе подсказка. Возвращает число сообщений."""
    moment = now or datetime.now(UTC)
    since = (moment - timedelta(days=WEEK_DAYS - 1)).date().isoformat()
    sent = 0
    for user_id in app.quota.activity(since):
        if app.quota.is_banned(user_id):
            continue
        made = app.quota.week_usage(user_id, now=moment)
        if app.nudges.weekly_due(user_id, now=moment):
            remaining = app.quota.peek(user_id, now=moment).remaining
            app.nudges.mark_weekly(user_id, now=moment)
            try:
                await bot.send_message(
                    user_id, weekly_text(made, remaining, app.quota.plan(user_id))
                )
            except Exception as exc:  # noqa: BLE001 - заблокировал бота, сеть, лимиты
                log.info("weekly summary skipped for %s: %s", user_id, exc)
                continue
            sent += 1
            continue
        used = {item.theme for item in app.library.made_since(user_id, "")}
        theme = app.nudges.next_hint(user_id, used, now=moment)
        if theme is None:
            continue
        app.nudges.mark_hint(user_id, theme, now=moment)
        try:
            await bot.send_message(user_id, hint_text(THEMES[theme].name))
        except Exception as exc:  # noqa: BLE001 - заблокировал бота, сеть, лимиты
            log.info("theme hint skipped for %s: %s", user_id, exc)
            continue
        sent += 1
    return sent


async def send_renewals(bot: Bot, app: App, *, now: datetime | None = None) -> int:
    """R6.1: напоминание «PRO истекает через N дней» с кнопками продления и отказа.

    Отказ — только от напоминаний: уже оплаченные дни никуда не деваются.
    """
    from aiogram.utils.keyboard import InlineKeyboardBuilder

    moment = now or datetime.now(UTC)
    horizon = (moment + timedelta(days=3)).isoformat()
    sent = 0
    with open_db(app.settings.db_path) as conn:
        rows = conn.execute(
            "SELECT user_id, plan_until FROM users WHERE plan = 'pro'"
            " AND plan_until IS NOT NULL AND plan_until <= ?",
            (horizon,),
        ).fetchall()
    for row in rows:
        user_id = int(row["user_id"])
        if app.quota.is_banned(user_id):
            continue
        try:
            until = datetime.fromisoformat(row["plan_until"])
        except (ValueError, TypeError):
            continue
        if not app.nudges.renewal_due(user_id, until, now=moment):
            continue
        if until.tzinfo is None:
            until = until.replace(tzinfo=UTC)
        left = max(1, (until - moment).days + 1)
        builder = InlineKeyboardBuilder()
        builder.button(text="⭐ Продлить PRO", callback_data="menu:pro")
        builder.button(text="Не напоминать", callback_data="pro:renewstop")
        builder.adjust(1)
        app.nudges.mark_renewal(user_id, now=moment)
        try:
            await bot.send_message(
                user_id,
                f"⏳ PRO истекает через {left} {_plural(left, 'день', 'дня', 'дней')}. "
                "Продлить — одна кнопка ниже; уже оплаченные дни не пропадут.",
                reply_markup=builder.as_markup(),
            )
        except Exception as exc:  # noqa: BLE001 - заблокировал бота, сеть
            log.info("renewal reminder skipped for %s: %s", user_id, exc)
            continue
        sent += 1
    return sent


async def run_nudges(
    bot: Bot, app: App, *, interval: float = DEFAULT_INTERVAL
) -> None:
    while True:
        try:
            await send_nudges(bot, app)
        except Exception:  # noqa: BLE001 - фоновая задача не должна умирать
            log.exception("nudges pass failed")
        try:
            await send_renewals(bot, app)
        except Exception:  # noqa: BLE001
            log.exception("renewals pass failed")
        await asyncio.sleep(interval)
