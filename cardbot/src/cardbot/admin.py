"""Админ-панель: срезы данных для владельца бота.

Здесь только текст и кнопки — ни aiogram, ни Telegram, поэтому панель
проверяется тестами напрямую, без поднятия бота и сети.
"""

from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from .cards.themes import THEMES
from .cohorts import HORIZONS
from .cohorts import report as retention_report
from .flags import KNOWN
from .metrics import (
    CAROUSEL,
    CIRCLE,
    ERROR,
    FUNNEL_STEPS,
    PAID,
    QUOTA_REFUSED,
    funnel_report,
)
from .plans import Plan
from .quota import PRO
from .service import BONUS_DAYS, BONUS_INVITES, App

USERS_PER_PAGE = 8
BACK = "⬅️ В меню"
REFRESH = "🔄 Обновить"

_STARTED = time.monotonic()


@dataclass(frozen=True)
class Button:
    text: str
    data: str


@dataclass(frozen=True)
class Screen:
    text: str
    rows: tuple[tuple[Button, ...], ...]


def is_admin(app: App, user_id: int) -> bool:
    return user_id in app.settings.admins


def uptime() -> str:
    seconds = int(time.monotonic() - _STARTED)
    days, rest = divmod(seconds, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, _ = divmod(rest, 60)
    if days:
        return f"{days} д {hours} ч {minutes} мин"
    if hours:
        return f"{hours} ч {minutes} мин"
    return f"{minutes} мин"


def human_size(size: int) -> str:
    value = float(size)
    for unit in ("Б", "КБ", "МБ", "ГБ"):
        if value < 1024 or unit == "ГБ":
            return f"{value:.0f} {unit}" if unit == "Б" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} ГБ"


def _dir_size(path: Path) -> tuple[int, int]:
    """Байты и число файлов в каталоге; отсутствующий каталог — нули."""
    if not path.exists():
        return 0, 0
    total = files = 0
    for item in path.rglob("*"):
        if item.is_file():
            total += item.stat().st_size
            files += 1
    return total, files


def _counts(app: App) -> dict[str, int]:
    stats = app.metrics.snapshot()
    plans = app.quota.plan_counts()
    return {
        "users": app.quota.users_total(),
        str(Plan.PRO): plans.get(PRO, 0),
        "carousels": stats.get(CAROUSEL, 0),
        "circles": stats.get(CIRCLE, 0),
        "refused": stats.get(QUOTA_REFUSED, 0),
        "errors": stats.get(ERROR, 0),
        "paid_events": stats.get(PAID, 0),
        "payments": app.payments.count(),
        "stars": app.payments.stars_total(),
        "paying": app.payments.paying_users(),
    }


def overview(app: App) -> Screen:
    c = _counts(app)
    actions, active = app.quota.usage_totals()
    items, item_users = app.library.totals()
    codes, used_codes = app.referrals.stats()
    db_size = app.settings.db_path.stat().st_size if app.settings.db_path.exists() else 0
    data_size, data_files = _dir_size(app.settings.data_dir)
    free = max(0, c["users"] - c[str(Plan.PRO)])
    lines = [
        "🛠 Админ-панель",
        f"Статус: онлайн · аптайм {uptime()}",
        "",
        f"👥 Пользователей: {c['users']} (PRO {c[str(Plan.PRO)]}, бесплатных {free})",
        f"Сегодня: действий {actions} · активных {active}",
        "",
        f"📸 Карусели: {c['carousels']} · 🎬 Кружки: {c['circles']}",
        f"🚫 Отказов по квоте: {c['refused']} · Ошибок: {c['errors']}",
        "",
        f"⭐ Оплаты: {c['payments']} на {c['stars']} ⭐ ({c['paying']} платящих)",
        f"🎁 Реф. коды: {codes} выдано, {used_codes} активировано",
        f"🗂 В библиотеке: {items} каруселей, {item_users} авторов",
        "",
        f"💾 База: {human_size(db_size)} · данные: {human_size(data_size)} "
        f"({data_files} файлов)",
        f"🧩 Тем: {len(THEMES)} · админов: {len(app.settings.admins)}",
    ]
    rows = (
        (Button("👥 Пользователи", "adm:users:0"), Button("💰 Деньги", "adm:money")),
        (Button("📈 Воронка", "adm:funnel"), Button("📉 Удержание", "adm:retention")),
        (Button("📜 Журнал действий", "adm:audit"), Button("🐞 Ошибки", "adm:errors")),
        (Button("📣 Рассылка", "adm:bc"), Button("🚩 Флаги", "adm:flags")),
        (Button("🏆 Приглашения", "adm:invites"), Button("⚙️ Система", "adm:system")),
        (Button("⏱ Скорость", "adm:speed"), Button(REFRESH, "adm:overview")),
    )
    return Screen("\n".join(lines), rows)


def speed(app: App) -> Screen:
    """p50/p95 по операциям за 7 дней — те же цифры, что в логах замеров."""
    from .metrics import KINDS

    data = app.metrics.speeds(7)
    lines = [
        "⏱ Скорость за 7 дней",
        "p50 — обычный случай, p95 — когда всё идёт медленно.",
        "",
    ]
    if not data:
        lines.append("Замеров пока нет.")
    for kind, stats in sorted(data.items()):
        title = KINDS.get(kind, kind)
        lines.append(
            f"· {title}: {stats['count']} шт · p50 {stats['p50']} мс · "
            f"p95 {stats['p95']} мс · макс {stats['max']} мс"
        )
    rows = ((Button(REFRESH, "adm:speed"), Button(BACK, "adm:overview")),)
    return Screen("\n".join(lines), rows)


def invites(app: App) -> Screen:
    """Лидерборд приглашений: кто привёл больше, и кому уже выдан бонус."""
    top = app.referrals.top(10)
    lines = [
        "🏆 Приглашения",
        f"Бонус: {BONUS_INVITES} активных друга — PRO на {BONUS_DAYS} дней, "
        "один раз на аккаунт.",
        "Активный — тот, у кого есть хотя бы одна собранная карусель.",
        "",
    ]
    if not top:
        lines.append("Пока никто никого не пригласил.")
    for place, (owner_id, count) in enumerate(top, start=1):
        nick = app.quota.username(owner_id)
        name = f"@{nick}" if nick else str(owner_id)
        active = app.confirmed_invites(owner_id)
        bonus = "есть" if app.referrals.bonus(owner_id) else "нет"
        lines.append(f"{place}. {name} — {count} активировали, активных {active} · бонус {bonus}")
    rows = ((Button(REFRESH, "adm:invites"), Button(BACK, "adm:overview")),)
    return Screen("\n".join(lines), rows)


def flags(app: App) -> Screen:
    """Флаги функций: процент раскатки и переключатели 0/50/100."""
    store = getattr(app, "flags", None)
    items = store.all() if store is not None else []
    lines = ["🚩 Флаги функций", "Флаг без записи выключен; процент стабилен для человека."]
    rows = []
    for flag in items:
        title = KNOWN.get(flag.name, flag.name)
        lines.append(f"· {flag.line()} — {title}")
        rows.append(
            (
                Button("0 %", f"adm:flag:{flag.name}:0"),
                Button("50 %", f"adm:flag:{flag.name}:50"),
                Button("100 %", f"adm:flag:{flag.name}:100"),
            )
        )
    if not items:
        lines.append("Флагов пока нет.")
    rows.append((Button("🏠 Обзор", "adm:overview"),))
    return Screen("\n".join(lines), tuple(rows))


def errors(app: App) -> Screen:
    """Последние ошибки: тип, где случилось и кадры стека — без текстов людей."""
    log = getattr(app, "errors", None)
    entries = log.recent(20) if log is not None else []
    lines = ["🐞 Последние ошибки"]
    if not entries:
        lines.append("Пусто — с последнего перезапуска ошибок не было.")
    for entry in entries:
        lines += ["", f"{entry.line()}"]
        lines += [f"  {frame}" for frame in entry.frames[:4]]
    rows = (
        (Button(REFRESH, "adm:errors"), Button("🧹 Очистить", "adm:errors:clear")),
        (Button("🏠 Обзор", "adm:overview"),),
    )
    return Screen("\n".join(lines), rows)


def audit(app: App) -> Screen:
    """Последние действия админов: кто выдал PRO, сбросил день, стёр данные."""
    log = getattr(app, "audit", None)
    entries = log.recent(20) if log is not None else []
    lines = ["📜 Журнал действий"]
    if entries:
        lines += [""] + [f" {entry.line()}" for entry in entries]
    else:
        lines.append("Пока пусто: действия из панели сюда ещё не попадали.")
    rows = ((Button(REFRESH, "adm:audit"), Button("🏠 Обзор", "adm:overview")),)
    return Screen("\n".join(lines), rows)


def funnel(app: App) -> Screen:
    """Воронка за сегодня и последние семь дней: где отваливаются люди."""
    days = app.metrics.daily_range(7)
    today_counts = days[0][1]
    lines = ["📈 Воронка", "Сегодня (UTC):"]
    lines += [f" {line}" for line in funnel_report(today_counts)]
    lines += ["", "Последние 7 дней (шаги слитно):"]
    filled = [(day, counts) for day, counts in days if any(counts.values())]
    for day, counts in filled:
        chain = " → ".join(str(counts.get(key, 0)) for key, _label in FUNNEL_STEPS)
        lines.append(f" {day[5:]}: {chain}")
    if not filled:
        lines.append(" Пока пусто — данных за неделю нет.")
    rows = (
        (Button(REFRESH, "adm:funnel"),),
        (Button("🏠 Обзор", "adm:overview"),),
    )
    return Screen("\n".join(lines), rows)


def retention(app: App, *, today: date | None = None) -> Screen:
    """D1/D7/D30: из тех, кто был N дней назад, сколько заходил сегодня."""
    moment = today or datetime.now(UTC).date()
    since = (moment - timedelta(days=max(HORIZONS))).isoformat()
    activity = app.quota.activity(since)
    lines = ["📉 Удержание", f"Сегодня: {moment.isoformat()}", ""]
    lines += retention_report(activity, day=moment)
    lines += ["", "каждая строка: база = кто был N дней назад,", "вернулись = из них зашли сегодня"]
    rows = (
        (Button(REFRESH, "adm:retention"),),
        (Button("🏠 Обзор", "adm:overview"),),
    )
    return Screen("\n".join(lines), rows)


def users(app: App, page: int = 0) -> Screen:
    total = app.quota.users_total()
    pages = max(1, (total + USERS_PER_PAGE - 1) // USERS_PER_PAGE)
    page = max(0, min(page, pages - 1))
    rows_users = app.quota.users_page(page * USERS_PER_PAGE, USERS_PER_PAGE)
    lines = [f"👥 Пользователи · стр. {page + 1} из {pages} · всего {total}"]
    lines.append("🔎 Поиск: /users ник, id или дата (30.11.2026)")
    if not rows_users:
        lines.append("Пока никто не писал боту.")
    for user_id, plan in rows_users:
        used = app.quota.used_today(user_id)
        limit = app.quota.limit_for(plan)
        mark = "💎" if plan == PRO else "🟢"
        nick = app.quota.username(user_id)
        who = f"@{nick} " if nick else ""
        lines.append(f"{mark} {user_id} — {who}{used} из {limit} сегодня")
    buttons = [[Button(f"{'💎' if plan == PRO else '🟢'} {user_id}", f"adm:user:{user_id}")]
               for user_id, plan in rows_users]
    nav = []
    if page > 0:
        nav.append(Button("⬅️", f"adm:users:{page - 1}"))
    if page + 1 < pages:
        nav.append(Button("➡️", f"adm:users:{page + 1}"))
    if nav:
        buttons.append(nav)
    buttons.append([Button("🏠 Обзор", "adm:overview")])
    return Screen("\n".join(lines), tuple(tuple(row) for row in buttons))

def search(app: App, query: str) -> Screen:
    """Результаты поиска по id, нику или дате регистрации."""
    found = app.quota.search(query, 15)
    text = query.strip().lstrip("@").strip()
    if not found:
        return Screen(
            f"🔎 По «{text}» никого не нашёл.\n"
            "Ищу по id (даже началу), нику и дате первого появления (30.11.2026).",
            ((Button("👥 Все пользователи", "adm:users:0"), Button("🏠 Обзор", "adm:overview")),),
        )
    lines = [f"🔎 По «{text}» нашлось {len(found)}:"]
    rows = []
    for user_id, nick in found:
        plan = app.quota.plan(user_id)
        mark = "💎" if plan == PRO else "🟢"
        seen = app.quota.first_seen(user_id)
        lines.append(
            f"{mark} {user_id} — @{nick}" + (f" · с {_day(seen)}" if seen else "")
        )
        rows.append((Button(f"{mark} {user_id}", f"adm:user:{user_id}"),))
    rows.append((Button("👥 Все пользователи", "adm:users:0"), Button("🏠 Обзор", "adm:overview")))
    return Screen("\n".join(lines), tuple(rows))


def user_card(app: App, user_id: int) -> Screen:
    plan = app.quota.plan(user_id)
    until = app.quota.plan_until(user_id)
    limit = app.quota.limit_for(plan)
    used = app.quota.used_today(user_id)
    items = app.library.count(user_id)
    receipt = app.payments.last(user_id)
    invited = app.referrals.invited(user_id)
    nick = app.quota.username(user_id)
    seen = app.quota.first_seen(user_id)
    lines = [
        f"👤 Пользователь {user_id}",
        f"Тариф: {'💎 PRO' if plan == PRO else '🟢 бесплатный'} · сегодня {used} из {limit}",
    ]
    lines.append(f"🔗 Ник: @{nick}" if nick else "🔗 Ник: нет (не писал после обновления)")
    if seen:
        lines.append(f"📅 Первый раз: {_day(seen)}")
    if plan == PRO and until is not None:
        lines.append(f"PRO до: {until.astimezone(UTC).strftime('%d.%m.%Y %H:%M')}")
    lines.append(f"🗂 Каруселей в истории: {items}")
    if receipt is not None:
        lines.append(
            f"⭐ Последняя оплата: {receipt.stars} ⭐ / {receipt.days} дн. "
            f"({_moment(receipt.created_at)})"
        )
    else:
        lines.append("⭐ Оплат не было")
    lines.append(f"🎁 Пригласил друзей: {invited}")
    banned = app.quota.is_banned(user_id)
    if banned:
        reason = app.quota.ban_reason(user_id) or ""
        lines.append("🚫 Забанен" + (f": {reason}" if reason else ""))
    rows = (
        (Button("💎 +30 дней PRO", f"adm:do:pro:{user_id}"),
         Button("📅 PRO до даты", f"adm:do:until:{user_id}")),
        (Button("🧹 Сброс дня", f"adm:do:reset:{user_id}"),
         Button("♻️ Компенсация", f"adm:do:comp:{user_id}")),
        (Button("✉️ Написать", f"adm:do:msg:{user_id}"),
         Button("✅ Разбанить" if banned else "🚫 Забанить",
                f"adm:do:{'unban' if banned else 'ban'}:{user_id}")),
        (Button("🚪 Стереть данные", f"adm:do:forget:{user_id}"),),
        (Button("⬅️ К списку", "adm:users:0"), Button("🏠 Обзор", "adm:overview")),
    )
    return Screen("\n".join(lines), rows)


def confirm_forget(app: App, user_id: int) -> Screen:
    """Второе нажатие перед необратимым стиранием данных пользователя."""
    items = app.library.count(user_id)
    lines = [
        f"⚠️ Стереть данные {user_id}?",
        f"Удалится история ({items} шт.), бренд, счётчики и оплаты. Отменить это нельзя.",
        "",
        "Нажмите «Да» только если уверены.",
    ]
    rows = (
        (Button("✅ Да, стереть", f"adm:do:forget:{user_id}:yes"),
         Button("❌ Отмена", f"adm:user:{user_id}")),
    )
    return Screen("\n".join(lines), rows)


def money(app: App) -> Screen:
    c = _counts(app)
    receipts = app.payments.recent(5)
    lines = [
        "💰 Деньги",
        f"Оплат: {c['payments']} · звёзд: {c['stars']} ⭐",
        f"Платящих: {c['paying']} из {c['users']} "
        f"({_percent(c['paying'], c['users'])})",
        f"Средний чек: {_avg(c['stars'], c['payments'])} ⭐",
        "",
    ]
    if receipts:
        lines.append("Последние платежи:")
        for receipt in receipts:
            lines.append(
                f" {_moment(receipt.created_at)} · {receipt.user_id} — "
                f"{receipt.stars} ⭐ / {receipt.days} дн."
            )
    else:
        lines.append("Платежей пока не было.")
    lines += [
        "",
        f"Тариф PRO: {app.settings.pro_days} дней за {app.settings.pro_stars} ⭐",
        f"Реферал даёт {app.settings.referral_days} дней PRO обоим.",
    ]
    refund_rows = []
    for receipt in receipts:
        if not app.payments.is_refunded(receipt.charge_id):
            refund_rows.append(
                (Button(f"↩️ Возврат {receipt.user_id} · {receipt.stars} ⭐",
                        f"adm:refund:{receipt.charge_id}"),)
            )
    rows = tuple(refund_rows) + (
        (Button(REFRESH, "adm:money"), Button("📤 CSV", "adm:csv")),
        (Button("🏠 Обзор", "adm:overview"),),
    )
    return Screen("\n".join(lines), rows)


def moderation(app: App) -> Screen:
    from .moderation import Moderation

    mod = Moderation(app.settings.db_path)
    queue = mod.pending(10)
    lines = ["🛡 Модерация", f"Жалоб в очереди: {len(queue)}", ""]
    rows = []
    if queue:
        for report in queue:
            lines.append(
                f"#{report.report_id} · карусель {report.item_id} · "
                f"от {report.reporter_id} — {report.reason or 'без причины'}"
            )
            rows.append(
                (
                    Button(
                        f"🙈 Скрыть #{report.report_id}",
                        f"adm:modhide:{report.report_id}:{report.item_id}",
                    ),
                    Button(f"✖ Отклонить #{report.report_id}", f"adm:modok:{report.report_id}"),
                )
            )
    else:
        lines.append("Очередь пуста — жалоб нет.")
    blocked = mod.blocked_themes()
    lines += ["", "Заблокированные темы: " + (", ".join(blocked) if blocked else "нет")]
    rows.append((Button(REFRESH, "adm:moderation"), Button("🏠 Обзор", "adm:overview")))
    return Screen("\n".join(lines), tuple(rows))


def system(app: App) -> Screen:
    settings = app.settings
    data_size, data_files = _dir_size(settings.data_dir)
    work_size, work_files = _dir_size(settings.work_dir)
    backups = sorted((settings.data_dir / "backups").glob("cardbot-*.sqlite3.gz"))
    backup_line = "бэкапов нет"
    if backups:
        latest = backups[-1]
        backup_line = f"{_mtime(latest)} · {_files(len(backups))}"
    items, item_users = app.library.totals()
    lines = [
        "⚙️ Система",
        f"Python {sys.version.split()[0]} · бот @{settings.bot_username}",
        f"Аптайм: {uptime()} · админов: {len(settings.admins)}",
        "",
        f"💾 Данные: {human_size(data_size)} ({data_files} файлов)",
        f"🧟 Временные файлы: {human_size(work_size)} ({work_files})",
        f"🗂 Библиотека: {items} каруселей у {item_users} чел.",
        f"🧠 Модель whisper: {_model_state(settings)}",
        f"🗄 Бэкап: {backup_line}",
        "  восстановить: останови бота, затем `python scripts/restore.py --apply`",
        "",
        "Настройки:",
        f" лимит бесплатно: {settings.free_daily_limit}/день",
        f" лимит PRO: {settings.pro_daily_limit}/день",
        f" PRO: {settings.pro_days} дн. за {settings.pro_stars} ⭐",
        f" реферал: {settings.referral_days} дн.",
        f" напоминание: через {settings.reminder_hours} ч",
        f" карточка: {settings.card_width}×{settings.card_height}, "
        f"до {settings.max_cards} штук",
        f" кружок: {int(settings.max_circle_seconds)} с, голос: "
        f"{int(settings.max_voice_seconds)} с",
        f" whisper: {settings.whisper_model}",
        f" темы: {', '.join(theme.name for theme in THEMES.values())}",
    ]
    rows = ((Button(REFRESH, "adm:system"),), (Button("🏠 Обзор", "adm:overview"),))
    return Screen("\n".join(lines), rows)


def grant_pro(app: App, user_id: int, days: int | None = None) -> datetime:
    return app.quota.extend_pro(user_id, days or app.settings.pro_days)


def clear_day(app: App, user_id: int) -> None:
    app.quota.reset_today(user_id)


def _moment(value: str) -> str:
    try:
        return datetime.fromisoformat(value).astimezone(UTC).strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return value


def _day(value: str) -> str:
    try:
        return date.fromisoformat(value).strftime("%d.%m.%Y")
    except ValueError:
        return value


def _mtime(path: Path) -> str:
    try:
        return datetime.fromtimestamp(path.stat().st_mtime, UTC).strftime("%d.%m %H:%M")
    except OSError:
        return "?"


def _percent(part: int, total: int) -> str:
    if total <= 0:
        return "0%"
    return f"{part * 100 / total:.0f}%"


def _files(count: int) -> str:
    tail, hundreds = count % 10, count % 100
    if tail == 1 and hundreds != 11:
        return f"{count} файл"
    if 2 <= tail <= 4 and not 12 <= hundreds <= 14:
        return f"{count} файла"
    return f"{count} файлов"


def _avg(total: int, count: int) -> str:
    if count <= 0:
        return "0"
    return f"{total / count:.0f}"


def _model_state(settings) -> str:
    size, files = _dir_size(settings.data_dir / "models")
    if files == 0:
        preload = "вкл" if settings.whisper_preload else "выкл"
        return f"«{settings.whisper_model}» не скачана (предзагрузка {preload})"
    return f"«{settings.whisper_model}» {human_size(size)} в кэше"
