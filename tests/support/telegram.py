from contextlib import contextmanager
from unittest.mock import AsyncMock, patch


class TelegramBotTestHelper:
    def __init__(self) -> None:
        self.bot = AsyncMock()
        self.bot.send_message = AsyncMock()

    @contextmanager
    def patch_bot(self):
        with patch("src.services.notifications.Bot") as bot_cls:
            bot_cls.return_value.__aenter__ = AsyncMock(return_value=self.bot)
            bot_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            yield self.bot
