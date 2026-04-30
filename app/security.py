"""Password hashing and signed access-token helpers."""
from datetime import datetime, timedelta, timezone
import base64
import hashlib
import hmac
import json
import os
import secrets

SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "120"))


def hash_password(password: str) -> str:
    """Return a salted PBKDF2 hash for a plain password."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plain password against a stored PBKDF2 hash."""
    salt, digest = password_hash.split("$", maxsplit=1)
    candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return hmac.compare_digest(candidate.hex(), digest)


def _urlsafe(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _unurlsafe(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def create_access_token(subject: str) -> str:
    """Create a compact signed token for bearer authentication."""
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": int(expires_at.timestamp())}
    encoded_payload = _urlsafe(json.dumps(payload, separators=(",", ":")).encode())
    signature = hmac.new(SECRET_KEY.encode(), encoded_payload.encode(), hashlib.sha256)
    return f"{encoded_payload}.{_urlsafe(signature.digest())}"


def decode_access_token(token: str) -> str | None:
    """Return token subject when the token is valid and not expired."""
    try:
        encoded_payload, encoded_signature = token.split(".", maxsplit=1)
        expected_signature = hmac.new(
            SECRET_KEY.encode(), encoded_payload.encode(), hashlib.sha256
        ).digest()
        if not hmac.compare_digest(_unurlsafe(encoded_signature), expected_signature):
            return None
        payload = json.loads(_unurlsafe(encoded_payload))
        if int(payload["exp"]) < int(datetime.now(timezone.utc).timestamp()):
            return None
        return str(payload["sub"])
    except (ValueError, KeyError, json.JSONDecodeError):
        return None
