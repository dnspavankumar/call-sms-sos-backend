from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator

from app.utils.helpers import is_valid_phone_number


class TwilioActionResult(BaseModel):
    phone_number: str
    status: str
    sid: str | None = None
    error: str | None = None


class SMSRequest(BaseModel):
    phone_numbers: list[str] = Field(min_length=1)
    message: str = Field(min_length=1, max_length=1200)

    @field_validator("phone_numbers")
    @classmethod
    def validate_phone_numbers(cls, phone_numbers: list[str]) -> list[str]:
        invalid_numbers = [n for n in phone_numbers if not is_valid_phone_number(n)]
        if invalid_numbers:
            invalid = ", ".join(invalid_numbers)
            raise ValueError(f"Invalid phone number(s): {invalid}")
        return phone_numbers


class CallRequest(BaseModel):
    phone_numbers: list[str] = Field(min_length=1)
    message: str = Field(min_length=1, max_length=1200)
    sound_url: HttpUrl | None = None
    voice: str = Field(default="alice", min_length=1, max_length=100)
    language: str | None = Field(default=None, max_length=20)

    @field_validator("phone_numbers")
    @classmethod
    def validate_phone_numbers(cls, phone_numbers: list[str]) -> list[str]:
        invalid_numbers = [n for n in phone_numbers if not is_valid_phone_number(n)]
        if invalid_numbers:
            invalid = ", ".join(invalid_numbers)
            raise ValueError(f"Invalid phone number(s): {invalid}")
        return phone_numbers


class SOSRequest(BaseModel):
    patient_name: str = Field(min_length=1, max_length=100)
    location: str = Field(min_length=1, max_length=500)
    emergency_type: str = Field(min_length=1, max_length=100)
    doctor_number: str
    family_numbers: list[str] = Field(min_length=1)
    sound_url: HttpUrl | None = None
    voice: str = Field(default="alice", min_length=1, max_length=100)
    language: str | None = Field(default=None, max_length=20)

    @field_validator("doctor_number")
    @classmethod
    def validate_doctor_number(cls, doctor_number: str) -> str:
        if not is_valid_phone_number(doctor_number):
            raise ValueError(f"Invalid doctor_number: {doctor_number}")
        return doctor_number

    @field_validator("family_numbers")
    @classmethod
    def validate_family_numbers(cls, family_numbers: list[str]) -> list[str]:
        invalid_numbers = [n for n in family_numbers if not is_valid_phone_number(n)]
        if invalid_numbers:
            invalid = ", ".join(invalid_numbers)
            raise ValueError(f"Invalid family number(s): {invalid}")
        return family_numbers


class BatchResponse(BaseModel):
    success: bool
    route: Literal["sms", "call"]
    total: int
    sent: int
    failed: int
    results: list[TwilioActionResult]


class SOSResponse(BaseModel):
    success: bool
    route: Literal["sos"] = "sos"
    doctor_sms: TwilioActionResult
    family_calls: list[TwilioActionResult]
    failed: int


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
