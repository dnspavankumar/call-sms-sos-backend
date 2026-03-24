from __future__ import annotations

import argparse
import json
import sys
from typing import Any

import requests


def post_json(url: str, payload: dict[str, Any], timeout: int) -> tuple[int, Any]:
    response = requests.post(url, json=payload, timeout=timeout)
    try:
        body = response.json()
    except ValueError:
        body = {"raw": response.text}
    return response.status_code, body


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Test /sms and /call routes on the emergency FastAPI backend.",
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8000",
        help="Base URL of running backend (default: http://127.0.0.1:8000)",
    )
    parser.add_argument(
        "--phone",
        default="+919866172843",
        help="Target phone number in E.164 format (default: +919866172843)",
    )
    parser.add_argument(
        "--sms-message",
        default="Test SMS from FastAPI emergency backend.",
        help="Message body for /sms route.",
    )
    parser.add_argument(
        "--call-message",
        default="Test voice call from FastAPI emergency backend.",
        help="Message body for /call route.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds (default: 30)",
    )
    parser.add_argument(
        "--sound-url",
        default=None,
        help="Optional audio URL for call playback via TwiML <Play>.",
    )
    parser.add_argument(
        "--voice",
        default=None,
        help="Optional Twilio voice for <Say>, e.g. Polly.Aditi.",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Optional language for <Say>, e.g. en-IN.",
    )

    args = parser.parse_args()

    sms_payload = {
        "phone_numbers": [args.phone],
        "message": args.sms_message,
    }
    call_payload = {
        "phone_numbers": [args.phone],
        "message": args.call_message,
    }
    if args.sound_url:
        call_payload["sound_url"] = args.sound_url
    if args.voice:
        call_payload["voice"] = args.voice
    if args.language:
        call_payload["language"] = args.language

    sms_status, sms_body = post_json(
        f"{args.base_url}/sms",
        sms_payload,
        args.timeout,
    )
    call_status, call_body = post_json(
        f"{args.base_url}/call",
        call_payload,
        args.timeout,
    )

    print("=== SMS RESULT ===")
    print(f"status_code: {sms_status}")
    print(json.dumps(sms_body, indent=2))
    print()
    print("=== CALL RESULT ===")
    print(f"status_code: {call_status}")
    print(json.dumps(call_body, indent=2))

    sms_ok = sms_status == 200 and isinstance(sms_body, dict) and sms_body.get("success")
    call_ok = (
        call_status == 200 and isinstance(call_body, dict) and call_body.get("success")
    )
    return 0 if sms_ok and call_ok else 1


if __name__ == "__main__":
    sys.exit(main())
