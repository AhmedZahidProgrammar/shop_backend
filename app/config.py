from functools import lru_cache
from pathlib import Path

from pydantic import EmailStr, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "SHOP BACKEND API"
    database_url: str
    debug: bool = False

    # Outgoing email. Defaults match Mailpit (development); production values
    # (provider host, port 587, login, STARTTLS on) go in .env.
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    # SecretStr: shows as '**********' if settings are printed or logged.
    # Read the real value with settings.smtp_password.get_secret_value().
    smtp_password: SecretStr = SecretStr("")
    smtp_starttls: bool = False
    # EmailStr: the app refuses to start if MAIL_FROM isn't a valid address.
    # (.local and localhost are rejected, so development uses example.com.)
    mail_from: EmailStr = "no-reply@example.com"
    # Display name, so inboxes show "Shop <no-reply@...>" instead of the bare address.
    mail_from_name: str = "Shop"

    # Email verification codes
    verification_code_ttl_minutes: int = 15  # how long a code works
    verification_max_attempts: int = 5  # wrong guesses allowed per code
    verification_resend_cooldown_seconds: int = 60  # minimum gap between codes

    # JWT access tokens. The secret signs every token: anyone who has it can
    # create valid tokens, so it has no default and must be set in .env.
    # Generate one with: uv run python -c "import secrets; print(secrets.token_urlsafe(64))"
    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 90  # 90 days (about 3 months)

    # Tell Pydantic to load variables from the .env file
    # (path is anchored to the project root so it works from any working directory)
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env")


# Cache the settings object so the .env file is only read once
@lru_cache
def get_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]
