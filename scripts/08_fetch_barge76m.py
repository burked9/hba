#!/usr/bin/env python3
"""
Download the archived external website `homepage.eircom.net/~barge76m/`
(History of 76M + 9 voyage photo albums + 97 full-size JPEGs) from the
Wayback Machine using raw_archive/cdx/barge76m_cdx.json.

Saves:
  - Raw HTML into raw_archive/external_sites/barge76m/
  - Clean full-res photos into content/images/vessels/barge76m/<album-slug>/
  - Structured manifest into raw_archive/external_sites/barge76m/manifest.json
"""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CDX_PATH = BASE_DIR / "raw_archive" / "cdx" / "barge76m_cdx.json"
RAW_OUT = BASE_DIR / "raw_archive" / "external_sites" / "barge76m"
IMG_OUT = BASE_DIR / "content" / "images" / "vessels" / "barge76m"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-IE,en;q=0.9",
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def fetch_url(url: str, max_retries: int = 5, base_delay: float = 5.0) -> bytes:
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504):
                ra = e.headers.get("Retry-After") if e.headers else None
                wait = min(int(ra) + 3, 180) if (ra and ra.isdigit()) else min(base_delay * (2 ** attempt) + 10.0, 120.0)
                print(f"  [HTTP {e.code}] Rate limited on {url}, waiting {wait:.1f}s...")
                time.sleep(wait)
            else:
                raise
        except Exception as e:
            wait = min(base_delay * (2 ** attempt) + 3.0, 90.0)
            print(f"  [Error: {e}] Retrying in {wait:.1f}s...")
            time.sleep(wait)
    raise RuntimeError(f"Failed to fetch {url} after {max_retries} attempts")


def main():
    RAW_OUT.mkdir(parents=True, exist_ok=True)
    IMG_OUT.mkdir(parents=True, exist_ok=True)

    rows = json.loads(CDX_PATH.read_text(encoding="utf-8"))[1:]
    queue = []
    seen_paths = set()

    for ts, orig, mime, code, length in rows:
        rel = urllib.parse.unquote(urllib.parse.urlparse(orig).path).replace("/~barge76m/", "").strip("/")
        if rel == "":
            continue  # covered by index.html
        if rel in seen_paths:
            continue
        if rel in ("index.html", "history.html") or rel.endswith("/caption.html") or rel.endswith("/thumbnails.html"):
            seen_paths.add(rel)
            parts = rel.split("/")
            if len(parts) == 1:
                dest = RAW_OUT / parts[0]
            else:
                dest = RAW_OUT / slugify(parts[0]) / parts[1]
            queue.append(("html", ts, orig, rel, dest))
        elif rel == "Marina Limerick.jpg" or ("/images/" in rel and mime == "image/jpeg"):
            seen_paths.add(rel)
            parts = rel.split("/")
            if len(parts) == 1:
                dest = IMG_OUT / f"{slugify(Path(parts[0]).stem)}.jpg"
            else:
                album_slug = slugify(parts[0])
                fname = f"{slugify(Path(parts[-1]).stem)}.jpg"
                dest = IMG_OUT / album_slug / fname
            queue.append(("image", ts, orig, rel, dest))

    print(f"Queued {len(queue)} files from homepage.eircom.net/~barge76m/ (HTML + full-size JPEGs).")
    manifest = []
    downloaded = 0
    skipped = 0
    failed = 0

    for idx, (kind, ts, orig, rel, dest) in enumerate(queue, 1):
        dest.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "kind": kind,
            "timestamp": ts,
            "original_url": orig,
            "rel_path": rel,
            "local_path": str(dest.relative_to(BASE_DIR)),
        }
        if dest.exists() and dest.stat().st_size > 200:
            skipped += 1
            entry["status"] = "exists"
            manifest.append(entry)
            continue

        # Encode spaces & special chars in original URL path safely for Wayback
        p = urllib.parse.urlparse(orig)
        safe_orig = urllib.parse.urlunparse((
            p.scheme, p.netloc, urllib.parse.quote(urllib.parse.unquote(p.path), safe="/~&"),
            p.params, p.query, p.fragment
        ))
        wb_url = f"https://web.archive.org/web/{ts}id_/{safe_orig}"
        print(f"  [{idx:3d}/{len(queue)}] Downloading {rel}...")
        try:
            raw = fetch_url(wb_url)
            if kind == "html":
                dest.write_text(raw.decode("iso-8859-1", errors="replace"), encoding="utf-8")
            else:
                dest.write_bytes(raw)
            downloaded += 1
            entry["status"] = "downloaded"
            entry["bytes"] = len(raw)
        except Exception as e:
            failed += 1
            entry["status"] = f"failed: {e}"
            print(f"    FAILED {rel}: {e}")
        manifest.append(entry)
        time.sleep(4.2)

    (RAW_OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\n~barge76m download complete! Downloaded: {downloaded}, Skipped: {skipped}, Failed: {failed}")


if __name__ == "__main__":
    main()
