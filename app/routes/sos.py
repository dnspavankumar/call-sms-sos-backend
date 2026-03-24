from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.models.schemas import SOSRequest, SOSResponse, TwilioActionResult
from app.services.twilio_service import TwilioService, get_twilio_service
from app.utils.helpers import format_emergency_message


logger = logging.getLogger(__name__)
router = APIRouter(tags=["sos"])


@router.post("/sos", response_model=SOSResponse)
def send_sos(
    payload: SOSRequest,
    twilio_service: TwilioService = Depends(get_twilio_service),
) -> SOSResponse:
    message = format_emergency_message(
        patient_name=payload.patient_name,
        emergency_type=payload.emergency_type,
        location=payload.location,
    )

    try:
        doctor_sms: TwilioActionResult = twilio_service.send_sms(
            payload.doctor_number,
            message,
        )
        family_calls: list[TwilioActionResult] = [
            twilio_service.make_call(
                number,
                message,
                str(payload.sound_url) if payload.sound_url else None,
                payload.voice,
                payload.language,
            )
            for number in payload.family_numbers
        ]
    except RuntimeError as exc:
        logger.exception("SOS route runtime error")
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    failed = sum(1 for call in family_calls if call.status == "failed")
    if doctor_sms.status == "failed":
        failed += 1

    return SOSResponse(
        success=failed == 0,
        doctor_sms=doctor_sms,
        family_calls=family_calls,
        failed=failed,
    )
