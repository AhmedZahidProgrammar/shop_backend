"""Sending email over SMTP.

Where mail goes is decided only by the SMTP_* and MAIL_* settings in .env:
Mailpit in development, a real provider (e.g. Brevo) in production.
"""

import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid

from app.config import get_settings


class EmailHelper:
    """Email utilities. All methods are static: call them on the class,
    e.g. EmailHelper.send_email(...), without creating an instance."""

    @staticmethod
    def build_message(
        to: str, subject: str, text: str, html: str | None = None
    ) -> EmailMessage:
        """Build an email with the headers email apps and spam filters expect.

        EmailMessage refuses header values containing line breaks, which
        blocks header injection.
        """
        settings = get_settings()
        sender_domain = settings.mail_from.split("@", 1)[1]

        message = EmailMessage()
        message["From"] = formataddr((settings.mail_from_name, settings.mail_from))
        message["To"] = to
        message["Subject"] = subject
        message["Date"] = formatdate(localtime=True)
        message["Message-ID"] = make_msgid(domain=sender_domain)
        message.set_content(text)
        if html is not None:
            message.add_alternative(html, subtype="html")
        return message

    @staticmethod
    def send_email(to: str, subject: str, text: str, html: str | None = None) -> None:
        """Send one email. Raises an exception if the SMTP server rejects it.

        `text` is the plain-text body, which every email client can show.
        `html` is optional; clients that support HTML show it instead of `text`.

        This blocks until the server answers, so call it from a sync endpoint or
        FastAPI BackgroundTasks, never directly inside an `async def` endpoint.
        """
        settings = get_settings()
        message = EmailHelper.build_message(to, subject, text, html)

        # timeout: don't hang forever if the mail server is down or unreachable.
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
            if settings.smtp_starttls:
                # Upgrade to an encrypted connection before sending a password.
                smtp.starttls(context=ssl.create_default_context())
            if settings.smtp_user:
                smtp.login(
                    settings.smtp_user, settings.smtp_password.get_secret_value()
                )
            smtp.send_message(message)
