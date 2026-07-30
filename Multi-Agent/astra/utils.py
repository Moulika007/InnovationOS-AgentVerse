"""Utility helpers for ASTRA."""

import re
import time
import uuid
from collections.abc import Iterable
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass(frozen=True)
class TimerResult:
    """Elapsed time measurement."""

    elapsed_ms: float


def new_request_id() -> str:
    """Generate a traceable request identifier."""

    return f"astra-{uuid.uuid4()}"


@contextmanager
def elapsed_timer() -> Iterable[TimerResult]:
    """Measure elapsed time in milliseconds."""

    start = time.perf_counter()
    result = TimerResult(elapsed_ms=0.0)
    try:
        yield result
    finally:
        object.__setattr__(result, "elapsed_ms", round((time.perf_counter() - start) * 1000, 2))


def unique_preserve_order(values: Iterable[str]) -> list[str]:
    """Return unique non-empty strings while preserving first occurrence."""

    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        normalized = value.strip()
        key = normalized.lower()
        if normalized and key not in seen:
            seen.add(key)
            result.append(normalized)
    return result


def split_terms(text: str) -> list[str]:
    """Split text into candidate terms without external NLP dependencies."""

    return re.findall(r"[A-Za-z][A-Za-z0-9+#.-]*(?:\s+[A-Za-z][A-Za-z0-9+#.-]*)?", text)

