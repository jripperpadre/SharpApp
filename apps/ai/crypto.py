"""Encryption helpers for provider API keys."""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def _fernet_key() -> bytes:
    configured_key = getattr(settings, "AI_PROVIDER_ENCRYPTION_KEY", "")
    if configured_key:
        return configured_key.encode()
    if not settings.SECRET_KEY:
        raise ImproperlyConfigured("SECRET_KEY is required to derive the AI provider encryption key.")
    digest = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_api_key(api_key: str) -> str:
    """Encrypt an API key before storing it on an AIProvider."""
    return Fernet(_fernet_key()).encrypt(api_key.encode()).decode()


def decrypt_api_key(encrypted_api_key: str) -> str:
    """Decrypt a stored provider API key."""
    try:
        return Fernet(_fernet_key()).decrypt(encrypted_api_key.encode()).decode()
    except InvalidToken as exc:
        raise ImproperlyConfigured("AI provider API key could not be decrypted.") from exc
