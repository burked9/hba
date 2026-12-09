# Hard-Drive Dump Intake Folder

Drop future unorganised archival batches here (e.g. `raw_archive/hdd_dump/2026_usb_drive/`).
This folder's contents are `.gitignore`d so multi-gigabyte raw scans and duplicates stay safely backed up in OneDrive/local storage without bloating the GitHub Pages repository.

Run `python3 scripts/ingest_dump.py` after adding files to generate a SHA-256 deduplicated manifest (`raw_archive/sources_manifest.csv`) with automatic hull-number tagging.
