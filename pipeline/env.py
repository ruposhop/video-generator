"""Loads API keys from the project .env without ever printing them."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Windows consoles default to cp1252, which can't print "≈" or "·" (the tools' output crashed or garbled).
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


def _load() -> dict[str, str]:
    values: dict[str, str] = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


_ENV = _load()
ELEVEN_KEY = _ENV["ELEVEN_LABS"]
FAL_KEY = _ENV["FAL_AI"]
# Optional ADMIN-scope fal key: lets the ledger read billed amounts instead of estimates.
FAL_ADMIN = _ENV.get("FAL_ADMIN")
