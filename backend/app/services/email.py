import resend

from app.core.config import settings


class EmailService:
    def __init__(self) -> None:
        resend.api_key = settings.resend_api

    async def send_email(self, to: str, subject: str, html: str, ) -> None:
        params: resend.Emails.SendParams = {
            "from": settings.email_from,
            "to": [to],
            "subject": subject,
            "html": html,
        }

        await resend.Emails.send_async(params)
