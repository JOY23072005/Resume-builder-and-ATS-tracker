"""Google ID-token verification."""

from dataclasses import dataclass

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

# Google stamps ID tokens with its own clock and google-auth compares ``iat``
# against the local clock with zero tolerance by default. A machine (or
# container) that is even a second behind therefore rejects perfectly valid
# tokens with "Token used too early". Google ID tokens live for an hour, so a
# one-minute window on both ends of the lifetime is safe and removes the whole
# class of clock-drift failures.
DEFAULT_CLOCK_SKEW_SECONDS = 60


@dataclass(slots=True)
class GoogleProfile:
    sub: str
    email: str
    name: str
    picture: str | None = None


def verify_google_credential(
    credential: str,
    client_id: str | None,
    clock_skew_in_seconds: int = DEFAULT_CLOCK_SKEW_SECONDS,
) -> GoogleProfile:
    if not client_id:
        raise ValueError("GOOGLE_CLIENT_ID is not configured")

    payload = id_token.verify_oauth2_token(
        credential,
        google_requests.Request(),
        client_id,
        clock_skew_in_seconds=clock_skew_in_seconds,
    )

    email = payload.get("email")
    if not email:
        raise ValueError("Google token does not contain an email")

    return GoogleProfile(
        sub=str(payload.get("sub", "")),
        email=email,
        name=payload.get("name") or email.split("@")[0],
        picture=payload.get("picture"),
    )
