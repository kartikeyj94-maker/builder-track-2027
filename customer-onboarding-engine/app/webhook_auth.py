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
clock (in either direction), and the signature matches. Freshness is checked
before the body is read and again after it has been received and verified,
and the body read itself is limited to the time left in the window, so a
slow upload cannot finish outside the window and a stalled upload is
rejected (401) when the window closes instead of staying pending.
"""

import asyncio
import contextlib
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


def is_fresh(timestamp: str) -> bool:
    """True if the timestamp is within the tolerance of the current time."""
    age_seconds = time.time() - int(timestamp)

    return abs(age_seconds) <= TIMESTAMP_TOLERANCE_SECONDS


def remaining_freshness_seconds(timestamp: str) -> float:
    """Seconds until the timestamp leaves the window.

    The window closes when the age passes +300 s. A future-dated timestamp
    (negative age, allowed down to -300 s) therefore has up to 600 s left.
    """
    age_seconds = time.time() - int(timestamp)

    return TIMESTAMP_TOLERANCE_SECONDS - age_seconds


async def read_body_within(
    request: Request,
    timeout_seconds: float
) -> bytes | None:
    """Read the whole body, or return None if it takes too long.

    asyncio.wait (not wait_for) is used so that a body that is already
    available is still returned when the deadline is exactly now
    (timeout 0): wait_for would cancel it before it ran.
    """
    read = asyncio.ensure_future(request.body())

    try:
        done, _ = await asyncio.wait({read}, timeout=max(timeout_seconds, 0))

        if read in done:
            return read.result()

        return None
    finally:
        # Runs on timeout and also if this coroutine is itself cancelled
        # (asyncio.wait does not cancel what it waits on), so the read task
        # is never left running as an orphan. The caller's own cancellation
        # still propagates after this block.
        if not read.done():
            read.cancel()

            with contextlib.suppress(asyncio.CancelledError):
                await read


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

    # Early check: refuse an already-stale request without reading its body.
    if not is_fresh(timestamp):
        raise reject("Webhook timestamp outside allowed window")

    if not SIGNATURE_PATTERN.fullmatch(signature):
        raise reject("Malformed webhook signature")

    # Bound the read by the time left in the window, so a stalled upload is
    # rejected when the window closes instead of staying pending.
    body = await read_body_within(
        request,
        remaining_freshness_seconds(timestamp)
    )

    if body is None:
        raise reject("Webhook timestamp expired before the body was received")

    expected = compute_signature(secret, timestamp, body)

    # compare_digest takes the same time whether the first or the last
    # character differs, so response timing leaks nothing about the
    # correct signature.
    if not hmac.compare_digest(
        expected.encode("ascii"),
        signature.encode("ascii")
    ):
        raise reject("Invalid webhook signature")

    # Recheck: a slow upload can finish after the window has closed. The
    # signature proves who sent the body, not when it arrived.
    if not is_fresh(timestamp):
        raise reject("Webhook timestamp expired before the body was received")

    return body
