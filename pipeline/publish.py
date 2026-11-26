"""Publishes a finished reel to Instagram (Reels) and the Facebook Page through Meta's Graph API.

    python -m pipeline.publish check                                   # the token: which Page, which IG account
    python -m pipeline.publish post <video> <mp4> <caption.txt> [--ig] [--fb] [--ai-label] [--dry-run]

Credentials (`.env`, never printed): `META_PAGE_TOKEN` (or `META_ACCESS_TOKEN`), a Page token or a user / system-user token that manages the Page (swapped for the Page's token) for the brand's Page with
pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic and instagram_content_publish (a
long-lived one, or a Business Manager system user's). The Page id and the linked Instagram professional account
are read from the token; `META_PAGE_ID` / `META_IG_USER_ID` override them.

Instagram: a REELS container with a resumable upload of the local file (rupload.facebook.com), polled until
FINISHED, then media_publish; the cover is frame 0 (`thumb_offset` 0, CD-21), `share_to_feed` on. Measured in
Nov 2026: the API refused a reel past ~40 s. A 142,8 s upload returned 400 ProcessingFailedError and its container
stayed IN_PROGRESS; the same file cut to 30 s uploaded and FINISHED at once.
Others report the same ~40 s cut-off since Oct 2026. So `post` refuses Instagram for a reel over IG_API_MAX_S unless
`--try-long` is passed: post long reels from the Instagram app or Business Suite. Facebook: the Page Reels endpoint
(video_reels: start, upload, finish) is documented at 3–90 s (Meta's Reels Publishing API, Jun 2026). A longer reel
goes up through the API as a Page video (resumable /videos), not as a reel. Business Suite has no such limit.
`--ai-label` sets `is_ai_generated` on both (Meta's AI disclosure).

Posting is public and can't be undone from here: run it only on the user's go-ahead, after `--dry-run`. Results
(ids, permalinks, time) go to work/<video>/posted.json. No cost to log.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from .env import ROOT, _ENV

API = "v23.0"
GRAPH = f"https://graph.facebook.com/{API}"
TOKEN = _ENV.get("META_PAGE_TOKEN") or _ENV.get("META_ACCESS_TOKEN")
FB_REEL_MAX_S = 90
IG_API_MAX_S = 40  # measured Nov 2026: longer reels failed the Content Publishing API's upload


def _need_token() -> str:
    if not TOKEN:
        raise SystemExit("META_PAGE_TOKEN is not in .env (see the docstring for the permissions it needs)")
    return TOKEN


def _ok(r: requests.Response) -> dict:
    try:
        body = r.json()
    except ValueError:
        body = {"raw": r.text[:300]}
    if not r.ok or (isinstance(body, dict) and "error" in body):
        err = body.get("error", body) if isinstance(body, dict) else body
        raise RuntimeError(f"Meta {r.status_code}: {json.dumps(err)[:600]}")
    return body


def _get(path: str, **params) -> dict:
    return _ok(requests.get(f"{GRAPH}/{path}", params={**params, "access_token": _need_token()}, timeout=60))


def _post(path: str, **data) -> dict:
    return _ok(requests.post(f"{GRAPH}/{path}", data={**data, "access_token": _need_token()}, timeout=120))


def accounts() -> tuple[str, str, str, str]:
    """(page id, page name, ig user id, ig username) from the token, or the .env overrides. A user or system-user
    token is swapped for the Page's own token (from /me/accounts), which the Page and Instagram calls need."""
    global TOKEN
    pages = requests.get(f"{GRAPH}/me/accounts", timeout=60, params={
        "fields": "id,name,access_token,instagram_business_account{id,username}", "access_token": _need_token()}).json()
    data = [d for d in pages.get("data", []) if not _ENV.get("META_PAGE_ID") or d["id"] == _ENV["META_PAGE_ID"]]
    if data:
        me = data[0]
        TOKEN = me["access_token"]
    else:
        me = _get("me", fields="id,name,instagram_business_account{id,username}")
    page_id = _ENV.get("META_PAGE_ID") or me["id"]
    iga = me.get("instagram_business_account") or {}
    ig_id = _ENV.get("META_IG_USER_ID") or iga.get("id", "")
    return page_id, me.get("name", ""), ig_id, iga.get("username", "")


def duration_s(mp4: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def _rupload(url: str, mp4: Path) -> dict:
    size = mp4.stat().st_size
    with open(mp4, "rb") as fh:
        r = requests.post(url, data=fh, timeout=1800, headers={
            "Authorization": f"OAuth {_need_token()}", "offset": "0", "file_size": str(size),
            "Content-Type": "application/octet-stream"})
    return _ok(r)


def post_instagram(ig_id: str, mp4: Path, caption: str, ai_label: bool) -> dict:
    params = {"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true",
              "thumb_offset": "0"}
    if ai_label:
        params["is_ai_generated"] = "true"
    box = _post(f"{ig_id}/media", **params)
    cid = box["id"]
    _rupload(box.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{API}/{cid}", mp4)
    for _ in range(120):  # up to ~10 minutes of processing
        st = _get(cid, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram container {cid}: {st}")
        time.sleep(5)
    else:
        raise RuntimeError(f"Instagram container {cid} still processing after 10 minutes")
    media = _post(f"{ig_id}/media_publish", creation_id=cid)
    info = _get(media["id"], fields="permalink,timestamp")
    return {"container": cid, "media_id": media["id"], **info}


def post_facebook(page_id: str, mp4: Path, caption: str, ai_label: bool) -> dict:
    if duration_s(mp4) <= FB_REEL_MAX_S:
        start = _post(f"{page_id}/video_reels", upload_phase="start")
        vid = start["video_id"]
        _rupload(start.get("upload_url") or f"https://rupload.facebook.com/video-upload/{API}/{vid}", mp4)
        fin = {"video_id": vid, "upload_phase": "finish", "video_state": "PUBLISHED", "description": caption}
        if ai_label:
            fin["is_ai_generated"] = "true"
        _post(f"{page_id}/video_reels", **fin)
        kind = "reel"
    else:
        # Page Reels take 3–90 s; a longer vertical video goes up as a Page video (resumable: start → transfer → finish).
        size = mp4.stat().st_size
        s = _ok(requests.post(f"https://graph-video.facebook.com/{API}/{page_id}/videos", timeout=120,
                              data={"upload_phase": "start", "file_size": str(size), "access_token": _need_token()}))
        sid, vid = s["upload_session_id"], s["video_id"]
        start, end = int(s["start_offset"]), int(s["end_offset"])
        with open(mp4, "rb") as fh:
            while start < end:
                fh.seek(start)
                chunk = fh.read(end - start)
                t = _ok(requests.post(f"https://graph-video.facebook.com/{API}/{page_id}/videos", timeout=600,
                                      data={"upload_phase": "transfer", "upload_session_id": sid,
                                            "start_offset": str(start), "access_token": _need_token()},
                                      files={"video_file_chunk": ("chunk", chunk, "application/octet-stream")}))
                start, end = int(t["start_offset"]), int(t["end_offset"])
        fin = {"upload_phase": "finish", "upload_session_id": sid, "description": caption, "published": "true"}
        if ai_label:
            fin["is_ai_generated"] = "true"
        _ok(requests.post(f"https://graph-video.facebook.com/{API}/{page_id}/videos", timeout=120,
                          data={**fin, "access_token": _need_token()}))
        kind = "video"
    for _ in range(120):
        st = _get(vid, fields="status,permalink_url").get("status", {})
        if st.get("video_status") in ("ready", "upload_complete") and (st.get("publishing_phase") or {}).get("status") in (None, "complete"):
            break
        if st.get("video_status") in ("error", "expired", "upload_failed"):
            raise RuntimeError(f"Facebook video {vid}: {st}")
        time.sleep(5)
    info = _get(vid, fields="permalink_url,created_time")
    return {"video_id": vid, "kind": kind, **info}


def main(argv: list[str]) -> None:
    if not argv or argv[0] not in ("check", "post"):
        raise SystemExit(__doc__)
    if argv[0] == "check":
        page_id, page_name, ig_id, ig_user = accounts()
        print(f"Page: {page_name} ({page_id})")
        print(f"Instagram: @{ig_user} ({ig_id})" if ig_id else "Instagram: no professional account linked to this Page")
        return
    video, mp4, cap = argv[1], ROOT / argv[2], ROOT / argv[3]
    flags = set(argv[4:])
    targets = [t for t in ("ig", "fb") if f"--{t}" in flags] or ["ig", "fb"]
    ai_label = "--ai-label" in flags
    caption = cap.read_text(encoding="utf-8").strip()
    if len(caption) > 2200:
        raise SystemExit(f"caption is {len(caption)} characters; Instagram allows 2.200")
    dur = duration_s(mp4)
    print(f"{video}: {mp4.relative_to(ROOT)} ({dur:.1f} s, {mp4.stat().st_size / 1e6:.1f} MB) → {', '.join(targets)}"
          f"{' · AI label' if ai_label else ''}; caption {len(caption)} characters")
    if "fb" in targets:
        print(f"  Facebook: {'Page reel' if dur <= FB_REEL_MAX_S else 'Page video, not a reel: the Reels API takes ≤ 90 s (Business Suite posts it as a reel)'}")
    if "ig" in targets and dur > IG_API_MAX_S and "--try-long" not in flags:
        raise SystemExit(f"Instagram: {dur:.0f} s is past the ~{IG_API_MAX_S} s the publishing API accepts; "
                         f"post it from the Instagram app or Business Suite, or pass --try-long")
    if "--dry-run" in flags:
        page_id, page_name, ig_id, ig_user = accounts() if TOKEN else ("?", "?", "?", "?")
        print(f"  dry run: would post to Page {page_name} ({page_id}) and @{ig_user} ({ig_id})")
        return
    page_id, page_name, ig_id, ig_user = accounts()
    log_path = ROOT / "work" / video / "posted.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    for t in targets:
        if t == "ig":
            if not ig_id:
                raise SystemExit("no Instagram professional account is linked to this Page")
            res = post_instagram(ig_id, mp4, caption, ai_label)
            print(f"Instagram @{ig_user}: {res.get('permalink')}")
        else:
            res = post_facebook(page_id, mp4, caption, ai_label)
            print(f"Facebook {page_name}: {res.get('permalink_url')}")
        log.append({"target": t, "file": str(mp4.relative_to(ROOT)).replace("\\", "/"), "ai_label": ai_label,
                    "posted_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), **res})
        log_path.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
