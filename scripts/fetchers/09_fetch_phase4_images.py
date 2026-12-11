#!/usr/bin/env python3
"""
Phase 4 Embedded Photographs Downloader & Organizer:
1. Scans all 400+ Phase 4 Joomla HTML articles (News, Event Photo Galleries, Memories,
   Publications, Resources, About Us) to extract every referenced <img> tag.
2. Resolves each image against raw_archive/cdx/cdx_assets.json.
3. Deduplicates by SHA-256 hash against existing content/images/vessels/ (never duplicating
   a photo we already downloaded in Phases 1-3).
4. Saves unique Phase 4 photos neatly organized by section:
       content/images/archive/<section>/<clean-slug>.<ext>
   where <section> is one of: memories, publications, resources, photos, news, general.
5. Updates content/data/media_manifest.json with exact original_path -> local_url mappings
   AND writes content/data/phase4_media_report.json for transparent QA verification.
"""
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
CMS_ART_DIR = BASE_DIR / "raw_archive" / "cms_articles"
CDX_ASSETS_PATH = BASE_DIR / "raw_archive" / "cdx" / "cdx_assets.json"
MANIFEST_PATH = BASE_DIR / "content" / "data" / "media_manifest.json"
REPORT_PATH = BASE_DIR / "content" / "data" / "phase4_media_report.json"
VESSEL_IMG_DIR = BASE_DIR / "content" / "images" / "vessels"
ARCHIVE_IMG_DIR = BASE_DIR / "content" / "images" / "archive"

ITEMID_TO_SECTION = {
    "74": "memories",
    "42": "publications",
    "78": "resources",
    "43": "photos",
    "35": "news",
    "57": "about",
}

SKIP_IMG_SUBSTRS = (
    "pdf_button", "printButton", "emailButton", "arrow.png", "logo.png",
    "weblink.png", "con_info.png", "M_images/indent", "blank.png", "spacer",
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    "Accept-Language": "en-IE,en;q=0.9",
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def clean_filename(norm_path: str) -> str:
    rel = norm_path
    for prefix in ["/cms/images/stories/", "/cms/images/", "/images/", "/hbasitespring2007/"]:
        if rel.startswith(prefix):
            rel = rel[len(prefix):]
            break
    p = Path(rel)
    ext = p.suffix.lower() or ".jpg"
    if ext not in (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"):
        ext = ".jpg"
    stem = str(p.with_suffix(""))
    clean_stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
    if len(clean_stem) > 100:
        h = hashlib.md5(stem.encode()).hexdigest()[:8]
        clean_stem = clean_stem[:90] + "-" + h
    return f"{clean_stem or 'image'}{ext}"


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
    ARCHIVE_IMG_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    lookup = manifest.setdefault("lookup", {})

    # Index SHA-256 hashes of all existing local images so we never duplicate bytes
    hash_to_relurl = {}
    for folder, prefix in [(VESSEL_IMG_DIR, "/images/vessels"), (ARCHIVE_IMG_DIR, "/images/archive")]:
        if folder.exists():
            for fp in folder.rglob("*"):
                if fp.is_file() and fp.suffix.lower() in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
                    rel_sub = fp.relative_to(folder).as_posix()
                    hash_to_relurl[sha256_bytes(fp.read_bytes())] = f"{prefix}/{rel_sub}"

    # Build CDX lookup (norm_path -> latest (ts, orig_url)) + basename fallback
    cdx_rows = json.loads(CDX_ASSETS_PATH.read_text(encoding="utf-8"))[1:]
    cdx_by_path = {}
    cdx_by_name = {}
    for row in cdx_rows:
        ts, orig, mime = row[1], row[2], row[3]
        if "image" not in mime.lower():
            continue
        norm_p = urllib.parse.unquote(urllib.parse.urlparse(orig).path).lower().replace("//", "/")
        if norm_p not in cdx_by_path or ts > cdx_by_path[norm_p][0]:
            cdx_by_path[norm_p] = (ts, orig)
        bname = Path(norm_p).name
        if bname not in cdx_by_name or ts > cdx_by_name[bname][0]:
            cdx_by_name[bname] = (ts, orig)

    # Scan all Phase 4 HTML articles (Itemid != 64)
    needed = {}  # norm_p -> {section, articles[], cdx}
    missing_from_cdx = {}
    article_stats = {}

    for hf in sorted(CMS_ART_DIR.glob("item_*_id_*.html")):
        if hf.name.startswith("item_64_"):
            continue
        itemid = hf.name.split("_")[1]
        section = ITEMID_TO_SECTION.get(itemid, "general")
        soup = BeautifulSoup(hf.read_text(encoding="utf-8", errors="replace"), "html.parser")
        main_div = soup.select_one("div.main-left-only") or soup
        imgs_in_art = []
        for img in main_div.find_all("img"):
            src = (img.get("src") or "").strip()
            if not src or any(s in src for s in SKIP_IMG_SUBSTRS):
                continue
            p = urllib.parse.unquote(urllib.parse.urlparse(src).path).lower().replace("//", "/")
            if not p.startswith("/"):
                p = "/cms/" + p.lstrip("/")
            imgs_in_art.append(p)
            if p in lookup:
                continue
            cdx_hit = cdx_by_path.get(p) or cdx_by_name.get(Path(p).name)
            if cdx_hit:
                if p not in needed:
                    needed[p] = {"section": section, "articles": [hf.name], "cdx": cdx_hit}
                else:
                    if hf.name not in needed[p]["articles"]:
                        needed[p]["articles"].append(hf.name)
            else:
                missing_from_cdx.setdefault(p, []).append(hf.name)
        article_stats[hf.name] = {"section": section, "img_refs": len(imgs_in_art)}

    print(f"Phase 4 articles scanned: {len(article_stats)}")
    print(f"New images to download from Wayback: {len(needed)}")
    print(f"Images never captured by Wayback CDX: {len(missing_from_cdx)}")

    downloaded = 0
    deduped = 0
    skipped = 0
    failed = []

    items = sorted(needed.items())
    for idx, (norm_p, info) in enumerate(items, 1):
        section = info["section"]
        ts, orig = info["cdx"]
        fname = clean_filename(norm_p)
        sec_dir = ARCHIVE_IMG_DIR / section
        sec_dir.mkdir(parents=True, exist_ok=True)
        dest = sec_dir / fname
        rel_url = f"/images/archive/{section}/{fname}"

        if dest.exists() and dest.stat().st_size > 200:
            lookup[norm_p] = rel_url
            skipped += 1
            continue

        # Safely percent-encode path for Wayback
        up = urllib.parse.urlparse(orig)
        safe_orig = urllib.parse.urlunparse((
            up.scheme, up.netloc, urllib.parse.quote(urllib.parse.unquote(up.path), safe="/~&"),
            up.params, up.query, up.fragment
        ))
        wb_url = f"https://web.archive.org/web/{ts}id_/{safe_orig}"
        print(f"  [{idx:4d}/{len(items)}] [{section:12s}] {fname}...")
        try:
            raw = fetch_url(wb_url)
            if len(raw) < 100 or raw[:20].lstrip().lower().startswith(b"<html"):
                raise ValueError(f"Non-image or tiny response ({len(raw)} bytes)")
            digest = sha256_bytes(raw)
            if digest in hash_to_relurl:
                lookup[norm_p] = hash_to_relurl[digest]
                deduped += 1
            else:
                dest.write_bytes(raw)
                hash_to_relurl[digest] = rel_url
                lookup[norm_p] = rel_url
                downloaded += 1
        except Exception as e:
            print(f"    FAILED {norm_p}: {e}")
            failed.append({"path": norm_p, "url": orig, "error": str(e), "articles": info["articles"]})

        # Checkpoint manifest every 25 images so progress is always persisted
        if idx % 25 == 0:
            MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        time.sleep(4.2)

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    report = {
        "total_phase4_articles_scanned": len(article_stats),
        "downloaded_new_unique": downloaded,
        "deduplicated_against_existing": deduped,
        "skipped_already_on_disk": skipped,
        "failed_count": len(failed),
        "missing_from_wayback_cdx_count": len(missing_from_cdx),
        "failed": failed,
        "missing_from_wayback_cdx": missing_from_cdx,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        f"\nPhase 4 image download complete! New: {downloaded}, Deduplicated: {deduped}, "
        f"Skipped: {skipped}, Failed: {len(failed)}, Missing in CDX: {len(missing_from_cdx)}"
    )


if __name__ == "__main__":
    main()
