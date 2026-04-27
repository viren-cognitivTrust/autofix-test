"""Numeric and string utilities used by reporting and ETL-style pipelines."""

from __future__ import annotations

import math
import re
from collections.abc import Iterable
from typing import Any, TypeVar

T = TypeVar("T")


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def moving_average(values: Iterable[float], window: int) -> list[float]:
    seq = list(values)
    if window <= 0:
        raise ValueError("window must be positive")
    if len(seq) < window:
        return []
    out: list[float] = []
    s = sum(seq[:window])
    out.append(s / window)
    for i in range(window, len(seq)):
        s += seq[i] - seq[i - window]
        out.append(s / window)
    return out


_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def slugify(label: str) -> str:
    raw = label.strip().lower()
    raw = re.sub(r"\s+", "-", raw)
    raw = re.sub(r"[^a-z0-9-]", "", raw)
    if not _SLUG_RE.match(raw):
        return "item"
    return raw


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance (kilometers) between two WGS84 points."""
    r_km = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    h = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r_km * math.asin(math.sqrt(clamp(h, 0.0, 1.0)))


def chunk_list(items: list[T], size: int) -> list[list[T]]:
    if size <= 0:
        raise ValueError("chunk size must be positive")
    return [items[i : i + size] for i in range(0, len(items), size)]


def stable_hash_hex(parts: list[str]) -> str:
    import hashlib

    joined = "|".join(parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


class RollingStats:
    def __init__(self, window: int) -> None:
        self.window = window
        self._buf: list[float] = []

    def push(self, x: float) -> float | None:
        self._buf.append(x)
        if len(self._buf) > self.window:
            self._buf.pop(0)
        if len(self._buf) < self.window:
            return None
        return sum(self._buf) / len(self._buf)


def percentile(sorted_values: list[float], p: float) -> float:
    if not sorted_values:
        raise ValueError("empty")
    if not 0.0 <= p <= 1.0:
        raise ValueError("p must be in [0,1]")
    idx = int(round(p * (len(sorted_values) - 1)))
    return sorted_values[idx]


def deep_merge(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    out = dict(left)
    for k, v in right.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def invert_mapping(m: dict[str, str]) -> dict[str, str]:
    return {v: k for k, v in m.items()}
