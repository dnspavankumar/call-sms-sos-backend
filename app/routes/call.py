from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.models.schemas import BatchResponse, CallRequest, TwilioActionResult
from app.services.twilio_service import TwilioService, get_twilio_service


logger = logging.getLogger(__name__)
router = APIRouter(tags=["call"])


@router.post("/call", response_model=BatchResponse)
def make_calls(
    payload: CallRequest,
    twilio_service: TwilioService = Depends(get_twilio_service),
) -> BatchResponse:
    try:
        results: list[TwilioActionResult] = [
            twilio_service.make_call(
                number,
                payload.message,
                str(payload.sound_url) if payload.sound_url else None,
                payload.voice,
                payload.language,
            )
            for number in payload.phone_numbers
        ]
    except RuntimeError as exc:
        logger.exception("Call route runtime error")
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    failed = sum(1 for result in results if result.status == "failed")
    sent = len(results) - failed
    return BatchResponse(
        success=failed == 0,
        route="call",
        total=len(results),
        sent=sent,
        failed=failed,
        results=results,
    )
