"""Append-only cost ledger: one JSON line per paid API call.

cost_basis says how the number was obtained:
  billed    - the provider's own billing record for this request
  credits   - provider credits consumed, converted at the plan's price per credit
  estimate  - list price x units, used only when neither of the above is available
"""
import json
import sys
import threading
from collections import defaultdict
from datetime import datetime, timezone

from .env import ROOT

LEDGER = ROOT / "costs" / "ledger.jsonl"
# Paid calls run in parallel (narration of all acts, shots, effects): one writer at a time keeps lines whole.
_LOCK = threading.Lock()


def record(*, provider: str, operation: str, model: str, units: float, unit: str,
           cost_usd: float | None, cost_basis: str, job: str, asset: str,
           request_id: str | None = None, extra: dict | None = None) -> dict:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "provider": provider,
        "operation": operation,
        "model": model,
        "units": units,
        "unit": unit,
        "cost_usd": None if cost_usd is None else round(cost_usd, 5),
        "cost_basis": cost_basis,
        "job": job,
        "asset": asset,
        "request_id": request_id,
        **({"extra": extra} if extra else {}),
    }
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def entries(job: str | None = None) -> list[dict]:
    if not LEDGER.exists():
        return []
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in rows if job is None or r["job"] == job]


def summary(job: str | None = None) -> str:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in entries(job):
        groups[(r["provider"], r["operation"], r["model"])].append(r)
    lines = [f"{'provider':<11} {'operation':<14} {'model':<44} {'calls':>5} {'units':>10} {'usd':>9}  basis"]
    total = 0.0
    for (prov, op, model), rows in sorted(groups.items()):
        usd = sum(r["cost_usd"] or 0 for r in rows)
        total += usd
        units = sum(r["units"] for r in rows)
        bases = ",".join(sorted({r["cost_basis"] for r in rows}))
        lines.append(f"{prov:<11} {op:<14} {model[:44]:<44} {len(rows):>5} {units:>10.1f} {usd:>9.4f}  {bases} ({rows[0]['unit']})")
    lines.append(f"{'TOTAL':<77} {total:>9.4f}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(summary(sys.argv[1] if len(sys.argv) > 1 else None))
