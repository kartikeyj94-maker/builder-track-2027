"""Signature verification for the simulated CRM deal-closed webhook.

This is a custom protocol for a simulated CRM. It is NOT HubSpot's (or any
other vendor's) real webhook signature format.

Protocol, version v1:

    X-Webhook-Timestamp: Unix time in whole seconds, ASCII digits only
    X-Webhook-Signature: "v1=" + lowercase hex HMAC-SHA256(
                             key = WEBHOOK_SECRET (UTF-8),
                             message = timestamp + "." + raw request body
                         )

A request is accepted only if the secret is configured, both headers are
present and well-formed, the timestamp is within five minutes of the server
clock (in either direction), and the signature matches.
"""

import hashlib
import hmac
import os
import re
import time

from fastapi import HTTPException, Request


WEBHOOK_SECRET_ENV_VAR = "WEBHOOK_SECRET"

TIMESTAMP_HEADER = "X-Webhook-Timestamp"
SIGNATURE_HEADER = "X-Webhook-Signature"

SIGNATURE_VERSION = "v1"
TIMESTAMP_TOLERANCE_SECONDS = 300

# [0-9] rather than \d: \d also matches non-ASCII digits such as "²".
# The 12-digit cap keeps int() cheap and rejects absurd values early.
TIMESTAMP_PATTERN = re.compile(r"[0-9]{1,12}")
SIGNATURE_PATTERN = re.compile(r"v1=[0-9a-f]{64}")


def compute_signature(
    secret: str,
    timestamp: str,
    body: bytes
) -> str:
    signed_payload = timestamp.encode("ascii") + b"." + body

    digest = hmac.new(
        secret.encode("utf-8"),
        signed_payload,
        hashlib.sha256
    ).hexdigest()

    return f"{SIGNATURE_VERSION}={digest}"


def reject(detail: str) -> HTTPException:
    return HTTPException(status_code=401, detail=detail)


async def verify_webhook_signature(request: Request) -> bytes:
    """FastAPI dependency: return the raw body only if it is authentic.

    Runs before the endpoint, so no customer record is read or written
    for an unauthenticated request.
    """

    # Read at request time (not import time) so a missing secret fails
    # closed on every request, and tests can set it per test.
    secret = os.environ.get(WEBHOOK_SECRET_ENV_VAR, "")

    if not secret.strip():
        raise HTTPException(
            status_code=503,
            detail="Webhook receiver is not configured"
        )

    timestamp = request.headers.get(TIMESTAMP_HEADER)
    signature = request.headers.get(SIGNATURE_HEADER)

    if timestamp is None or signature is None:
        raise reject("Missing webhook signature headers")

    if not TIMESTAMP_PATTERN.fullmatch(timestamp):
        raise reject("Malformed webhook timestamp")

    age_seconds = time.time() - int(timestamp)

    if abs(age_seconds) > TIMESTAMP_TOLERANCE_SECONDS:
        raise reject("Webhook timestamp outside allowed window")

    if not SIGNATURE_PATTERN.fullmatch(signature):
        raise reject("Malformed webhook signature")

    body = await request.body()

    expected = compute_signature(secret, timestamp, body)

    # compare_digest takes the same time whether the first or the last
    # character differs, so response timing leaks nothing about the
    # correct signature.
    if not hmac.compare_digest(
        expected.encode("ascii"),
        signature.encode("ascii")
    ):
        raise reject("Invalid webhook signature")

    return body
