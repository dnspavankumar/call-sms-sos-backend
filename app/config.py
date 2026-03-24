from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_phone_number: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv()

    account_sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
    auth_token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
    phone_number = os.getenv("TWILIO_PHONE_NUMBER", "").strip()

    missing_vars = []
    if not account_sid:
        missing_vars.append("TWILIO_ACCOUNT_SID")
    if not auth_token:
        missing_vars.append("TWILIO_AUTH_TOKEN")
    if not phone_number:
        missing_vars.append("TWILIO_PHONE_NUMBER")

    if missing_vars:
        missing = ", ".join(missing_vars)
        raise RuntimeError(f"Missing required environment variables: {missing}")

    return Settings(
        twilio_account_sid=account_sid,
        twilio_auth_token=auth_token,
        twilio_phone_number=phone_number,
    )

