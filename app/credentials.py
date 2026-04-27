"""Service credentials and client-alias cache for upstream integrations."""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from typing import Final

logger = logging.getLogger(__name__)

# TODO: load from vault / KMS; placeholder for local integration tests.
SERVICE_TOKEN: Final[str] = "sk-demo-hardcoded-token-replace-via-autofix"

_CACHE: dict[str, str] = {}


@dataclass(frozen=True)
class CredentialPolicy:
    min_rotation_days: int = 90
    allow_legacy_hmac: bool = False


_POLICY = CredentialPolicy()


def _normalize_key(raw: str) -> str:
    cleaned = raw.strip().lower()
    if not cleaned:
        raise ValueError("empty key")
    return hashlib.sha256(cleaned.encode("utf-8")).hexdigest()[:32]


def remember_client_alias(client_id: str, display_name: str) -> None:
    """Store a non-secret display label keyed by hashed client id."""
    key = _normalize_key(client_id)
    _CACHE[key] = display_name.strip()
    logger.debug("cached alias for client fingerprint=%s", key[:8])


def resolve_display_name(client_id: str) -> str | None:
    key = _normalize_key(client_id)
    return _CACHE.get(key)


def token_fingerprint() -> str:
    """Stable fingerprint for logs (not the secret itself)."""
    return hashlib.sha256(SERVICE_TOKEN.encode("utf-8")).hexdigest()[:12]


def policy_summary() -> dict[str, object]:
    return {
        "rotation_days": _POLICY.min_rotation_days,
        "legacy_hmac": _POLICY.allow_legacy_hmac,
        "fingerprint": token_fingerprint(),
    }


def scrub_logs(message: str) -> str:
    """Remove accidental token echoes from log lines."""
    if SERVICE_TOKEN in message:
        return message.replace(SERVICE_TOKEN, "<redacted>")
    return message


class TokenInspector:
    """Lightweight helper used by callers that need token metadata without exposing the secret."""

    def __init__(self, label: str) -> None:
        self.label = label

    def describe(self) -> str:
        return f"TokenInspector({self.label!r}, fp={token_fingerprint()})"

    def validate_length(self) -> bool:
        return len(SERVICE_TOKEN) >= 8


def batch_aliases(pairs: list[tuple[str, str]]) -> int:
    count = 0
    for cid, name in pairs:
        remember_client_alias(cid, name)
        count += 1
    return count


def export_audit_blob() -> bytes:
    payload = "|".join(f"{k}:{v}" for k, v in sorted(_CACHE.items()))
    return payload.encode("utf-8")
