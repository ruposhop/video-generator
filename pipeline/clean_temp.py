"""Deletes the render leftovers Remotion strands in the system Temp folder (L-221).

    python -m pipeline.clean_temp              # delete the leftovers no render can still be using
    python -m pipeline.clean_temp --dry-run    # list what would go, delete nothing
    python -m pipeline.clean_temp --minutes 360  # also keep anything changed in the last 6 hours (default 30)
    python -m pipeline.clean_temp --hook       # what .claude/settings.json runs after every Bash/PowerShell call: reads
                                               # the call on stdin and cleans only after a render, a still or a census

Every `npx remotion render` and `npx remotion still`, and every census of pipeline.text_load, bundles studio/ into
%TEMP%/remotion-webpack-bundle-* with a full copy of studio/public (1,1 GB and 818 files on 2026-11-04), plus a
remotion-v4.*-assets* working folder. Remotion deletes them on exit, but its deleteDirectory swallows errors and on
Windows the delete fails (files still held open), so they piled up: 278 bundles, ~220 GB in nine days.

Only those two kinds of folder are touched; everything else in Temp (claude/, other tools' files) is left alone. A
folder stays while a render may still be using it: when it was made after a Remotion process that is still running
started (a render, a still or a census, in any session), or when anything in it changed in the last --minutes, a margin
for a render starting between the process check and the delete. Processes running for over a day are ignored, so a
Remotion Studio left open doesn't stop the cleanup. A busy build makes ~27 bundles an hour (patron, 2026-11-04), so the
margin is short. In hook mode the summary goes to renders/clean_temp.log.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TEMP = Path(tempfile.gettempdir())
LOG = Path(__file__).resolve().parent.parent / "renders" / "clean_temp.log"
LOCK = LOG.with_suffix(".lock")  # parallel builders finish renders together; one cleanup at a time is enough
KINDS = re.compile(r"^(remotion-webpack-bundle-|remotion-v\d+\.\d+\.\d+-)")
BUNDLES = re.compile(r"remotion\s+(render|still|benchmark)|pipeline\.text_load|text-census", re.I)  # calls that bundle
REMOTION = re.compile(r"remotion|text-census", re.I)  # command lines of a render's node, Chrome and compositor processes
PROCESSES = ("Get-CimInstance Win32_Process -Filter \"Name='node.exe' OR Name='chrome-headless-shell.exe' OR "
             "Name='remotion.exe'\" | Where-Object { $_.CreationDate } | ForEach-Object { [pscustomobject]@{"
             "start = ([DateTimeOffset]$_.CreationDate).ToUnixTimeSeconds(); cmd = $_.CommandLine } } "
             "| ConvertTo-Json -Compress")
DAY = 86400


def running_since() -> float | None:
    """Start of the oldest Remotion process still running (under a day old), or None when none is."""
    out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PROCESSES],
                         capture_output=True, text=True, timeout=60, check=True).stdout.strip()
    procs = json.loads(out) if out else []
    procs = [procs] if isinstance(procs, dict) else procs
    starts = [p["start"] for p in procs if REMOTION.search(p.get("cmd") or "") and time.time() - p["start"] < DAY]
    return min(starts, default=None)


def last_change(d: Path) -> float:
    with os.scandir(d) as entries:
        return max([d.stat().st_mtime] + [e.stat(follow_symlinks=False).st_mtime for e in entries])


def size(d: Path) -> int:
    total = 0
    for root, _, files in os.walk(d):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def _writable(func, path, _exc) -> None:
    """Read-only files refuse to go until their attribute is cleared."""
    os.chmod(path, 0o666)
    func(path)


def clean(minutes: float, dry: bool) -> str:
    now = time.time()
    try:
        since = running_since()
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        print(f"couldn't read the process list ({e}); keeping by age only", file=sys.stderr)
        since = None
    gone = kept = freed = 0
    for d in sorted(p for p in TEMP.iterdir() if KINDS.match(p.name) and p.is_dir()):
        try:
            st, changed = d.stat(), last_change(d)
        except FileNotFoundError:
            continue  # another cleanup got there first
        born = getattr(st, "st_birthtime", st.st_ctime)
        if now - changed < minutes * 60 or (since is not None and born >= since - 60):
            kept += 1
            continue
        n = size(d)
        if dry:
            print(f"would delete {d.name}  {n / 1e9:.2f} GB  changed {(now - changed) / 3600:.1f} h ago")
        else:
            try:
                shutil.rmtree(d, onexc=_writable)
            except FileNotFoundError:
                continue  # deleted under us: not ours to count
            except OSError as e:
                print(f"partly deleted {d.name} (a file is still open): {e}", file=sys.stderr)
                continue
        gone += 1
        freed += n
    busy = f", a Remotion process running since {time.strftime('%H:%M', time.localtime(since))}" if since else ""
    return (f"{'would delete' if dry else 'deleted'} {gone} folders ({freed / 1e9:.1f} GB); "
            f"kept {kept} that may still be in use (changed in the last {minutes:g} min{busy})")


if __name__ == "__main__":
    minutes = float(sys.argv[sys.argv.index("--minutes") + 1]) if "--minutes" in sys.argv else 30
    if "--hook" in sys.argv:
        try:
            call = json.load(sys.stdin)
        except ValueError:
            sys.exit(0)
        if not BUNDLES.search((call.get("tool_input") or {}).get("command") or ""):
            sys.exit(0)
        LOG.parent.mkdir(exist_ok=True)
        try:
            os.close(os.open(LOCK, os.O_CREAT | os.O_EXCL))
        except FileExistsError:
            if time.time() - LOCK.stat().st_mtime < 900:
                sys.exit(0)  # another cleanup is running; a lock older than 15 min is left from a crash
            LOCK.touch()
        try:
            summary = clean(minutes, dry=False)
        finally:
            LOCK.unlink(missing_ok=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {summary}\n")
    else:
        print(clean(minutes, dry="--dry-run" in sys.argv))
