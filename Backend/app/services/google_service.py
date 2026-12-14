"""Google ID-token verification."""

from dataclasses import dataclass

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token


@dataclass(slots=True)
class GoogleProfile:
    sub: str
    email: str
    name: str
    picture: str | None = None


def verify_google_credential(credential: str, client_id: str | None) -> GoogleProfile:
    if not client_id:
        raise ValueError("GOOGLE_CLIENT_ID is not configured")

    payload = id_token.verify_oauth2_token(credential, google_requests.Request(), client_id)
    email = payload.get("email")
    if not email:
        raise ValueError("Google token does not contain an email")

    return GoogleProfile(
        sub=str(payload.get("sub", "")),
        email=email,
        name=payload.get("name") or email.split("@")[0],
        picture=payload.get("picture"),
    )
