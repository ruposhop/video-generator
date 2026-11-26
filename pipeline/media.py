"""Sourced media (playbook/05b-sourced-media.md): real logos, photos and stock clips, each with where it came from
and its licence on record, so every real image in a reel can be traced and credited.

    python -m pipeline.media search <video> "<query>" [--logo] [--n 8]     # Wikimedia Commons, thumbnails to look at
    python -m pipeline.media fetch <video> <name> "File:<title>" [--width 2400] [--kind logo|photo] [--author "…"]
                                   [--credit "…"] [--force]
    python -m pipeline.media add <video> <name> <url-or-path> --kind logo|photo|clip --license <licence>
                                 --source <page url> [--author "…"] [--title "…"] [--date YYYY-MM-DD] [--credit "…"] [--force]
    python -m pipeline.media cutout <video> <name> [--dry-run] [--credit "…"] [--force]  # without its background (fal)
    python -m pipeline.media check <video> [--code <studio/src folder>]   # OK / CHECK; exits 1 on errors
    python -m pipeline.media credits <video>                              # short credit lines for the post caption

Run media commands one at a time for a video: they share one record file.

Files go to studio/public/<video>/media/<name>.<ext>; the record to work/<video>/media.json (versioned); the code's
copy (file, kind, credit, size) to studio/src/data/<video>.media.json, so a scene reads its file and credit from the
record instead of retyping them. `search` saves thumbnails to work/<video>/media/candidates/ (not versioned).
Commons serves resized copies in standard widths only, so `--width 2400` comes back 3840 px wide for a larger
original; an original narrower than the width asked for comes whole.

Licences (MED-3): public domain and CC0; CC BY and CC BY-SA (credit on screen while shown; BY-SA photos are never cut
out); Apache, MIT and BSD (logos from a company's own code only); a company's own press or brand kit for its logo
(`press-kit`, logos only); Pexels, Pixabay and Unsplash stock (never for a named person or brand); `own` for
material we made. Anything NC (we are commercial), ND (we crop and grade), GFDL-only or unknown is refused: there is
no override.
"""
from __future__ import annotations

import hashlib
import html
import json
import mimetypes
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import requests

from .env import ROOT

COMMONS = "https://commons.wikimedia.org/w/api.php"
# Wikimedia asks every client for a descriptive User-Agent with a contact.
# Wikimedia asks every client for a User-Agent naming it and its owner: built from brand.json (ASCII only).
_BRAND = json.loads((ROOT / "brand" / "brand.json").read_text(encoding="utf-8"))
_AGENT = re.sub(r"[^A-Za-z0-9]+", "-", _BRAND["name"]).strip("-") or "reel"
UA = {"User-Agent": f"{_AGENT}-studio/1.0 (https://{_BRAND['url'].encode('ascii', 'ignore').decode()})"}
EXTMETA = ("LicenseShortName|License|LicenseUrl|AttributionRequired|Artist|Credit|Restrictions|DateTimeOriginal|"
           "ImageDescription|UsageTerms")
STOCK = {"pexels", "pixabay", "unsplash"}
KIND_WORD = {"photo": "Foto", "logo": "Logo", "clip": "Video"}
CUTOUT_ENDPOINT = "fal-ai/bria/background/remove"
# Credits are set in Hanken Grotesk 36 px (~0.5 em a character): ~46 characters fit across the 866 px safe width.
CREDIT_MAX = 46
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def _paths(video: str) -> tuple[Path, Path, Path]:
    return (ROOT / "work" / video / "media.json", ROOT / "studio" / "public" / video / "media",
            ROOT / "studio" / "src" / "data" / f"{video}.media.json")


def load(video: str) -> dict:
    record = _paths(video)[0]
    return json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}


def save(video: str, items: dict) -> None:
    record, _, data = _paths(video)
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(dict(sorted(items.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    code = {n: {"file": i["file"].split("public/", 1)[1], "kind": i["kind"], "credit": i["credit"],
                "credit_required": i["credit_required"], "width": i.get("width"), "height": i.get("height"),
                "aspect": i.get("aspect")}
            for n, i in sorted(items.items())}
    data.write_text(json.dumps(code, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def licence(code: str, kind: str) -> tuple[str, bool]:
    """(family, attribution required) for an allowed licence; exits for anything else (MED-3)."""
    c = code.lower().strip().replace("_", "-")
    if re.search(r"(^|[- ])(nc|nd|ncsa|ncnd)([- ]|$)|noncommercial|non-commercial|noderiv", c):
        raise SystemExit(f"refused: '{code}' forbids commercial use or adaptation (MED-3)")
    if c in ("pd", "cc0", "cc-zero", "public domain") or c.startswith(("pd-", "pd ", "public domain")):
        return "pd", False
    if c.startswith(("cc-by-sa", "cc by-sa")):
        return "by-sa", True
    if c.startswith(("cc-by", "cc by")):
        return "by", True
    # Software licences on logos taken from a company's own code (Nvidia's current logo on Commons is Apache 2.0):
    # commercial use allowed, notice in the post caption.
    if re.match(r"(apache|mit|bsd)([- ]|$)", c) and "like" not in c:
        if kind != "logo":
            raise SystemExit(f"refused: '{code}' is a software licence, accepted for logos only (MED-3)")
        return "permissive", False
    if c in STOCK:
        if kind == "logo":
            raise SystemExit("refused: a logo comes from the company's own kit, Commons or Simple Icons, not stock (MED-3)")
        return "stock", False
    if c == "press-kit":
        if kind != "logo":
            raise SystemExit("refused: 'press-kit' covers a company's own logo only (MED-3)")
        return "press-kit", False
    if c == "own":
        return "own", False
    raise SystemExit(f"refused: '{code}' is not an allowed licence (public domain, CC0, CC BY, CC BY-SA, press-kit "
                     f"for logos, {', '.join(sorted(STOCK))}, own; MED-3)")


def _text(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value or ""))).strip()


def _credit(kind: str, author: str, short: str, family: str) -> str:
    who = author or "autor desconocido"
    if family == "pd":
        return f"{KIND_WORD[kind]}: {who} · dominio público"
    return f"{KIND_WORD[kind]}: {who} · {short}"


def _size(path: Path) -> tuple[int | None, int | None]:
    if path.suffix.lower() == ".svg":
        return None, None  # vector: any size
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    try:
        w, h = out.splitlines()[0].split(",")[:2]
        return int(w), int(h)
    except (IndexError, ValueError):
        return None, None


def _aspect(path: Path, w: int | None, h: int | None) -> float | None:
    """Width ÷ height: a raster's pixels, a vector's viewBox (or width/height). The record left vectors unsized, so code
    sizing a logo by its box squashed one (Broadcom's SVG has no viewBox, gigantes reel, L-162)."""
    if w and h:
        return round(w / h, 4)
    if path.suffix.lower() != ".svg":
        return None
    text = path.read_text(encoding="utf-8", errors="ignore")[:4000]
    vb = re.search(r'viewBox="\s*([-\d.e]+)[\s,]+([-\d.e]+)[\s,]+([\d.e]+)[\s,]+([\d.e]+)', text)
    if vb:
        return round(float(vb.group(3)) / float(vb.group(4)), 4)
    sw = re.search(r'<svg[^>]*\swidth="([\d.]+)', text)
    sh = re.search(r'<svg[^>]*\sheight="([\d.]+)', text)
    return round(float(sw.group(1)) / float(sh.group(1)), 4) if sw and sh else None


def _download(url: str, dest: Path) -> str:
    """Saves an image or video and returns its media type; refuses anything else."""
    with requests.get(url, headers=UA, stream=True, timeout=120) as r:
        r.raise_for_status()
        mime = r.headers.get("content-type", "").split(";")[0].strip()
        if not mime.startswith(("image/", "video/")):
            raise SystemExit(f"refused: {url} is {mime or 'unknown'}, not an image or video")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("wb") as f:
            for chunk in r.iter_content(1 << 16):
                f.write(chunk)
    return mime


def _ext(mime: str, fallback: str) -> str:
    known = {"image/jpeg": ".jpg", "image/png": ".png", "image/svg+xml": ".svg", "image/webp": ".webp",
             "image/gif": ".gif", "video/mp4": ".mp4", "video/webm": ".webm", "video/quicktime": ".mov"}
    return known.get(mime) or mimetypes.guess_extension(mime) or fallback


def _store(video: str, name: str, tmp: Path, entry: dict) -> dict:
    _, folder, _ = _paths(video)
    dest = folder / f"{name}{tmp.suffix}"
    for old in folder.glob(f"{name}.*"):
        old.unlink()
    shutil.move(str(tmp), dest)
    w, h = _size(dest)
    entry.update(file=dest.relative_to(ROOT).as_posix(), width=w, height=h, aspect=_aspect(dest, w, h), retrieved=date.today().isoformat(),
                 sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    items = load(video)
    items[name] = entry
    save(video, items)
    return entry


def _guard(video: str, name: str, force: bool) -> None:
    if not NAME.match(name):
        raise SystemExit(f"name '{name}': lower-case letters, digits and hyphens only")
    if name in load(video) and not force:
        raise SystemExit(f"'{name}' is already on record for {video}; pass --force to replace it")


def _report(name: str, e: dict) -> None:
    size = f"{e['width']}×{e['height']} px" if e.get("width") else "vector"
    print(f"{name}: {e['file']} ({size})")
    print(f"  licence {e['license']} · credit \"{e['credit']}\"{' (required on screen)' if e['credit_required'] else ''}")
    for key in ("date", "restrictions", "description"):
        if e.get(key):
            print(f"  {key}: {e[key]}")


def _commons(params: dict) -> list[dict]:
    r = requests.get(COMMONS, headers=UA, timeout=60, params={
        "action": "query", "format": "json", "formatversion": 2, "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "iiextmetadatafilter": EXTMETA, **params})
    r.raise_for_status()
    return r.json().get("query", {}).get("pages", [])


def _meta(page: dict) -> dict:
    ii = page["imageinfo"][0]
    return {k: v.get("value", "") for k, v in ii.get("extmetadata", {}).items()}


def search(video: str, query: str, n: int = 8, logo: bool = False) -> None:
    q = f"{query} filetype:{'drawing' if logo else 'bitmap'}"
    pages = _commons({"generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": n, "iiurlwidth": 400})
    pages.sort(key=lambda p: p.get("index", 0))
    out = ROOT / "work" / video / "media" / "candidates"
    out.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(pages, 1):
        if "imageinfo" not in p:
            continue
        ii, md = p["imageinfo"][0], _meta(p)
        code = md.get("License") or md.get("LicenseShortName", "")
        try:
            licence(code, "logo" if logo else "photo")
            ok = "ok"
        except SystemExit:
            ok = "REFUSED"
        part = out / f"{i:02d}-{re.sub(r'[^a-z0-9]+', '-', p['title'][5:].lower())[:50].strip('-')}.part"
        try:
            mime = _download(ii["thumburl"], part)
            # replace(), not rename(): on Windows a rename onto an existing file (a repeated search) fails
            thumb = part.replace(part.with_suffix(_ext(mime, ".jpg")))
        except Exception as ex:  # a missing thumbnail doesn't stop the listing
            thumb = Path(f"(no thumbnail: {type(ex).__name__})")
        print(f"{i:2d}. {p['title']}")
        print(f"    {ii['width']}×{ii['height']} · {md.get('LicenseShortName', '?')} [{ok}] · "
              f"{md.get('DateTimeOriginal', '')[:10] or 'no date'} · {_text(md.get('Artist', ''))[:60] or 'no author'}"
              f"{' · restrictions: ' + md['Restrictions'] if md.get('Restrictions') else ''}")
        print(f"    {_text(md.get('ImageDescription', ''))[:140]}")
        print(f"    thumb {thumb.relative_to(ROOT).as_posix() if thumb.is_absolute() else thumb}")


def fetch(video: str, name: str, title: str, width: int = 2400, author: str | None = None,
          credit: str | None = None, force: bool = False, kind: str | None = None) -> None:
    _guard(video, name, force)
    title = title if title.startswith("File:") else f"File:{title}"
    pages = _commons({"titles": title, "iiurlwidth": width})
    if not pages or "imageinfo" not in pages[0]:
        raise SystemExit(f"not found on Commons: {title}")
    ii, md = pages[0]["imageinfo"][0], _meta(pages[0])
    kind = kind or ("logo" if ii["mime"] == "image/svg+xml" else "photo")
    if kind not in KIND_WORD:
        raise SystemExit(f"--kind must be one of {', '.join(KIND_WORD)}")
    family, required = licence(md.get("License") or md.get("LicenseShortName", ""), kind)
    who = author or _text(md.get("Artist", "")) or _text(md.get("Credit", ""))
    if required and not who:
        raise SystemExit("this licence needs the author's name and Commons gives none: pass --author (MED-3)")
    # SVG stays vector; a raster larger than the width asked for comes as Commons' resized copy.
    url = ii["url"] if kind == "logo" or ii["width"] <= width else ii.get("thumburl", ii["url"])
    tmp = _paths(video)[1] / f".{name}.part"
    mime = _download(url, tmp)
    tmp = tmp.replace(tmp.with_suffix(_ext(mime, ".jpg")))
    short = md.get("LicenseShortName", "")
    entry = _store(video, name, tmp, {
        "kind": kind, "title": title, "source": ii["descriptionurl"], "author": who, "license": short,
        "license_code": md.get("License", ""), "license_url": md.get("LicenseUrl", ""), "family": family,
        "credit": credit or _credit(kind, who, short, family), "credit_required": required,
        "restrictions": md.get("Restrictions", ""), "date": md.get("DateTimeOriginal", "")[:10],
        "description": _text(md.get("ImageDescription", ""))[:240]})
    _report(name, entry)


def add(video: str, name: str, src: str, kind: str, lic: str, source: str, author: str = "", title: str = "",
        when: str = "", credit: str | None = None, force: bool = False) -> None:
    _guard(video, name, force)
    if kind not in KIND_WORD:
        raise SystemExit(f"--kind must be one of {', '.join(KIND_WORD)}")
    family, required = licence(lic, kind)
    if required and not author:
        raise SystemExit("this licence needs the author's name: pass --author (MED-3)")
    tmp = _paths(video)[1] / f".{name}.part"
    if re.match(r"https?://", src):
        mime = _download(src, tmp)
        tmp = tmp.replace(tmp.with_suffix(_ext(mime, Path(src.split("?")[0]).suffix or ".bin")))
    else:
        local = Path(src)
        tmp = tmp.with_suffix(local.suffix.lower())
        tmp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(local, tmp)
    entry = _store(video, name, tmp, {
        "kind": kind, "title": title or name, "source": source, "author": author, "license": lic,
        "license_code": lic.lower(), "license_url": "", "family": family,
        "credit": credit or _credit(kind, author, lic, family),
        "credit_required": required, "restrictions": "", "date": when, "description": ""})
    _report(name, entry)


def cutout(video: str, name: str, dry_run: bool = False, force: bool = False, credit: str | None = None) -> None:
    from . import fal  # only this subcommand spends money
    items = load(video)
    if name not in items:
        raise SystemExit(f"'{name}' is not on record for {video}")
    src = items[name]
    if src["kind"] != "photo" or src["file"].endswith(".svg"):
        raise SystemExit("cut-outs are for raster photos")
    if src["family"] == "by-sa":
        # A cut-out is adapted material, and share-alike would then reach the reel: BY-SA photos stay unmodified.
        raise SystemExit("refused: a CC BY-SA photo is shown unmodified, crop and scale only; find a public-domain, "
                         "CC0 or CC BY photo to cut out (MED-3)")
    cut = f"{name}-cut"
    _guard(video, cut, force)
    cost, _, _, how = fal.estimate(CUTOUT_ENDPOINT, {}, None)
    print(f"[{cut}] {CUTOUT_ENDPOINT} ≈ ${cost:.3f} ({how})")
    if dry_run:
        return
    r = fal.run(CUTOUT_ENDPOINT, {"image_url": fal.data_uri(ROOT / src["file"])}, job=video, asset=cut)
    tmp = _paths(video)[1] / f".{cut}.png"
    fal.download(r["image"]["url"], tmp)
    # A cut-out is an adaptation: the credit says so (CC BY / BY-SA ask for changes to be indicated).
    entry = _store(video, cut, tmp, {**{k: v for k, v in src.items() if k not in ("file", "width", "height", "sha256")},
                                     "derived_from": name, "edits": "recortada",
                                     "credit": credit or f"{src['credit']} · recortada"})
    _report(cut, entry)


def check(video: str, code: str | None = None) -> int:
    items = load(video)
    record, folder, _ = _paths(video)
    if not record.exists() and not folder.exists():
        print(f"ERROR   no media record for '{video}' ({record.relative_to(ROOT).as_posix()}): a typo in the video id, "
              f"or a video with no real logos or photos (then this check doesn't apply)")
        print("CHECK")
        return 1
    errors, warnings = [], []
    on_disk = {p.name for p in folder.glob("*") if p.is_file() and not p.name.startswith(".")} if folder.exists() else set()
    recorded = set()
    for name, e in items.items():
        path = ROOT / e["file"]
        recorded.add(path.name)
        if not path.exists():
            errors.append(f"{name}: {e['file']} is missing (re-fetch it from {e['source']})")
        try:
            licence(e.get("license_code") or e["license"], e["kind"])
        except SystemExit as ex:
            errors.append(f"{name}: {ex}")
        if e["credit_required"] and not e.get("author"):
            errors.append(f"{name}: {e['license']} needs the author in the credit")
        if e["credit_required"] and len(e["credit"]) > CREDIT_MAX:
            warnings.append(f"{name}: credit is {len(e['credit'])} characters (> {CREDIT_MAX} at 36 px across the safe "
                            f"width): shorten it with --credit")
        if e.get("width") and e["kind"] != "logo" and e["width"] < 1080:
            warnings.append(f"{name}: {e['width']} px wide: show it at most {e['width']} px wide on the 1080 frame "
                            f"(less with a push), never full width (MED-6)")
        if "personality" in (e.get("restrictions") or ""):
            warnings.append(f"{name}: Commons marks an identifiable person: identify, never endorse (MED-4)")
        if "trademarked" in (e.get("restrictions") or ""):
            warnings.append(f"{name}: Commons marks a trademark: current version, unaltered, never beside our logo (MED-4)")
    for f in sorted(on_disk - recorded):
        errors.append(f"{folder.relative_to(ROOT).as_posix()}/{f} is not on record: add it with `media add` or delete it")
    # The code folder is usually the video id; pass --code when it isn't (Black Saturday's code is in studio/src/bsat).
    code_dir = ROOT / "studio" / "src" / (code or video)
    if not code_dir.exists():
        warnings.append(f"no code folder {code_dir.relative_to(ROOT).as_posix()}: pass --code <folder> to check the "
                        f"media paths the scenes use")
    for ts in sorted(code_dir.rglob("*.tsx")) if code_dir.exists() else []:
        for m in re.finditer(rf"['\"`]{re.escape(video)}/media/([^'\"`]+)['\"`]", ts.read_text(encoding="utf-8")):
            if Path(m.group(1)).name not in recorded:
                errors.append(f"{ts.relative_to(ROOT).as_posix()}: uses {video}/media/{m.group(1)}, which is not on record")
    for line in errors:
        print("ERROR  ", line)
    for line in warnings:
        print("WARN   ", line)
    required = sum(1 for e in items.values() if e["credit_required"])
    print(f"{len(items)} items on record, {required} with a credit required on screen")
    print("OK" if not errors else "CHECK")
    return 1 if errors else 0


def credits(video: str) -> None:
    """Short lines for the post caption (Instagram allows 2,200 characters); the full record stays in media.json.
    Logos are covered by the trademark line; cut-outs by their source photo's line."""
    items = load(video)
    shown = [e for e in items.values() if e["kind"] != "logo" and "derived_from" not in e]
    if shown:
        print("Imágenes:")
        for e in shown:
            lic = "dominio público" if e["family"] == "pd" else e["license"]
            host = re.sub(r"^https?://(www\.)?", "", e["source"]).split("/")[0]
            host = "Wikimedia Commons" if host == "commons.wikimedia.org" else host
            print(f"· {e['author'] or 'autor desconocido'} ({lic}), {host}")
    if any(e["kind"] == "logo" for e in items.values()):
        print("Las marcas y logotipos pertenecen a sus respectivos dueños; se muestran solo para identificarlos.")


VALUE_FLAGS = {"--n", "--width", "--author", "--credit", "--kind", "--license", "--source", "--title", "--date", "--code"}


def _opt(args: list[str], flag: str, default=None):
    return args[args.index(flag) + 1] if flag in args else default


def _positional(args: list[str]) -> list[str]:
    out, skip = [], False
    for x in args:
        if skip:
            skip = False
        elif x in VALUE_FLAGS:
            skip = True
        elif not x.startswith("--"):
            out.append(x)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("search", "fetch", "add", "cutout", "check", "credits"):
        raise SystemExit(__doc__)
    cmd, pos, force = a[0], _positional(a[1:]), "--force" in a
    needed = {"search": 2, "fetch": 3, "add": 3, "cutout": 2, "check": 1, "credits": 1}[cmd]
    if len(pos) < needed:
        raise SystemExit(__doc__)
    if cmd == "search":
        search(pos[0], pos[1], int(_opt(a, "--n", 8)), "--logo" in a)
    elif cmd == "fetch":
        fetch(pos[0], pos[1], pos[2], int(_opt(a, "--width", 2400)), _opt(a, "--author"), _opt(a, "--credit"), force,
              _opt(a, "--kind"))
    elif cmd == "add":
        if not _opt(a, "--source") or not _opt(a, "--license") or not _opt(a, "--kind"):
            raise SystemExit("add needs --kind, --license and --source (the page you took it from)")
        add(pos[0], pos[1], pos[2], _opt(a, "--kind"), _opt(a, "--license"), _opt(a, "--source"),
            _opt(a, "--author", ""), _opt(a, "--title", ""), _opt(a, "--date", ""), _opt(a, "--credit"), force)
    elif cmd == "cutout":
        cutout(pos[0], pos[1], "--dry-run" in a, force, _opt(a, "--credit"))
    elif cmd == "check":
        sys.exit(check(pos[0], _opt(a, "--code")))
    else:
        credits(pos[0])
