"""
Utility helpers for PulseAI.
"""
import base64
import hashlib
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def generate_run_id() -> str:
    """Generate a unique run ID for agent executions."""
    return str(uuid.uuid4())


def utc_now() -> datetime:
    """Return current UTC datetime."""
    return datetime.now(timezone.utc)


def utc_timestamp() -> float:
    """Return current UTC timestamp as float."""
    return time.time()


def encode_image_to_base64(image_bytes: bytes) -> str:
    """Encode raw image bytes to base64 string."""
    return base64.b64encode(image_bytes).decode("utf-8")


def decode_base64_to_bytes(b64_string: str) -> bytes:
    """Decode base64 string to bytes."""
    return base64.b64decode(b64_string)


def hash_text(text: str) -> str:
    """Return SHA-256 hash of text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a value between min and max."""
    return max(min_val, min(max_val, value))


def pct_change(old: float, new: float) -> float:
    """Calculate percentage change between two values."""
    if old == 0:
        return 0.0
    return ((new - old) / abs(old)) * 100.0


def format_currency(value: float, symbol: str = "$") -> str:
    """Format a float as a currency string."""
    if abs(value) >= 1_000_000_000:
        return f"{symbol}{value / 1_000_000_000:.2f}B"
    if abs(value) >= 1_000_000:
        return f"{symbol}{value / 1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"{symbol}{value / 1_000:.2f}K"
    return f"{symbol}{value:.2f}"


def format_pct(value: float) -> str:
    """Format a float as a percentage string with sign."""
    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.2f}%"


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safe division that returns default when denominator is zero."""
    if denominator == 0:
        return default
    return numerator / denominator


def truncate_text(text: str, max_chars: int = 500) -> str:
    """Truncate text to max_chars, appending ellipsis if needed."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "..."


def flatten_dict(d: Dict[str, Any], parent_key: str = "", sep: str = ".") -> Dict[str, Any]:
    """Flatten a nested dictionary."""
    items: List = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)
