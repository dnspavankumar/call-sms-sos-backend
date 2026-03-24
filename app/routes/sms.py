from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.models.schemas import BatchResponse, SMSRequest, TwilioActionResult
from app.services.twilio_service import TwilioService, get_twilio_service


logger = logging.getLogger(__name__)
router = APIRouter(tags=["sms"])


@router.post("/sms", response_model=BatchResponse)
def send_sms(
    payload: SMSRequest,
    twilio_service: TwilioService = Depends(get_twilio_service),
) -> BatchResponse:
    try:
        results: list[TwilioActionResult] = [
            twilio_service.send_sms(number, payload.message)
            for number in payload.phone_numbers
        ]
    except RuntimeError as exc:
        logger.exception("SMS route runtime error")
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    failed = sum(1 for result in results if result.status == "failed")
    sent = len(results) - failed
    return BatchResponse(
        success=failed == 0,
        route="sms",
        total=len(results),
        sent=sent,
        failed=failed,
        results=results,
    )

