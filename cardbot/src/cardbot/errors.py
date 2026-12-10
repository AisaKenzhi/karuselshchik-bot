"""R10.3: ошибки как иерархия — один базовый CardBotError.

У каждой ошибки два лица: `user_text` — понятный текст пользователю (ровно один),
`detail` — технические детали для лога. Хендлеры ловят CardBotError и показывают
user_text, не придумывая сообщения на месте.

Обратная совместимость: подклассы сохраняют прежние базовые классы
(ValueError, RuntimeError) через множественное наследование — старые
except-площадки продолжают работать.
"""

from __future__ import annotations

USER_FALLBACK = "Что-то пошло не так. Попробуй ещё раз чуть позже."


class CardBotError(Exception):
    """Базовая ошибка бота: текст для пользователя + детали для лога."""

    user_text = USER_FALLBACK

    def __init__(self, detail: str = "", *, user_text: str | None = None) -> None:
        super().__init__(detail or self.__class__.__name__)
        self.detail = detail
        if user_text is not None:
            self.user_text = user_text

    def log_line(self) -> str:
        return f"{self.__class__.__name__}: {self.detail}"


def user_message_for(exc: BaseException) -> str:
    """Ровно одно сообщение пользователю для любой ошибки бота."""
    if isinstance(exc, CardBotError):
        return exc.user_text
    return USER_FALLBACK
