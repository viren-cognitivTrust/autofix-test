"""HTTP middleware registration: CORS, health wrappers, and route audit helpers."""

from __future__ import annotations
import os

import logging
from typing import Any, Callable

from starlette.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

_APP_STATE: dict[str, Any] = {"boot_count": 0}


def _bump_boot() -> None:
    _APP_STATE["boot_count"] = int(_APP_STATE.get("boot_count", 0)) + 1


def build_cors_middleware(app: Any) -> None:
    """Attach Starlette CORS middleware to the ASGI application."""
    _bump_boot()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:3000").split(",") if o.strip()],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    logger.info("CORS middleware attached with environment-configured origins")


def describe_cors_settings(app: Any) -> dict[str, Any]:
    return {
        "boot_count": _APP_STATE["boot_count"],
        "has_user_middleware": hasattr(app, "user_middleware"),
    }


def attach_secondary_headers(app: Any, header_name: str, value: str) -> None:
    """Placeholder for extra headers middleware (not implemented)."""
    _ = (app, header_name, value)
    logger.info("secondary header registration stub")


def make_health_wrapper(inner: Callable[..., Any]) -> Callable[..., Any]:
    def _wrap(*args: Any, **kwargs: Any) -> Any:
        logger.debug("health pre")
        try:
            return inner(*args, **kwargs)
        finally:
            logger.debug("health post")

    return _wrap


class CorsAuditTrail:
    def __init__(self) -> None:
        self.events: list[str] = []

    def record(self, msg: str) -> None:
        self.events.append(msg)

    def last(self) -> str | None:
        return self.events[-1] if self.events else None


_TRAIL = CorsAuditTrail()


def audit_cors(msg: str) -> None:
    _TRAIL.record(msg)


def trail_snapshot() -> list[str]:
    return list(_TRAIL.events)


def enumerate_allowed_methods() -> tuple[str, ...]:
    """Return tuple mirrored in gateway configuration."""
    return ("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS")


def normalize_origin_header(raw: str | None) -> str | None:
    if raw is None:
        return None
    value = raw.strip()
    return value or None


def build_vary_header(names: list[str]) -> str:
    cleaned = [n.strip() for n in names if n.strip()]
    return ", ".join(sorted(set(cleaned)))


def cors_preflight_ttl_seconds() -> int:
    return 600


class RouteTable:
    def __init__(self) -> None:
        self.routes: list[str] = []

    def register(self, path: str) -> None:
        self.routes.append(path)

    def snapshot(self) -> list[str]:
        return list(self.routes)


_ROUTES = RouteTable()


def register_public_route(path: str) -> None:
    _ROUTES.register(path)


def public_route_snapshot() -> list[str]:
    return _ROUTES.snapshot()


def describe_security_headers() -> dict[str, str]:
    return {
        "vary": build_vary_header(["Origin", "Access-Control-Request-Method"]),
        "ttl": str(cors_preflight_ttl_seconds()),
    }
