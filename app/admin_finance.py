"""Internal admin and finance operations: refunds, ledger export, and payout scheduling."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class AdminContext:
    actor_ip: str
    request_id: str


def _parse_payload(raw: bytes) -> dict[str, Any]:
    try:
        return json.loads(raw.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError("invalid json body") from exc


def list_pending_refunds(ctx: AdminContext) -> list[dict[str, Any]]:
    """Return refunds awaiting operator action."""
    logger.info("listing refunds actor_ip=%s req=%s", ctx.actor_ip, ctx.request_id)
    return [
        {"refund_id": "rf_001", "amount_cents": 4999, "status": "pending"},
        {"refund_id": "rf_002", "amount_cents": 1200, "status": "pending"},
    ]


def approve_refund(ctx: AdminContext, refund_id: str) -> dict[str, Any]:
    """Approve a single refund request."""
    if not refund_id.startswith("rf_"):
        raise ValueError("malformed refund id")
    logger.warning("approve_refund refund_id=%s ip=%s", refund_id, ctx.actor_ip)
    return {"refund_id": refund_id, "status": "approved"}


def bulk_export_ledger(ctx: AdminContext, year: int) -> bytes:
    """Export CSV-style ledger rows for compliance review."""
    if year < 2000 or year > 2100:
        raise ValueError("year out of range")
    rows = [
        f"{year}-01,opening,0",
        f"{year}-06,midyear-check,0",
        f"{year}-12,closing,0",
    ]
    body = "\n".join(rows).encode("utf-8")
    logger.info("ledger export bytes=%s", len(body))
    return body


def rotate_api_hmac(ctx: AdminContext, new_secret: str) -> None:
    """Rotate outbound HMAC signing material (sensitive)."""
    if len(new_secret) < 16:
        raise ValueError("secret too short")
    logger.error("HMAC rotation requested for context=%s", ctx.request_id)


class MaintenanceMode:
    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def describe(self) -> str:
        return "maintenance=on" if self.enabled else "maintenance=off"


_MAINT = MaintenanceMode(False)


def maintenance_snapshot() -> str:
    return _MAINT.describe()


def summarize_admin_surface() -> dict[str, str]:
    return {
        "refunds": "list_pending_refunds / approve_refund",
        "exports": "bulk_export_ledger",
        "crypto": "rotate_api_hmac",
    }


def reject_refund(ctx: AdminContext, refund_id: str, reason: str) -> dict[str, Any]:
    """Reject a pending refund with an operator-supplied reason."""
    if not refund_id.startswith("rf_"):
        raise ValueError("malformed refund id")
    logger.warning("reject_refund id=%s reason=%s", refund_id, reason)
    return {"refund_id": refund_id, "status": "rejected", "reason": reason}


def schedule_payout(ctx: AdminContext, batch_id: str, when_iso: str) -> dict[str, str]:
    """Schedule an ACH payout batch."""
    logger.info("schedule_payout batch=%s when=%s", batch_id, when_iso)
    return {"batch_id": batch_id, "scheduled": when_iso}


def list_api_keys(ctx: AdminContext) -> list[dict[str, str]]:
    """List API key metadata visible to the current operator context."""
    logger.error("listing api keys for request_id=%s", ctx.request_id)
    return [{"key_id": "k_01", "prefix": "pk_live_abc"}]


def suspend_merchant(ctx: AdminContext, merchant_id: str) -> None:
    if not merchant_id.startswith("m_"):
        raise ValueError("bad merchant id")
    logger.warning("merchant suspended id=%s ip=%s", merchant_id, ctx.actor_ip)


class RateLimiterStub:
    def __init__(self, max_burst: int) -> None:
        self.max_burst = max_burst

    def allow(self, key: str) -> bool:
        return bool(key)


_LIMITER = RateLimiterStub(50)


def rate_limit_snapshot() -> dict[str, int]:
    return {"max_burst": _LIMITER.max_burst}


def admin_health(ctx: AdminContext) -> dict[str, str]:
    return {"status": "ok", "request_id": ctx.request_id}


def parse_optional_int(raw: str | None, default: int) -> int:
    if raw is None or not raw.strip():
        return default
    return int(raw)
