import pytest
from app.services.message_providers import ProviderNotConfigured, SMTPEmailProvider, TelegramBotProvider

@pytest.mark.asyncio
async def test_email_provider_requires_configuration(monkeypatch):
    from app.core import config
    monkeypatch.setattr(config.settings, "smtp_host", "")
    with pytest.raises(ProviderNotConfigured):
        await SMTPEmailProvider().send("client@example.com", "Subject", "Body")

@pytest.mark.asyncio
async def test_telegram_provider_requires_token(monkeypatch):
    from app.core import config
    monkeypatch.setattr(config.settings, "telegram_bot_token", "")
    with pytest.raises(ProviderNotConfigured):
        await TelegramBotProvider().send("12345", "Subject", "Body")
