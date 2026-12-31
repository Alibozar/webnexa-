import asyncio
import smtplib
from email.message import EmailMessage
import httpx
from app.core.config import settings

class ProviderNotConfigured(RuntimeError):
    pass

class SMTPEmailProvider:
    async def send(self, recipient: str, subject: str, body: str) -> str:
        if not all((settings.smtp_host, settings.smtp_username, settings.smtp_password, settings.email_from)):
            raise ProviderNotConfigured("SMTP email provider is not configured")
        message = EmailMessage()
        message["From"] = settings.email_from
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)
        def deliver():
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as client:
                if settings.smtp_starttls:
                    client.starttls()
                client.login(settings.smtp_username, settings.smtp_password)
                client.send_message(message)
        await asyncio.to_thread(deliver)
        return "accepted_by_smtp"

class TelegramBotProvider:
    async def send(self, recipient: str, subject: str, body: str) -> str:
        if not settings.telegram_bot_token:
            raise ProviderNotConfigured("Telegram bot provider is not configured")
        if not recipient.strip():
            raise ValueError("Telegram chat ID is required")
        url = "https://api.telegram.org/bot" + settings.telegram_bot_token + "/sendMessage"
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, json={"chat_id": recipient, "text": subject + "\n\n" + body, "disable_web_page_preview": True})
            response.raise_for_status()
            payload = response.json()
        if not payload.get("ok"):
            raise RuntimeError("Telegram provider rejected the message")
        return "accepted_by_telegram"
