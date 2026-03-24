from __future__ import annotations

import re


PHONE_REGEX = re.compile(r"^\+[1-9]\d{7,14}$")


def is_valid_phone_number(phone_number: str) -> bool:
    return bool(PHONE_REGEX.match(phone_number.strip()))


def format_emergency_message(
    patient_name: str,
    emergency_type: str,
    location: str,
) -> str:
    return (
        "EMERGENCY ALERT\n"
        f"Patient: {patient_name}\n"
        f"Type: {emergency_type}\n"
        f"Location: {location}"
    )

