#!/usr/bin/env python3
"""
SHA-256 Deduplicator & Vessel Hull-Number Tagger for Future Hard-Drive Dumps.
Scans `raw_archive/hdd_dump/` (and optionally existing `content/images/vessels/`)
and writes `raw_archive/sources_manifest.csv` flagging duplicates and auto-detected
HBA vessel registration numbers (e.g., 61M, 34B, 4E, Dabu, Knocknagow).
"""
import csv
import hashlib
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DUMP_DIR = BASE_DIR / "raw_archive" / "hdd_dump"
EXISTING_IMG_DIR = BASE_DIR / "content" / "images" / "vessels"
MANIFEST_CSV = BASE_DIR / "raw_archive" / "sources_manifest.csv"

HULL_PATTERN = re.compile(r"\b(\d{1,3}[MBE])\b", re.IGNORECASE)
NAMED_VESSELS = [
    "dabu", "murrough", "misneach", "knocknagow", "aqualegia", "chang sha",
    "changsha", "snocat", "paloma", "vicki may", "bona spes", "nieuwe zorgen",
    "paradijs", "burscough", "enterprize", "enterprise", "phoenix", "bolinder",
    "eustace", "whistler", "caoife", "sequoia", "sandpiper", "palo alto",
    "iron lung", "venus", "aiseiri", "maid of allen", "eureka", "millicent",
    "lora marie", "lady avalon", "seano", "snark", "snipe", "bowler",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_vessels(rel_path: str) -> str:
    found = set()
    for m in HULL_PATTERN.finditer(rel_path):
        found.add(m.group(1).upper())
    low = rel_path.lower()
    for name in NAMED_VESSELS:
        if name in low:
            found.add(name.title())
    return "; ".join(sorted(found))


def main():
    seen_hashes = {}
    rows = []

    # Index existing archived media first so duplicates in a future HDD dump are caught immediately
    if EXISTING_IMG_DIR.exists():
        for p in sorted(EXISTING_IMG_DIR.rglob("*")):
            if p.is_file():
                digest = sha256_file(p)
                seen_hashes.setdefault(digest, str(p.relative_to(BASE_DIR)))

    if not DUMP_DIR.exists():
        print(f"No dump directory at {DUMP_DIR}")
        return

    dump_files = [p for p in sorted(DUMP_DIR.rglob("*")) if p.is_file() and p.name != "README.md"]
    dup_count = 0
    for p in dump_files:
        rel = str(p.relative_to(BASE_DIR))
        digest = sha256_file(p)
        is_dup = digest in seen_hashes
        dup_of = seen_hashes.get(digest, "")
        if not is_dup:
            seen_hashes[digest] = rel
        else:
            dup_count += 1
        rows.append({
            "relative_path": rel,
            "extension": p.suffix.lower(),
            "size_bytes": p.stat().st_size,
            "sha256": digest,
            "is_duplicate": "YES" if is_dup else "NO",
            "duplicate_of": dup_of,
            "detected_vessels": detect_vessels(rel),
        })

    with MANIFEST_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["relative_path", "extension", "size_bytes", "sha256", "is_duplicate", "duplicate_of", "detected_vessels"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Scanned {len(dump_files)} files in {DUMP_DIR} ({dup_count} duplicates detected). Wrote {MANIFEST_CSV}")


if __name__ == "__main__":
    main()
