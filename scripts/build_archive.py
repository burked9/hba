#!/usr/bin/env python3
"""
Master Archive Builder for the Heritage Boat Association Digital Archive.
Reads immutable raw Wayback HTML captures from `raw_archive/` and generates:
1. All 105 canonical Joomla Vessel, Boatyard & Photo pages (`Template: vessel_detail`)
   with natural hull sorting, enriched Technical Specifications, Lightbox2 galleries,
   Prev/Next vessel links, Edition Switchers, and SEO/Open Graph summaries.
2. Fast 480px web thumbnails (`content/images/thumbs/`) via Pillow.
3. All 32 early 2004-2007 static HTML vessel pages + all 42 WordPress 2020-2026 pages
   organized inside a clean Archival Snapshots sub-drawer (`/archive/snapshots/`).
4. Master JSON registry (`content/data/vessels_registry.json`), full-text search index
   (`content/data/search_index.json`), and searchable homepage Roll Call table
   (`theme/templates/vessels_table.html`).
"""
import html as html_lib
import json
import re
import urllib.parse
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
CMS_CAT_DIR = BASE_DIR / "raw_archive" / "cms_categories"
CMS_ART_DIR = BASE_DIR / "raw_archive" / "cms_articles"
STATIC_DIR = BASE_DIR / "raw_archive" / "static_2004_2007"
WP_DIR = BASE_DIR / "raw_archive" / "wp_2020_2026"
CDX_HTML_PATH = BASE_DIR / "raw_archive" / "cdx" / "cdx_html.json"
MEDIA_MAP_PATH = BASE_DIR / "content" / "data" / "media_manifest.json"

VESSELS_ARCHIVE_DIR = BASE_DIR / "content" / "archive" / "vessels"
SNAPSHOTS_DIR = BASE_DIR / "content" / "archive" / "snapshots"
DATA_DIR = BASE_DIR / "content" / "data"
IMG_VESSELS_DIR = BASE_DIR / "content" / "images" / "vessels"
THUMBS_DIR = BASE_DIR / "content" / "images" / "thumbs"

CATEGORIES = [
    (32, "Grand Canal Boats", "grand-canal-boats", "Boats built for the Grand Canal Company in the 1920s and 1930s", "cat32.html"),
    (33, "Bye-Trader Boats", "bye-trader-boats", "Boats originally built as Bye-trader or Hack Boats", "cat_33.html"),
    (34, "Royal Canal Floats", "royal-canal-floats", "Barges known as Floats from the Royal Canal", "cat_34.html"),
    (35, "Steam Boats", "steam-boats", "Steam Barges, Tugs and Yachts from the 19th and 20th century", "cat_35.html"),
    (36, "Wooden Barges and Boats", "wooden-barges-and-boats", "Vessels with timber hulls", "cat_36.html"),
    (41, "Horse Boats", "horse-boats", "Horse drawn boats and lighters", "cat_41.html"),
    (37, "Dutch Motor and Sailing Barges", "dutch-barges", "Barges of the 19th and 20th centuries built in the Netherlands", "cat_37.html"),
    (38, "Other Vessels", "other-vessels", "Passenger Boats, Sand Barges, and other historic craft", "cat_38.html"),
    (39, "Modern Barges and Boats", "modern-barges-and-boats", "Modern vessels considered as exemplars of their style", "cat_39.html"),
    (40, "Boatyards, Boatbuilders and Engines", "boatyards-boatbuilders-and-engines", "Information on Boatyards, Boatbuilders and Engines", "cat_40.html"),
    (42, "Boat Photos", "boat-photos", "Historical Photo Collections of Boats and Barges", "cat_42.html"),
]

# Curated fallback hero photo overrides from our own local archive where a boat page had no photo
HERO_PHOTO_OVERRIDES = {
    "76m": ("/images/vessels/old-barges-regenerated-recent-photos-4-bb-76m-barrow-line-apr-2005-gg-10.jpg", "76M on the Barrow Line, April 2005 (Archival Photo)"),
    "bolinder-display-units-feb-2011": ("/images/vessels/bollinderengine.jpg", "Bolinder semi-diesel engine (Archival Photo)"),
}

BUILDERS_KNOWN = [
    "Ringsend Dockyard Company",
    "Vickers (Ireland) Ltd.",
    "Vickers (Ireland)",
    "Vickers",
    "Ross & Walpole",
    "Liffey Dockyard",
    "Bewley & Webb",
    "Passage Dock Company, Cork",
    "Passage Dock Company",
    "Harland & Wolff",
    "W.J. Yarwood",
    "Hawker Siddeley",
    "John Tyrrell",
    "Tyrrell of Arklow",
    "Dublin Dockyard",
    "C.J. Broom",
    "Boot",
]

ENGINES_KNOWN = [
    ("Bolinder", r"\bBolinder(?:\s+(?:E\s*Type|Type\s*[A-Z0-9]+|semi[- ]diesel|\d{1,3}\s*hp)){0,2}"),
    ("Perkins", r"\bPerkins(?:\s+(?:Sabre|Range|Marine|[A-Z]?\d{2,4}[A-Z]?|\d{1,3}\s*hp)){0,2}"),
    ("Ford", r"\bFord(?:\s+(?:D\b|D[- ]?Series|K[- ]?Series|Lehman|5000|27\d{2}[A-Z]?|\d{1,3}\s*hp)){1,2}"),
    ("Lister", r"\bLister(?:\s+(?:Blackstone|Petter|HRW\d?|JP\d?|FR\d?|JK\d?|CS|\d{1,3}\s*hp)){0,2}"),
    ("Gardner", r"\bGardner(?:\s+(?:[2-8][A-Z]{1,3}|L[XW23]\b|\d{1,3}\s*hp)){0,2}"),
    ("Ailsa Craig", r"\bAilsa\s+Craig(?:\s+(?:RF\d?|RL\d?|\d{1,3}\s*hp)){0,2}"),
    ("Leyland", r"\bLeyland(?:\s+(?:Thornycroft|Tempest|\d{2,3}|\d{1,3}\s*hp)){0,2}"),
    ("Kelvin", r"\bKelvin(?:\s+(?:[JKLRPT]\d?|\d{1,3}\s*hp)){0,2}"),
    ("BMC", r"\bBMC(?:\s+(?:Commander|Captain|\d\.\d\s*L?|\d{1,3}\s*hp)){0,2}"),
    ("Yanmar", r"\bYanmar(?:\s+(?:\d[A-Z]{2,3}\d*|\d{1,3}\s*hp)){0,2}"),
    ("Beta Marine", r"\bBeta\s+Marine(?:\s+\d{2,3}(?:\s*hp)?)?"),
    ("Ruston", r"\bRuston(?:\s+(?:Hornsby|Lister|\d[A-Z]{2,3}|\d{1,3}\s*hp)){0,2}"),
    ("Volvo Penta", r"\bVolvo\s+Penta(?:\s+[A-Z0-9\-]+)?"),
    ("Thornycroft", r"\bThornycroft(?:\s+(?:\d{2,3}|\d{1,3}\s*hp))?"),
    ("Mercedes", r"\bMercedes(?:\s+(?:Benz|OM\s*\d{3}|\d{2,3}\s*hp))?"),
]


def slugify(text: str) -> str:
    s = text.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def natural_vessel_sort_key(reg_number: str, title: str):
    """Sort naturally by leading hull number (e.g., 4B, 31M, 32E, 34M... 79M, 103B), then alphabetically."""
    m = re.match(r"^(?:No\.?\s*|Float\s+No\.?\s*)?(\d+)\s*([A-Za-z]*)", reg_number.strip(), re.I)
    if m:
        return (0, int(m.group(1)), m.group(2).upper(), title.lower())
    return (1, 99999, "", title.lower())


def parse_joomla_date(date_str: str) -> str:
    if not date_str:
        return "2008-09-01"
    cleaned = re.sub(r"Last Updated\s*\(\s*|\s*\)", "", date_str).strip()
    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return "2008-09-01"


def normalize_spec_key(raw_key: str) -> str:
    k = raw_key.lower().replace(":", "").replace(".", "").strip()
    mapping = {
        "reg number": "reg_number",
        "registration number": "reg_number",
        "reg no": "reg_number",
        "previous no's": "former_names",
        "previous nos": "former_names",
        "built by": "built_by",
        "builder": "built_by",
        "designed by": "designer",
        "year": "year_built",
        "year of build": "year_built",
        "built": "year_built",
        "construction": "construction",
        "hull": "construction",
        "length": "length",
        "loa": "length",
        "beam": "beam",
        "payload": "payload",
        "cargo capacity": "payload",
        "draft": "draft",
        "draught": "draft",
        "depth": "draft",
        "current draft": "draft",
        "draft - original": "draft",
        "weighed": "weighed",
        "engine": "engine",
        "engines": "engine",
        "former name": "former_names",
        "former names": "former_names",
        "names": "former_names",
        "name": "boat_name",
        "home base": "home_base",
        "class": "vessel_class",
        "place of origin": "origin",
    }
    return mapping.get(k, re.sub(r"[^a-z0-9]+", "_", k).strip("_"))


def resolve_local_img(src: str, media_lookup: dict) -> str:
    res = media_lookup.get(src)
    if not res:
        parsed = urllib.parse.urlparse(src)
        path = parsed.path
        if not path.startswith("/"):
            for prefix in ["/cms/", "/hbasitespring2007/", "/"]:
                norm = urllib.parse.unquote(prefix + path.lstrip("/")).lower().replace("//", "/")
                if norm in media_lookup:
                    res = media_lookup[norm]
                    break
        if not res:
            norm_path = urllib.parse.unquote(path).lower().replace("//", "/")
            res = media_lookup.get(norm_path, src)
    if res and res.endswith(".php"):
        return "/images/vessels/b-barge-line-up-2003.jpg"
    return res


def static_img(img_path: str) -> str:
    if not img_path:
        return "{static}/images/vessels/b-barge-line-up-2003.jpg"
    if img_path.startswith("{static}"):
        return img_path
    if img_path.startswith("/images/"):
        return "{static}" + img_path
    return img_path


def make_thumbnail(img_rel_path: str, max_width: int = 480) -> str:
    """Generate a fast web-optimized JPEG thumbnail in content/images/thumbs/ via Pillow."""
    if not img_rel_path or not img_rel_path.startswith("/images/vessels/"):
        return img_rel_path
    rel_sub = Path(img_rel_path[len("/images/vessels/"):])
    src_file = IMG_VESSELS_DIR / rel_sub
    if not src_file.exists():
        return img_rel_path
    thumb_rel = rel_sub.with_suffix(".jpg")
    thumb_file = THUMBS_DIR / thumb_rel
    thumb_file.parent.mkdir(parents=True, exist_ok=True)
    if not thumb_file.exists():
        try:
            with Image.open(src_file) as im:
                im = im.convert("RGB")
                if im.width > max_width:
                    ratio = max_width / float(im.width)
                    new_h = max(1, int(im.height * ratio))
                    im = im.resize((max_width, new_h), Image.Resampling.LANCZOS)
                im.save(thumb_file, "JPEG", quality=82, optimize=True)
        except Exception:
            return img_rel_path
    return f"/images/thumbs/{thumb_rel.as_posix()}"


def fix_mojibake(text: str) -> str:
    """Repair occasional UTF-8-decoded-as-latin1 sequences (e.g. 'FÃ¡ilte' -> 'Fáilte')."""
    if not text:
        return text
    if any(tok in text for tok in ("Ã¡", "Ã©", "Ã­", "Ã³", "Ãº", "Ã", "â€", "Â£", "Â©", "Â½", "Â¾", "Â¼")):
        try:
            return text.encode("latin-1").decode("utf-8")
        except Exception:
            pass
    return text


def build_barge76m_companion(vessel_folder: Path) -> tuple[str, int, list]:
    """
    Build:
      1. A concise restored history + CTA block for the 76M main vessel dossier, AND
      2. A dedicated full-width Preserved Skipper Website tribute sub-page at
         content/archive/vessels/grand-canal-boats/76m/barge76m-site/index.md
         with interactive Album Filter Pills and 97 Lightbox2 photographs.
    Returns (summary_md_for_76m, photo_total, photo_records_for_index).
    """
    raw_dir = BASE_DIR / "raw_archive" / "external_sites" / "barge76m"
    img_dir = IMG_VESSELS_DIR / "barge76m"
    if not raw_dir.exists() or not img_dir.exists():
        return "", 0, []

    albums = [
        ("1-flour-delivery", "Flour Delivery", "Flour Delivery — Summer 2003"),
        ("2-battle-bridge", "Battle Bridge", "Battle Bridge — Summer 2003"),
        ("3-trial-bay", "Trial Bay", "Trial Bay — Summer 2003"),
        ("4-ardoyne-enniskillen", "Ardoyne & Enniskillen", "Ardoyne & Enniskillen — Summer 2003"),
        ("5-general-s-quay", "General's Quay", "General's Quay — Summer 2003"),
        ("6-lustybeg", "Lustybeg", "Lustybeg — Summer 2003"),
        ("7-belleek", "Belleek", "Belleek — Summer 2003"),
        ("8-ditty-erne-yacht-club", "Ditty Erne Yacht Club", "Ditty Erne Yacht Club — Summer 2003"),
        ("9-kerry-achill", "Kerry & Achill", "Kerry & Achill — Summer 2003"),
    ]

    def _num_sort(p: Path):
        m = re.search(r"(\d+)$", p.stem)
        return (int(m.group(1)) if m else 9999, p.name)

    sub_url = "/archive/vessels/grand-canal-boats/76m/barge76m-site/index.html"
    photo_records = []
    marina_rel = "/images/vessels/barge76m/marina-limerick.jpg"
    marina_thumb = make_thumbnail(marina_rel)
    if (img_dir / "marina-limerick.jpg").exists():
        photo_records.append({
            "thumb": marina_thumb,
            "full": marina_rel,
            "caption": "76M at Marina Limerick (homepage.eircom.net/~barge76m/ backdrop, 2003)",
            "source_title": "76M — Preserved ~barge76m Website (Lorna Baker)",
            "source_url": sub_url,
            "section": "Preserved Skipper Site",
            "album": "Homepage",
            "year": "2003",
        })

    pill_buttons = []
    all_figs = []
    album_total = 0

    for folder_slug, short_name, full_title in albums:
        a_dir = img_dir / folder_slug
        if not a_dir.exists():
            continue
        imgs = sorted(a_dir.glob("*.jpg"), key=_num_sort)
        if not imgs:
            continue
        album_total += len(imgs)
        pill_buttons.append(
            f'<button type="button" class="album-pill" data-album="{folder_slug}">{html_lib.escape(short_name)} ({len(imgs)})</button>'
        )
        for i_num, imf in enumerate(imgs, 1):
            rel = f"/images/vessels/barge76m/{folder_slug}/{imf.name}"
            thumb = make_thumbnail(rel)
            cap = f"76M — {full_title} (Photo {i_num} of {len(imgs)})"
            safe_cap = html_lib.escape(cap, quote=True)
            all_figs.append(
                f'<figure class="archive-figure" data-album="{folder_slug}">'
                f'<a href="{{static}}{rel}" data-lightbox="barge76m-gallery" data-title="{safe_cap}">'
                f'<img src="{{static}}{thumb}" alt="{safe_cap}" loading="lazy" />'
                f'</a><figcaption><strong>{html_lib.escape(short_name)}</strong> &middot; Photo {i_num}</figcaption></figure>'
            )
            photo_records.append({
                "thumb": thumb,
                "full": rel,
                "caption": cap,
                "source_title": f"76M — ~barge76m ({full_title})",
                "source_url": f"{sub_url}?album={folder_slug}",
                "section": "Preserved Skipper Site",
                "album": short_name,
                "year": "2003",
            })

    # Write dedicated full-width Tribute & Gallery sub-page
    sub_dir = vessel_folder / "barge76m-site"
    sub_dir.mkdir(parents=True, exist_ok=True)
    sub_md = f"""Title: 76M — Preserved Skipper Website (~barge76m, 2001–2004)
Date: 2003-08-01
Slug: archive/vessels/grand-canal-boats/76m/barge76m-site
Save_as: archive/vessels/grand-canal-boats/76m/barge76m-site/index.html
URL: archive/vessels/grand-canal-boats/76m/barge76m-site/index.html
Template: page
Summary: Recovered external website of Grand Canal barge 76M (homepage.eircom.net/~barge76m/), preserving Lorna Baker's June 2001 history and 97 Summer 2003 voyage photographs across 9 Irish waterways albums.

<nav class="breadcrumb" aria-label="Breadcrumb">
  <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> &rsaquo;
  <a href="{{filename}}/archive/vessels/grand-canal-boats/index.md">Grand Canal Boats</a> &rsaquo;
  <a href="{{filename}}/archive/vessels/grand-canal-boats/76m/index.md">76M</a> &rsaquo;
  <span>Preserved Site: ~barge76m</span>
</nav>

<div class="vessel-tabs" role="navigation" aria-label="76M archive views">
  <a href="{{filename}}/archive/vessels/grand-canal-boats/76m/index.md" class="vessel-tab">&larr; Overview &amp; History</a>
  <span class="vessel-tab is-active">Preserved Site: ~barge76m ({len(photo_records)} Photos)</span>
</div>

<div class="tribute-banner">
  <div class="tribute-banner-text">
    <span class="pill-navy">Recovered Skipper Website</span>
    <h2>&ldquo;76M&rsquo;s Website — Summer 2003 in Pictures&rdquo;</h2>
    <p>Originally published by <strong>Lorna Baker</strong> on Eircom&rsquo;s now-retired <code>homepage.eircom.net/~barge76m/</code> (2001&ndash;2004). Recovered in full from Internet Archive snapshots (Nov 2004 &amp; Nov 2024) as a lasting tribute to 76M and her crew.</p>
  </div>
  <figure class="tribute-hero-fig">
    <a href="{{static}}{marina_rel}" data-lightbox="barge76m-gallery" data-title="76M at Marina Limerick (homepage.eircom.net/~barge76m/ backdrop)">
      <img src="{{static}}{marina_thumb}" alt="76M at Marina Limerick" />
    </a>
    <figcaption>Marina Limerick (original site backdrop)</figcaption>
  </figure>
</div>

### 76M&rsquo;s History (Lorna Baker, June 2001)

> The Barge 76M was built for the Grand Canal Company in 1937 at the Ringsend Dockyard Company in Dublin. She is one of the last Barges built in the M series which stopped at 79M. From records available it appears she was half an inch wider than all earlier barges, at 13 feet 2 inches, in an effort to increase cargo space. Subsequently the last 3 Barges were a further inch wider allowing an extra row of Guinness Kegs to be stored.
>
> In the early 1940&rsquo;s the Barge was worked by the Cross-Family from Robertstown. Other Bargemen who worked her at that time included Tommy Bowers and Jack Connolly from Derrymullen. Towards the end of her working life she seemed to have spent time on the Barrow in the hands of the Bolger Family from Graiguenamanagh. The crew then included Jim, John, Lawlor and Seamus Bolger. At one point in the tenure of the Bolger&rsquo;s it seemed that the Barge might be passed on to Matt Smullen and his father, but this never happened.
>
> The Grand Canal&rsquo;s fate as a transport route was sealed in November 1959 with the announcement from CIE of its withdrawal from trading. It closed to trade on 1 January 1960 and according to Canal Records 76M was the last cargo boat to leave Edenderry Harbour.
>
> The Barge was purchased in the early 1980&rsquo;s by the previous owner Captain Jack Bagnall who very carefully converted her over a 14-year period to a beautiful cruising home. Our Family purchased the Barge in 1997 and have travelled as far as Belleek, Killaloe and Edenderry over those years.
>
> For those technically minded the vital statistics are: **Length** 60 feet &middot; **Beam** 13 feet 2 inches &middot; **Depth** 3 feet 8 inches &middot; **Weight** 78 tonnes *(per our bathroom scales!)* &middot; **Engine** 120hp 6 cylinder Ford D series &middot; **Steering** Internal/hydraulic.
>
> — **Lorna Baker, June 2001**

### Summer 2003 Voyage Photo Albums ({album_total} Photographs)

<div class="album-filter-bar" id="albumFilterBar">
  <button type="button" class="album-pill is-active" data-album="all">All Albums ({album_total})</button>
  {"".join(pill_buttons)}
</div>
<p class="filter-count" id="albumFilterCount" style="display:inline-block;margin-bottom:18px;">Showing {album_total} of {album_total} photographs</p>

<div class="photo-gallery-grid is-wide-grid" id="companionPhotoGrid">
{chr(10).join(all_figs)}
</div>

<script src="{{static}}/js/gallery-filter.js" defer></script>
"""
    (sub_dir / "index.md").write_text(sub_md, encoding="utf-8")

    # Concise restored continuation + CTA card for main 76M vessel dossier
    summary_md = f"""<hr id="preserved-barge76m-site" />

### Restored Continuation from 76M&rsquo;s Website (Lorna Baker, June 2001)

*The original HBA CMS entry above truncated the closing paragraphs of Lorna Baker&rsquo;s June 2001 account on `homepage.eircom.net/~barge76m/history.html`. The full ending is preserved verbatim below:*

> Our Family purchased the Barge in 1997 and have travelled as far as Belleek, Killaloe and Edenderry over those years.
>
> For those technically minded the vital statistics are: Length 60 feet, Beam 13 feet 2 inches, Depth 3 feet 8 inches, Weight 78 tonnes *(per our bathroom scales!)*, Engine 120hp 6 cylinder Ford D series, Steering Internal/hydraulic.
>
> — **Lorna Baker, June 2001**

<div class="companion-cta-card">
  <img src="{{static}}{marina_thumb}" alt="76M at Marina Limerick" loading="lazy" />
  <div class="companion-cta-body">
    <span class="pill-navy">Preserved Skipper Website &middot; 97 Photographs</span>
    <h3>Explore 76M&rsquo;s Recovered Website (Summer 2003 in Pictures)</h3>
    <p>Browse all 9 voyage photo albums recovered from <code>homepage.eircom.net/~barge76m/</code> — Flour Delivery, Battle Bridge, Trial Bay, Ardoyne &amp; Enniskillen, General&rsquo;s Quay, Lustybeg, Belleek, Ditty Erne Yacht Club, and Kerry &amp; Achill.</p>
    <a href="{{filename}}/archive/vessels/grand-canal-boats/76m/barge76m-site/index.md" class="btn-primary">Open Full-Width Photo Tribute (97 Photos) &rarr;</a>
  </div>
</div>"""

    return summary_md, len(photo_records), photo_records


def polish_narrative_text(md_text: str) -> str:
    """Non-destructive cleanup of legacy MS Word smart-tag glue & formatting quirks."""
    # Fix Windows-1252 C1 control characters from legacy FrontPage HTML
    c1_map = {
        "\u0091": "‘", "\u0092": "’", "\u0093": "“", "\u0094": "”",
        "\u0096": "–", "\u0097": "—", "\u0085": "…",
    }
    for bad_ch, good_ch in c1_map.items():
        md_text = md_text.replace(bad_ch, good_ch)
    # Fix glued words after hull numbers (e.g. '41Mwas' -> '41M was')
    md_text = re.sub(r"\b(\d{1,3}[MBE])([a-z]{2,})\b", r"\1 \2", md_text)
    # Fix specific known smart-tag glitches
    replacements = {
        "RhodeBridge": "Rhode Bridge",
        "P addy": "Paddy",
        "hand.Peadar": "hand. Peadar",
    }
    for old, new in replacements.items():
        md_text = md_text.replace(old, new)
    # Turn standalone all-caps bold-italic subheadings like ***THE REVIVAL*** into clean #### headings
    # (Skip internal placeholder tokens containing LBTOKEN)
    def _heading_repl(m):
        inner = m.group(1).strip()
        if "LBTOKEN" in inner or "LIGHTBOXBLOCKTOKEN" in inner:
            return m.group(0)
        return f"#### {inner.title()}"

    md_text = re.sub(
        r"^\*{2,3}([A-Z0-9][A-Z0-9\s–\-&']{3,50})\*{2,3}\s*$",
        _heading_repl,
        md_text,
        flags=re.MULTILINE,
    )
    return md_text


def extract_prose_specs(md_body: str, specs: dict) -> dict:
    """Supplement missing Technical Details from prose paragraphs when no table was present."""
    if not specs.get("built_by"):
        for b in BUILDERS_KNOWN:
            if b.lower() in md_body.lower():
                specs["built_by"] = b
                break
    if not specs.get("length"):
        m = re.search(r"(\d{2}\s*(?:ft|'|’)\s*(?:\d{1,2}(?:\.\d+)?\s*(?:ins?|\"|”))?)\s*(?:by|x|×|long)", md_body, re.I)
        if m:
            specs["length"] = " ".join(m.group(1).split())
    if not specs.get("beam"):
        m = re.search(r"(?:beam|by|x|×)\s*(?:of\s+)?(\d{1,2}\s*(?:ft|'|’)\s*\d{0,2}(?:\.\d+)?\s*(?:ins?|\"|”)?)", md_body, re.I)
        if m and ("ft" in m.group(1).lower() or "'" in m.group(1) or "’" in m.group(1)):
            specs["beam"] = " ".join(m.group(1).split())
    if not specs.get("engine"):
        found_engines = []
        for label, pat in ENGINES_KNOWN:
            m = re.search(pat, md_body, re.I)
            if m:
                snippet = " ".join(m.group(0).split()).strip(" ,;-")
                if label.lower() not in " ".join(found_engines).lower():
                    found_engines.append(snippet)
            if len(found_engines) >= 2:
                break
        if found_engines:
            specs["engine"] = " / ".join(found_engines)
    if not specs.get("construction"):
        for mat in ["Riveted Steel", "Riveted Iron", "Swedish iron", "Wrought iron", "Steel", "Timber", "Oak", "Wooden"]:
            if mat.lower() in md_body.lower():
                specs["construction"] = mat.title() if mat.islower() else mat
                break
    return specs


def build_lightbox_figure(img_rel: str, caption: str, group_id: str, use_thumb: bool = False) -> str:
    safe_cap = html_lib.escape(caption or "", quote=True)
    full_src = static_img(img_rel)
    disp_src = static_img(make_thumbnail(img_rel)) if use_thumb else full_src
    cap_html = f"<figcaption>{html_lib.escape(caption)}</figcaption>" if caption else ""
    return (
        f'<figure class="archive-figure">'
        f'<a href="{full_src}" data-lightbox="{group_id}" data-title="{safe_cap}">'
        f'<img src="{disp_src}" alt="{safe_cap}" loading="lazy" />'
        f'</a>{cap_html}</figure>'
    )


def extract_joomla_article(soup: BeautifulSoup, media_lookup: dict, id_to_url: dict, group_id: str, is_photo_gallery: bool = False):
    main_div = soup.select_one("div.main-left-only") or soup
    content_tables = main_div.select("table.contentpaneopen")
    if len(content_tables) < 2:
        return {}, "", None, None, (None, None, [])

    body_table = content_tables[-1]
    create_td = body_table.select_one("td.createdate")
    created_date = create_td.get_text(strip=True) if create_td else None
    if create_td:
        create_td.decompose()

    mod_td = body_table.select_one("td.modifydate")
    modified_date = mod_td.get_text(strip=True) if mod_td else None
    if mod_td:
        mod_td.decompose()

    for toc in body_table.select("table.contenttoc, div.pagenavcounter, span.pagenav, div.pagenavbar"):
        toc.decompose()
    for p in body_table.find_all(["p", "div", "b", "strong"]):
        if p.get_text(strip=True).lower() == "technical details":
            p.decompose()

    specs = {}
    hero_img = None
    hero_caption = None

    # Expanded detection for standard and non-standard Technical Details tables
    spec_markers = ["Technical Details", "Built By", "Reg Number", "Reg. No", "Reg No:", "Year of Build", "LOA", "Names:"]
    for tbl in list(body_table.find_all("table")):
        txt = tbl.get_text()
        hit_count = sum(1 for m in spec_markers if m.lower() in txt.lower())
        has_dims = ("length" in txt.lower() or "loa" in txt.lower()) and ("beam" in txt.lower() or "draft" in txt.lower() or "year" in txt.lower())
        if "technical details" in txt.lower() or hit_count >= 2 or has_dims:
            first_img = tbl.find("img")
            if first_img and first_img.get("src"):
                cand = resolve_local_img(first_img["src"].strip(), media_lookup)
                if cand.startswith("/images/"):
                    hero_img = cand
                    parent_td = first_img.find_parent("td")
                    if parent_td:
                        cap_txt = " ".join(parent_td.get_text().split())
                        hero_caption = cap_txt or first_img.get("alt") or first_img.get("title")
            for tr in tbl.find_all("tr"):
                tds = tr.find_all("td")
                data_tds = [td for td in tds if not td.find("img") and td.get_text(strip=True)]
                if len(data_tds) >= 2:
                    raw_k = " ".join(data_tds[0].get_text().split())
                    raw_v = " / ".join(
                        [" ".join(p.get_text().split()) for p in data_tds[1].find_all("p") if p.get_text(strip=True)]
                    ) or " ".join(data_tds[1].get_text().split())
                    if raw_k and raw_v and len(raw_k) < 40:
                        specs[normalize_spec_key(raw_k)] = raw_v
            tbl.decompose()
            break

    # Collect & normalize all remaining images
    gallery_images = []
    for img in list(body_table.find_all("img")):
        src = img.get("src", "").strip()
        if not src or any(x in src for x in ["pdf_button", "printButton", "emailButton", "arrow.png"]):
            img.decompose()
            continue
        local_src = resolve_local_img(src, media_lookup)
        if not local_src.startswith("/images/"):
            img.decompose()
            continue
        alt = (img.get("title") or img.get("alt") or "").strip()
        if alt.lower().endswith((".jpg", ".gif", ".png")):
            alt = ""
        img["src"] = local_src
        img["alt"] = alt
        gallery_images.append({"src": local_src, "caption": alt})

    # Convert layout tables containing images into placeholder tokens so markdownify won't strip Lightbox HTML
    lightbox_blocks = {}
    token_counter = 0

    for tbl in list(body_table.find_all("table")):
        imgs = tbl.find_all("img")
        if imgs:
            figs = []
            for im in imgs:
                cap = (im.get("alt") or im.get("title") or "").strip()
                figs.append(build_lightbox_figure(im["src"], cap, group_id, use_thumb=(len(imgs) >= 3 or is_photo_gallery)))
            grid_cls = "photo-gallery-grid" if (len(imgs) >= 2 or is_photo_gallery) else "single-photo-wrap"
            token = f"LIGHTBOXBLOCKTOKEN{token_counter}END"
            token_counter += 1
            lightbox_blocks[token] = f'<div class="{grid_cls}">\n' + "\n".join(figs) + "\n</div>"
            p_repl = soup.new_tag("p")
            p_repl.string = token
            tbl.replace_with(p_repl)

    # Also wrap standalone inline images in Lightbox2 figures
    for img in list(body_table.find_all("img")):
        src = img.get("src", "")
        if not src.startswith("/images/"):
            continue
        cap = (img.get("alt") or img.get("title") or "").strip()
        # Promote first inline image to hero sidebar (remove duplicate from top of body on non-gallery pages)
        if hero_img is None:
            hero_img = src
            hero_caption = cap
            if not is_photo_gallery:
                img.decompose()
                continue
        token = f"LIGHTBOXBLOCKTOKEN{token_counter}END"
        token_counter += 1
        lightbox_blocks[token] = build_lightbox_figure(src, cap, group_id, use_thumb=is_photo_gallery)
        p_repl = soup.new_tag("p")
        p_repl.string = token
        img.replace_with(p_repl)

    # Rewrite internal Joomla links to Pelican {filename} links
    for a in body_table.find_all("a"):
        href = a.get("href", "").replace("&amp;", "&")
        if "heritageboatassociation.ie/cms/index.php" in href and "task=view" in href:
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
            aid = qs.get("id", [""])[0]
            if aid.isdigit() and int(aid) in id_to_url:
                a["href"] = "{filename}" + id_to_url[int(aid)].replace("/index.html", "/index.md")

    for tag in body_table.find_all(True):
        if tag.name in ("font", "span") or ":" in tag.name:
            tag.unwrap()

    content_td = body_table.find("td")
    inner_html = content_td.decode_contents() if content_td else str(body_table)
    markdown_body = md(inner_html, heading_style="ATX")
    markdown_body = markdown_body.replace("\xa0", " ")
    markdown_body = polish_narrative_text(markdown_body)
    markdown_body = re.sub(r"\n{3,}", "\n\n", markdown_body).strip()

    # Restore Lightbox HTML blocks cleanly (strip any surrounding bold asterisks from FrontPage/Word)
    for token, block_html in lightbox_blocks.items():
        markdown_body = re.sub(r"\*{0,3}" + re.escape(token) + r"\*{0,3}", f"\n\n{block_html}\n\n", markdown_body)
    markdown_body = re.sub(r"\n{3,}", "\n\n", markdown_body).strip()

    # If this is a dedicated Boat Photos gallery page and figures ended up separate, group consecutive figures into a grid
    if is_photo_gallery and '<figure class="archive-figure">' in markdown_body and 'class="photo-gallery-grid"' not in markdown_body:
        markdown_body = '<div class="photo-gallery-grid">\n' + markdown_body + '\n</div>'

    return specs, markdown_body, created_date, modified_date, (hero_img, hero_caption, gallery_images)


def plain_excerpt(md_text: str, max_len: int = 180) -> str:
    txt = re.sub(r"<[^>]+>", " ", md_text)
    txt = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", txt)
    txt = re.sub(r"[#*_`>|]", " ", txt)
    txt = " ".join(txt.split())
    if len(txt) > max_len:
        txt = txt[:max_len].rsplit(" ", 1)[0] + "..."
    return txt


def main():
    for d in [VESSELS_ARCHIVE_DIR, SNAPSHOTS_DIR, DATA_DIR, THUMBS_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    media_data = json.loads(MEDIA_MAP_PATH.read_text(encoding="utf-8"))
    media_lookup = media_data.get("lookup", {})

    cdx_html = json.loads(CDX_HTML_PATH.read_text(encoding="utf-8"))[1:]
    wb_lookup = {}
    for row in cdx_html:
        ts, orig_url = row[1], row[2]
        if "/cms/" in orig_url and "task=view" in orig_url and "Itemid=64" in orig_url:
            u = orig_url.replace("&amp;", "&")
            if "index2.php" not in u and "limitstart=1" not in u:
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
                aid = qs.get("id", [""])[0].strip()
                if aid.isdigit():
                    aid_int = int(aid)
                    if aid_int not in wb_lookup or ts > wb_lookup[aid_int][0]:
                        wb_lookup[aid_int] = (ts, u)

    # Pass 1: Collect and NATURALLY SORT all 105 canonical items across 11 categories
    cat_entries = {}
    id_to_url = {}
    for cid, cat_name, cat_slug, cat_desc, cat_file in CATEGORIES:
        cpath = (BASE_DIR / "raw_archive" / cat_file) if cat_file == "cat32.html" else (CMS_CAT_DIR / cat_file)
        soup = BeautifulSoup(cpath.read_text(encoding="utf-8"), "html.parser")
        items = []
        for tr in soup.select("tr.sectiontableentry1, tr.sectiontableentry2"):
            tds = tr.find_all("td")
            if len(tds) < 3:
                continue
            d_str = tds[0].get_text(strip=True)
            a = tds[1].find("a")
            if not a:
                continue
            title = " ".join(a.get_text().split())
            href = a.get("href", "").replace("&amp;", "&")
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
            aid = int(qs["id"][0])
            short_title = title.split(" - GCC")[0].split(" - Bye")[0].split(" - Royal")[0].split(" - Steam")[0].split(" - Horse")[0]
            v_slug = slugify(short_title) or f"vessel-{aid}"
            reg_m = re.match(r"^([0-9]+[A-Z]+)", title)
            reg_num = reg_m.group(1) if reg_m else title.split(" - ")[0].strip()
            rel_url = f"/archive/vessels/{cat_slug}/{v_slug}/index.html"
            id_to_url[aid] = rel_url
            items.append({
                "article_id": aid,
                "reg_number": reg_num,
                "title": title,
                "slug": v_slug,
                "listed_date": d_str,
                "category_id": cid,
                "category_name": cat_name,
                "category_slug": cat_slug,
                "url": rel_url,
            })
        # Natural sort by hull number / alphabetical
        items.sort(key=lambda x: natural_vessel_sort_key(x["reg_number"], x["title"]))
        cat_entries[cat_slug] = {
            "id": cid,
            "name": cat_name,
            "slug": cat_slug,
            "description": cat_desc,
            "items": items,
        }

    # Pass 2: Parse all 32 early 2004-2007 static HTML vessel pages
    static_vessel_files = sorted([
        p for p in STATIC_DIR.glob("*vessel*.htm*")
        if p.name not in ("vessels.htm", "vesselb.htm", "HBASiteSpring2007__vessels.htm")
    ] + [
        STATIC_DIR / "bolinderengines.htm",
        STATIC_DIR / "LaganLightersEnquiry.htm",
        STATIC_DIR / "shaneanderson.htm",
        STATIC_DIR / "waxerdunne.htm",
    ])

    early_dir = VESSELS_ARCHIVE_DIR / "early-archive-2004-2007"
    early_dir.mkdir(parents=True, exist_ok=True)
    early_by_reg = {}
    early_records = []
    search_index = []

    for sf in static_vessel_files:
        if not sf.exists():
            continue
        raw_html = sf.read_text(encoding="utf-8", errors="replace")
        soup = BeautifulSoup(raw_html, "html.parser")
        for tag in soup.find_all(["script", "style", "title", "meta", "link"]):
            tag.decompose()
        body_el = soup.find("body") or soup

        eslug = slugify(sf.stem.replace("HBASiteSpring2007__", "spring2007-"))
        lightbox_blocks = {}
        tc = 0
        for img in list(body_el.find_all("img")):
            src = img.get("src", "").strip()
            if not src or any(k in src.lower() for k in ["menubutton", "headerimage", "hbalogo", "ornamental", "spacer", "wiwwwlogo"]):
                img.decompose()
                continue
            resolved = resolve_local_img(src, media_lookup)
            if resolved.startswith("/images/"):
                cap = (img.get("alt") or img.get("title") or Path(resolved).stem.replace("-", " ").title()).strip()
                tok = f"EARLYLBTOKEN{tc}END"
                tc += 1
                lightbox_blocks[tok] = build_lightbox_figure(resolved, cap, f"early-{eslug}", use_thumb=False)
                p_r = soup.new_tag("p")
                p_r.string = tok
                img.replace_with(p_r)
            else:
                note = soup.new_tag("em")
                note.string = f"[Historical image not captured in Internet Archive: {Path(src).name}]"
                img.replace_with(note)

        for p in list(body_el.find_all(["p", "tr"])):
            txt = " ".join(p.get_text().split())
            if txt in (
                "HERITAGE BOAT ASSOCIATION",
                '"Celebrating Ireland\'s Floating Heritage"',
                "Celebrating Ireland's Floating Heritage",
                "HERITAGE BOAT ASSOCIATION \"Celebrating Ireland's Floating Heritage\"",
            ):
                p.decompose()

        for tag_name in ["table", "tbody", "thead", "tfoot", "center", "tr", "td", "th"]:
            for t in list(body_el.find_all(tag_name)):
                t.name = "div"
                t.attrs = {}

        for tag in list(body_el.find_all(True)):
            if tag.name in ("font", "span", "u") or ":" in tag.name:
                tag.unwrap()

        for a in list(body_el.find_all("a")):
            href = (a.get("href") or "").lower()
            if href.endswith(".htm") or href.endswith(".html"):
                if "back to" in a.get_text().lower() or "vessels" in a.get_text().lower():
                    a.decompose()
                else:
                    a.unwrap()

        md_text = md(str(body_el), heading_style="ATX").replace("\xa0", " ")
        md_text = "\n".join(line.rstrip() for line in md_text.splitlines())
        md_text = polish_narrative_text(md_text)
        md_text = re.sub(r"\s*Back to\s*$", "", md_text, flags=re.MULTILINE)
        for tok, bhtml in lightbox_blocks.items():
            md_text = re.sub(r"\*{0,3}" + re.escape(tok) + r"\*{0,3}", f"\n\n{bhtml}\n\n", md_text)
        md_text = re.sub(r"\n{3,}", "\n\n", md_text).strip()

        clean_stem = sf.stem.replace("HBASiteSpring2007__", "Spring 2007: ")
        clean_stem = re.sub(r"^vesselsCMCWp\d{2}(?=\d+[A-Za-z])", "Cool Metal Clear Water: ", clean_stem)
        clean_stem = re.sub(r"^vesselsCMCWp\d+", "Cool Metal Clear Water: ", clean_stem)
        clean_stem = re.sub(r"^vesselsCMCW", "Cool Metal Clear Water: ", clean_stem)
        clean_stem = re.sub(r"^vessels", "Vessel ", clean_stem)
        page_title = clean_stem.replace("Ok", "").replace("ok", "").strip()

        e_dir = early_dir / eslug
        e_dir.mkdir(parents=True, exist_ok=True)
        e_url = f"/archive/vessels/early-archive-2004-2007/{eslug}/index.html"
        summary = plain_excerpt(md_text, 160)

        e_md = f"""Title: {page_title} (2004–2007 Edition)
Date: 2006-01-01
Slug: archive/vessels/early-archive-2004-2007/{eslug}
Save_as: archive/vessels/early-archive-2004-2007/{eslug}/index.html
URL: archive/vessels/early-archive-2004-2007/{eslug}/index.html
Template: page
Summary: {summary}

<nav class="breadcrumb">
  <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> &rsaquo;
  <a href="{{filename}}/archive/snapshots/index.md">Archival Snapshots</a> &rsaquo;
  <a href="{{filename}}/archive/vessels/early-archive-2004-2007/index.md">2004–2007 Static Edition</a>
</nav>

<div class="archival-notice">
  <strong>Earlier Website Edition (2004–2007):</strong> Preserved from the original static HTML version of <code>heritageboatassociation.ie</code> (source file: <code>{sf.name}</code>).
</div>

{md_text}
"""
        (e_dir / "index.md").write_text(e_md, encoding="utf-8")
        early_records.append({"title": page_title, "file": sf.name, "slug": eslug, "url": e_url, "edition": "2007 Book Draft" if "cmcw" in sf.name.lower() or "spring2007" in sf.name.lower() else "2004–2007 Static"})
        search_index.append({
            "title": f"{page_title} (2004–2007 Edition)",
            "reg": page_title,
            "category": "2004–2007 Static Edition",
            "year": "2004–2007",
            "builder": "",
            "engine": "",
            "url": e_url,
            "thumb": "/images/thumbs/b-barge-line-up-2003.jpg",
            "snippet": summary,
            "text": plain_excerpt(md_text, 2000).lower(),
        })

        for key in ["34B", "35M", "39M", "41M", "45M", "47M", "49M", "50M", "52M", "61M", "68M", "71M", "72M", "95B", "4E", "Dabu", "Anchor", "Aqualegia", "Chang", "Misneach", "Knocknagow", "Float"]:
            if key.lower() in sf.name.lower():
                early_by_reg.setdefault(key.lower(), []).append({
                    "label": "Spring 2007 Draft" if "spring2007" in sf.name.lower() else ("2006 Book Draft" if "cmcw" in sf.name.lower() else "2004 Static Edition"),
                    "title": page_title,
                    "file": sf.name,
                    "url": e_url,
                })

    # Pass 3: Parse WordPress 2020-2026 VESSEL & GRID pages only (separating substantive pages from raw stubs/duplicates)
    wp_out_dir = VESSELS_ARCHIVE_DIR / "wordpress-2020-2026"
    if wp_out_dir.exists():
        import shutil
        shutil.rmtree(wp_out_dir)
    wp_out_dir.mkdir(parents=True, exist_ok=True)
    local_vessel_imgs = sorted(p.name for p in IMG_VESSELS_DIR.glob("*.*"))

    def is_wp_vessel_file(stem: str) -> bool:
        s = stem.lower()
        return (
            s == "vessels"
            or s.startswith("vessels__")
            or s.startswith("essential_grid")
            or s in ("features__vessels", "uk-vessels", "bolinder-engine-and-the-grand-canal-company")
        )

    def match_wp_local_img(src_url: str):
        fname = Path(urllib.parse.unquote(src_url.split("?")[0])).name.lower()
        clean_f = re.sub(r"[^a-z0-9.]+", "-", fname).strip("-")
        clean_no_dim = re.sub(r"-\d+x\d+(?=\.[a-z]+$)", "", clean_f)
        clean_no_dup = re.sub(r"-\d+(?=\.[a-z]+$)", "", clean_no_dim)
        for cand in (clean_f, clean_no_dim, clean_no_dup):
            for loc in local_vessel_imgs:
                if loc.endswith(cand):
                    return "/images/vessels/" + loc
        return None

    wp_substantive = []
    wp_raw_stubs = []
    wp_by_reg = {}

    for wf in sorted(WP_DIR.glob("*.html")):
        if not is_wp_vessel_file(wf.stem):
            continue
        soup = BeautifulSoup(wf.read_text(encoding="utf-8", errors="replace"), "html.parser")
        title_tag = soup.find("title")
        wtitle = " ".join(title_tag.get_text().split()) if title_tag else wf.stem
        wtitle = re.sub(r"\s*[–\-|]\s*Heritage Boat Association\s*$", "", wtitle).strip() or wf.stem
        main_el = soup.select_one("div.theme-page, main, article, div.entry-content") or soup.find("body") or soup
        for tag in main_el.find_all(["script", "style", "nav", "header", "footer"]):
            tag.decompose()

        wslug = slugify(wf.stem)
        wp_lbs = {}
        wtc = 0
        for img in list(main_el.find_all("img")):
            src = (img.get("src") or "").strip()
            if "heritageboatassociation.ie" in src:
                local_hit = match_wp_local_img(src)
                if local_hit:
                    cap = (img.get("alt") or img.get("title") or "").strip()
                    tok = f"WPLBTOKEN{wtc}END"
                    wtc += 1
                    wp_lbs[tok] = build_lightbox_figure(local_hit, cap, f"wp-{wslug}", use_thumb=False)
                    p_r = soup.new_tag("p")
                    p_r.string = tok
                    img.replace_with(p_r)
                else:
                    note = soup.new_tag("em")
                    note.string = f"[WordPress image not captured in archive: {Path(src.split('?')[0]).name}]"
                    img.replace_with(note)

        w_md = md(str(main_el), heading_style="ATX").replace("\xa0", " ")
        for tok, bhtml in wp_lbs.items():
            w_md = w_md.replace(tok, f"\n\n{bhtml}\n\n")
        w_md = re.sub(r"\n{3,}", "\n\n", w_md).strip()

        w_sub = wp_out_dir / wslug
        w_sub.mkdir(parents=True, exist_ok=True)
        w_url = f"/archive/vessels/wordpress-2020-2026/{wslug}/index.html"
        is_stub_or_dup = wf.stem.startswith("essential_grid_category__") or len(plain_excerpt(w_md, 1000)) < 260

        (w_sub / "index.md").write_text(f"""Title: {wtitle} (2020–2026 WordPress Edition)
Date: 2026-05-12
Slug: archive/vessels/wordpress-2020-2026/{wslug}
Save_as: archive/vessels/wordpress-2020-2026/{wslug}/index.html
URL: archive/vessels/wordpress-2020-2026/{wslug}/index.html
Template: page
Summary: {plain_excerpt(w_md, 160)}

<nav class="breadcrumb">
  <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> &rsaquo;
  <a href="{{filename}}/archive/snapshots/index.md">Archival Snapshots</a> &rsaquo;
  <a href="{{filename}}/archive/vessels/wordpress-2020-2026/index.md">2020–2026 WordPress Edition</a>
</nav>

<div class="archival-notice">
  <strong>2020–2026 WordPress Edition Snapshot:</strong> Preserved from <code>heritageboatassociation.ie/{wf.stem.replace('__', '/')}/</code>.
</div>

{w_md}
""", encoding="utf-8")

        rec = {"title": wtitle, "slug": wslug, "url": w_url, "raw_name": wf.stem.replace("__", "/")}
        if is_stub_or_dup:
            wp_raw_stubs.append(rec)
        else:
            wp_substantive.append(rec)
            for key in ["41M", "4B", "77M", "79M", "Bona Spes", "Burscough", "Enterprize", "Float No. 15", "Float No. 3", "Bolinder"]:
                if key.lower().replace(" ", "-").replace(".", "") in wslug:
                    wp_by_reg.setdefault(key.lower(), []).append({"label": "2020–2026 WordPress", "title": wtitle, "url": w_url})

    # Pass 4: Parse all 105 Canonical Joomla Vessels with Prev/Next, Edition Switcher, Lightbox2 & Thumbs
    all_registry = []
    vessels_photos_raw = []
    make_thumbnail("/images/vessels/b-barge-line-up-2003.jpg")
    make_thumbnail("/images/vessels/b-72m.jpg")

    for cat_slug, cinfo in cat_entries.items():
        cat_folder = VESSELS_ARCHIVE_DIR / cat_slug
        cat_folder.mkdir(parents=True, exist_ok=True)
        is_photo_cat = (cat_slug == "boat-photos")
        items = cinfo["items"]

        for idx, item in enumerate(items):
            aid = item["article_id"]
            html_file = CMS_ART_DIR / f"item_64_id_{aid}.html"
            soup = BeautifulSoup(fix_mojibake(html_file.read_text(encoding="utf-8", errors="replace")), "html.parser")
            group_id = f"vessel-{item['slug']}"
            specs, md_body, c_date, m_date, img_info = extract_joomla_article(
                soup, media_lookup, id_to_url, group_id=group_id, is_photo_gallery=is_photo_cat
            )
            hero_img, hero_caption, gallery = img_info

            # Stitch any multi-page continuations (page2 or limitstart1..N)
            cont_files = []
            p2_file = CMS_ART_DIR / f"item_64_id_{aid}_page2.html"
            if p2_file.exists():
                cont_files.append(p2_file)
            for cf in sorted(CMS_ART_DIR.glob(f"item_64_id_{aid}_limitstart*.html")):
                if p2_file.exists() and cf.name.endswith("limitstart1.html"):
                    continue  # already included via page2
                cont_files.append(cf)
            for cf in cont_files:
                soup2 = BeautifulSoup(fix_mojibake(cf.read_text(encoding="utf-8", errors="replace")), "html.parser")
                _, md_body2, _, _, img_info2 = extract_joomla_article(
                    soup2, media_lookup, id_to_url, group_id=group_id, is_photo_gallery=is_photo_cat
                )
                if md_body2.strip():
                    md_body = f"{md_body}\n\n---\n\n{md_body2}"
                gallery.extend(img_info2[2])

            if not hero_img and gallery:
                hero_img = gallery[0]["src"]
                hero_caption = gallery[0]["caption"]

            # Apply curated local archival override if the vessel's own page had no photo
            if not hero_img and item["slug"] in HERO_PHOTO_OVERRIDES:
                ov_path, ov_cap = HERO_PHOTO_OVERRIDES[item["slug"]]
                if (IMG_VESSELS_DIR / Path(ov_path).name).exists():
                    hero_img = ov_path
                    hero_caption = ov_cap

            reg_num = specs.get("reg_number") or item["reg_number"]

            if not specs.get("year_built"):
                ym = re.search(r"\b(18\d{2}|19\d{2}|20\d{2})\b", item["title"])
                if ym:
                    specs["year_built"] = ym.group(1)

            # Enrich missing specs from prose paragraphs
            specs = extract_prose_specs(md_body, specs)

            pub_date = parse_joomla_date(c_date or item["listed_date"])
            mod_date = parse_joomla_date(m_date) if m_date else pub_date
            ts, orig_u = wb_lookup.get(aid, ("20171031000000", f"http://heritageboatassociation.ie/cms/index.php?option=com_content&task=view&id={aid}&Itemid=64"))
            wb_public = f"https://web.archive.org/web/{ts}/{orig_u}"

            # Collect matching earlier/alternate editions for Edition Switcher pill bar
            alt_editions = []
            seen_alt_urls = set()
            for k, elist in early_by_reg.items():
                if k in item["title"].lower():
                    for av in elist:
                        if av["url"] not in seen_alt_urls:
                            seen_alt_urls.add(av["url"])
                            alt_editions.append(av)
            for k, wlist in wp_by_reg.items():
                if k in item["title"].lower():
                    for wv in wlist:
                        if wv["url"] not in seen_alt_urls:
                            seen_alt_urls.add(wv["url"])
                            alt_editions.append(wv)

            v_dir = cat_folder / item["slug"]
            v_dir.mkdir(parents=True, exist_ok=True)

            # Rank #1: Dedicated full-width Preserved Skipper Website sub-page for 76M (~barge76m)
            extra_photos = 0
            companion_site_label = ""
            companion_site_url = ""
            if reg_num == "76M" and cat_slug == "grand-canal-boats":
                b76_md, extra_photos, b76_photos = build_barge76m_companion(v_dir)
                if b76_md:
                    md_body = md_body.replace(
                        "76M has a website! - <http://homepage.eircom.net/~barge76m/>",
                        "76M had a dedicated personal website (`homepage.eircom.net/~barge76m/`) — **[explore the full recovered 2001–2004 site & 97 voyage photographs →]({filename}/archive/vessels/grand-canal-boats/76m/barge76m-site/index.md)**.",
                    )
                    md_body = md_body.replace(
                        "[for more up to date history visit the 76M Website!](http://homepage.eircom.net/~barge76m/)",
                        "[read the recovered continuation below & browse all 97 photos →]({filename}/archive/vessels/grand-canal-boats/76m/barge76m-site/index.md)",
                    )
                    md_body = md_body + "\n\n" + b76_md
                    companion_site_label = f"Preserved Site: ~barge76m ({extra_photos} Photos)"
                    companion_site_url = "/archive/vessels/grand-canal-boats/76m/barge76m-site/index.html"
                    vessels_photos_raw.extend(b76_photos)

            # Record all vessel photos for the unified Photo & Entity Index
            seen_v_photos = set()
            if hero_img:
                seen_v_photos.add(hero_img)
                vessels_photos_raw.append({
                    "thumb": make_thumbnail(hero_img),
                    "full": hero_img,
                    "caption": hero_caption or item["title"],
                    "source_title": item["title"],
                    "source_url": item["url"],
                    "section": cinfo["name"],
                    "album": reg_num,
                    "year": specs.get("year_built", ""),
                })
            for g in gallery:
                if g["src"] not in seen_v_photos:
                    seen_v_photos.add(g["src"])
                    vessels_photos_raw.append({
                        "thumb": make_thumbnail(g["src"]),
                        "full": g["src"],
                        "caption": g["caption"] or f"{item['title']} — {Path(g['src']).stem.replace('-', ' ').title()}",
                        "source_title": item["title"],
                        "source_url": item["url"],
                        "section": cinfo["name"],
                        "album": reg_num,
                        "year": specs.get("year_built", ""),
                    })

            final_hero = hero_img or "/images/vessels/b-barge-line-up-2003.jpg"
            hero_thumb = make_thumbnail(final_hero)
            summary = plain_excerpt(md_body, 165) or f"Historical record and specifications for {item['title']}."

            # Prev / Next vessel within same category
            prev_item = items[idx - 1] if idx > 0 else None
            next_item = items[idx + 1] if idx < len(items) - 1 else None

            entry = {
                "article_id": aid,
                "reg_number": reg_num,
                "title": item["title"],
                "slug": item["slug"],
                "category": cinfo["name"],
                "category_slug": cat_slug,
                "url": item["url"],
                "date": pub_date,
                "modified": mod_date,
                "built_by": specs.get("built_by", ""),
                "year_built": specs.get("year_built", ""),
                "construction": specs.get("construction", ""),
                "length": specs.get("length", ""),
                "beam": specs.get("beam", ""),
                "payload": specs.get("payload", ""),
                "draft": specs.get("draft", ""),
                "weighed": specs.get("weighed", ""),
                "engine": specs.get("engine", ""),
                "former_names": specs.get("former_names", ""),
                "home_base": specs.get("home_base", ""),
                "hero_image": final_hero,
                "hero_thumb": hero_thumb,
                "hero_caption": hero_caption or item["title"],
                "has_real_hero": bool(hero_img),
                "photo_count": len(gallery) + extra_photos + (1 if hero_img and not any(g["src"] == hero_img for g in gallery) else 0),
                "original_url": orig_u,
                "wayback_url": wb_public,
                "alternate_editions": alt_editions,
                "summary": summary,
            }
            all_registry.append(entry)
            item["entry"] = entry

            # Add to full-text search index
            search_index.append({
                "title": item["title"],
                "reg": reg_num,
                "category": cinfo["name"],
                "year": entry["year_built"],
                "builder": entry["built_by"],
                "engine": entry["engine"],
                "url": item["url"],
                "thumb": hero_thumb,
                "snippet": summary,
                "text": " ".join([
                    item["title"], reg_num, cinfo["name"], entry["built_by"],
                    entry["year_built"], entry["engine"], entry["construction"],
                    entry["former_names"], plain_excerpt(md_body, 3000)
                ]).lower(),
            })

            v_dir = cat_folder / item["slug"]
            v_dir.mkdir(parents=True, exist_ok=True)
            rel_save = f"archive/vessels/{cat_slug}/{item['slug']}/index.html"

            # Encode alternate editions as semicolon-delimited `Label|URL` for Pelican template
            editions_meta = ";;".join(f"{e['label']}|{e['url']}" for e in alt_editions)

            meta_lines = [
                f"Title: {item['title']}",
                f"Date: {pub_date}",
                f"Modified: {mod_date}",
                f"Slug: archive/vessels/{cat_slug}/{item['slug']}",
                f"Save_as: {rel_save}",
                f"URL: {rel_save}",
                "Template: vessel_detail",
                f"Summary: {summary}",
                f"Vessel_Category: {cinfo['name']}",
                f"Vessel_Category_Slug: {cat_slug}",
                f"Reg_Number: {reg_num}",
                f"Built_By: {entry['built_by']}",
                f"Year_Built: {entry['year_built']}",
                f"Construction: {entry['construction']}",
                f"Length: {entry['length']}",
                f"Beam: {entry['beam']}",
                f"Payload: {entry['payload']}",
                f"Draft: {entry['draft']}",
                f"Weighed: {entry['weighed']}",
                f"Engine: {entry['engine']}",
                f"Former_Names: {entry['former_names']}",
                f"Home_Base: {entry['home_base']}",
                f"Hero_Image: {entry['hero_image'] if entry['has_real_hero'] else ''}",
                f"Hero_Thumb: {entry['hero_thumb']}",
                f"Hero_Caption: {entry['hero_caption']}",
                f"Article_ID: {aid}",
                f"Original_URL: {orig_u}",
                f"Wayback_URL: {wb_public}",
                f"Alternate_Editions: {editions_meta}",
                f"Companion_Site_Label: {companion_site_label}",
                f"Companion_Site_URL: {companion_site_url}",
                f"Prev_Title: {prev_item['title'] if prev_item else ''}",
                f"Prev_URL: {prev_item['url'] if prev_item else ''}",
                f"Next_Title: {next_item['title'] if next_item else ''}",
                f"Next_URL: {next_item['url'] if next_item else ''}",
            ]

            page_md = "\n".join(meta_lines) + "\n\n" + md_body + "\n"
            (v_dir / "index.md").write_text(page_md, encoding="utf-8")

        # Write category index.md (naturally sorted, fast 480px thumbnails, instant filter box!)
        cards_html = ['<div class="vessel-grid" id="categoryGrid">']
        for item in items:
            ent = item["entry"]
            md_href = "{filename}" + ent["url"].replace("/index.html", "/index.md")
            subtitle_bits = [b for b in [ent["year_built"], ent["built_by"]] if b]
            meta_sub = " · ".join(subtitle_bits)
            cards_html.append(f"""
  <a href="{md_href}" class="vessel-card" data-search="{html_lib.escape((ent['reg_number'] + ' ' + ent['title'] + ' ' + ent['built_by'] + ' ' + ent['engine']).lower(), quote=True)}">
    <img src="{static_img(ent['hero_thumb'])}" class="vessel-thumb" alt="{html_lib.escape(ent['title'], quote=True)}" loading="lazy">
    <div class="vessel-info">
      <span class="vessel-reg">{html_lib.escape(ent['reg_number'])}</span>
      <span class="vessel-title">{html_lib.escape(ent['title'])}</span>
      {f'<span class="vessel-meta-sub">{html_lib.escape(meta_sub)}</span>' if meta_sub else ''}
    </div>
  </a>""")
        cards_html.append("</div>")

        filter_html = ""
        if len(items) > 6:
            filter_html = f"""
<div class="filter-bar">
  <input type="search" id="catFilterInput" class="search-input" placeholder="Filter {cinfo['name']} by number, name, builder, year, or engine..." oninput="filterCategoryCards()" />
  <span id="catFilterCount" class="filter-count">Showing {len(items)} of {len(items)}</span>
</div>
<script>
function filterCategoryCards() {{
  var q = document.getElementById('catFilterInput').value.toLowerCase().trim();
  var cards = document.querySelectorAll('#categoryGrid .vessel-card');
  var shown = 0;
  cards.forEach(function(c) {{
    var ok = !q || c.dataset.search.indexOf(q) > -1;
    c.style.display = ok ? '' : 'none';
    if (ok) shown++;
  }});
  document.getElementById('catFilterCount').textContent = 'Showing ' + shown + ' of ' + cards.length;
}}
</script>
"""

        cat_index_md = f"""Title: {cinfo['name']} ({len(items)})
Date: 2017-10-31
Slug: archive/vessels/{cat_slug}
Save_as: archive/vessels/{cat_slug}/index.html
URL: archive/vessels/{cat_slug}/index.html
Template: page
Summary: {cinfo['description']} ({len(items)} archived entries).

<nav class="breadcrumb">
  <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> &rsaquo;
  <span>{cinfo['name']}</span>
</nav>

<p class="lead-text">{cinfo['description']}.</p>
{filter_html}
{"".join(cards_html)}
"""
        (cat_folder / "index.md").write_text(cat_index_md, encoding="utf-8")

    # Write 2004-2007 index.md
    early_list_md = "\n".join([
        f"- **[{r['title']}]({{filename}}{r['url'].replace('/index.html', '/index.md')})** &mdash; `{r['edition']}` (`{r['file']}`)"
        for r in early_records
    ])
    (early_dir / "index.md").write_text(f"""Title: 2004–2007 Static HTML Website Edition ({len(early_records)} Pages)
Date: 2007-11-18
Slug: archive/vessels/early-archive-2004-2007
Save_as: archive/vessels/early-archive-2004-2007/index.html
URL: archive/vessels/early-archive-2004-2007/index.html
Template: page
Summary: All {len(early_records)} early static HTML vessel profiles and Cool Metal – Clear Water draft pages captured between 2004 and Spring 2007.

<nav class="breadcrumb">
  <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> &rsaquo;
  <a href="{{filename}}/archive/snapshots/index.md">Archival Snapshots</a> &rsaquo;
  <span>2004–2007 Static Edition</span>
</nav>

In accordance with our archival principle of preserving every historical edition of `heritageboatassociation.ie`, this section holds all **{len(early_records)}** static `.htm` vessel histories and *Cool Metal – Clear Water* book drafts captured between 2004 and Spring 2007 (prior to the Joomla CMS migration).

{early_list_md}
""", encoding="utf-8")

    # Write 2020-2026 WordPress index.md (substantive articles upfront + raw stubs/duplicates tucked into collapsible <details>)
    wp_sub_md = "\n".join([
        f"- **[{r['title']}]({{filename}}{r['url'].replace('/index.html', '/index.md')})** (`/{r['raw_name']}/`)"
        for r in wp_substantive
    ])
    wp_stub_md = "\n".join([
        f"- [{r['title']}]({{filename}}{r['url'].replace('/index.html', '/index.md')}) (`/{r['raw_name']}/`)"
        for r in wp_raw_stubs
    ])
    (wp_out_dir / "index.md").write_text(f"""Title: 2020–2026 WordPress Edition Captures
Date: 2026-05-12
Slug: archive/vessels/wordpress-2020-2026
Save_as: archive/vessels/wordpress-2020-2026/index.html
URL: archive/vessels/wordpress-2020-2026/index.html
Template: page
Summary: Substantive vessel pages and raw archival snapshots captured from the post-2020 WordPress edition of heritageboatassociation.ie.

<nav class="breadcrumb">
  <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> &rsaquo;
  <a href="{{filename}}/archive/snapshots/index.md">Archival Snapshots</a> &rsaquo;
  <span>2020–2026 WordPress Edition</span>
</nav>

### Substantive Vessel & Grid Articles ({len(wp_substantive)})

These pages from the post-2020 WordPress edition contain full vessel narratives, Bolinder engine notes, or photo galleries:

{wp_sub_md}

<details class="archival-drawer" style="margin-top: 2rem;">
  <summary><strong>Raw WordPress Regional Stubs &amp; Category Index Captures ({len(wp_raw_stubs)} preserved snapshots)</strong> — click to expand</summary>
  <div class="drawer-body">
    <p><em>These pages on the post-2020 WordPress site contained only brief 1-sentence headers or duplicated blog index listings. They are preserved here for complete archival provenance without cluttering the main vessel register.</em></p>
    <ul>
{chr(10).join(f'      <li><a href="{{filename}}{r["url"].replace("/index.html", "/index.md")}">{html_lib.escape(r["title"])}</a> <code>/{r["raw_name"]}/</code></li>' for r in wp_raw_stubs)}
    </ul>
  </div>
</details>
""", encoding="utf-8")

    # Write dedicated Archival Snapshots sub-drawer index (`/archive/snapshots/index.html`)
    (SNAPSHOTS_DIR / "index.md").write_text(f"""Title: Archival Snapshots & Earlier Website Editions
Date: 2026-12-09
Slug: archive/snapshots
Save_as: archive/snapshots/index.html
URL: archive/snapshots/index.html
Template: page
Summary: Deep archival snapshots from earlier builds of heritageboatassociation.ie (2004–2007 static HTML and 2020–2026 WordPress captures).

<nav class="breadcrumb">
  <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> &rsaquo;
  <span>Archival Snapshots</span>
</nav>

<p class="lead-text">Our main <a href="{{filename}}/archive/vessels/index.md">Vessels Register</a> presents the cleanest canonical edition of all 105 vessels. This sub-drawer preserves earlier and alternate builds of <code>heritageboatassociation.ie</code> for researchers comparing historical revisions, early drafts of <em>Cool Metal – Clear Water</em>, and post-2020 WordPress captures.</p>

<div class="archive-grid">
  <a href="{{filename}}/archive/vessels/early-archive-2004-2007/index.md" class="archive-widget">
    <img src="{{static}}/images/thumbs/b-barge-line-up-2003.jpg" alt="2004-2007 Static HTML Edition" loading="lazy">
    <div class="archive-widget-content">
      <h3>2004–2007 Static HTML Edition ({len(early_records)})</h3>
      <p>Original FrontPage vessel profiles, early crew recollections, and Spring 2007 <em>Cool Metal – Clear Water</em> drafts.</p>
    </div>
  </a>

  <a href="{{filename}}/archive/vessels/wordpress-2020-2026/index.md" class="archive-widget">
    <img src="{{static}}/images/thumbs/b-72m.jpg" alt="2020-2026 WordPress Edition" loading="lazy">
    <div class="archive-widget-content">
      <h3>2020–2026 WordPress Edition ({len(wp_substantive)} articles + {len(wp_raw_stubs)} raw stubs)</h3>
      <p>Essential Grid vessel pages, Bolinder updates, and preserved raw WordPress regional stubs.</p>
    </div>
  </a>
</div>
""", encoding="utf-8")

    # Write main `/archive/vessels/index.md` — clean 11 canonical categories + subtle Snapshots drawer link
    cat_cards = ['<div class="archive-grid">']
    for cid, cat_name, cat_slug, cat_desc, _ in CATEGORIES:
        items = cat_entries[cat_slug]["items"]
        # Pick first item with a real hero thumbnail
        thumb = "/images/thumbs/b-barge-line-up-2003.jpg"
        for it in items:
            if it["entry"]["has_real_hero"]:
                thumb = it["entry"]["hero_thumb"]
                break
        cat_cards.append(f"""
  <a href="{{filename}}/archive/vessels/{cat_slug}/index.md" class="archive-widget">
    <img src="{static_img(thumb)}" alt="{html_lib.escape(cat_name, quote=True)}" loading="lazy">
    <div class="archive-widget-content">
      <h3>{html_lib.escape(cat_name)} <span class="count-pill">{len(items)}</span></h3>
      <p>{html_lib.escape(cat_desc)}</p>
    </div>
  </a>""")
    cat_cards.append("</div>")

    (VESSELS_ARCHIVE_DIR / "index.md").write_text(f"""Title: Heritage Vessels Register
Date: 2017-10-31
Slug: archive/vessels
Save_as: archive/vessels/index.html
URL: archive/vessels/index.html
Template: page
Summary: Browse all 105 historic vessels, boatyards, and photo collections of Ireland's inland waterways across 11 categories.

<p class="lead-text">Originally compiled in 2006 for <em>Cool Metal – Clear Water</em> and expanded by Heritage Boat Association members through 2017. Browse all <strong>105 canonical entries</strong> across 11 categories, or <a href="{{filename}}/pages/search.md">search across every vessel history &rarr;</a></p>

{"".join(cat_cards)}

<div class="snapshots-callout">
  <div>
    <h3>Looking for earlier website editions?</h3>
    <p>Inspect preserved 2004–2007 static HTML profiles, <em>Cool Metal – Clear Water</em> book drafts, and 2020–2026 WordPress captures inside the Archival Snapshots drawer.</p>
  </div>
  <a href="{{filename}}/archive/snapshots/index.md" class="btn-secondary">Open Archival Snapshots ({len(early_records) + len(wp_substantive) + len(wp_raw_stubs)}) &rarr;</a>
</div>
""", encoding="utf-8")

    # Save single-source-of-truth JSON registry, base search index & vessels photo list
    (DATA_DIR / "vessels_registry.json").write_text(json.dumps(all_registry, indent=2), encoding="utf-8")
    (DATA_DIR / "search_index.json").write_text(json.dumps(search_index, separators=(",", ":")), encoding="utf-8")
    (DATA_DIR / "vessels_photos_raw.json").write_text(json.dumps(vessels_photos_raw, separators=(",", ":")), encoding="utf-8")

    # Generate searchable homepage Roll Call table (`theme/templates/vessels_table.html`)
    table_rows = []
    for v in all_registry:
        search_blob = html_lib.escape(
            f"{v['reg_number']} {v['title']} {v['category']} {v['year_built']} {v['built_by']} {v['engine']}".lower(),
            quote=True,
        )
        cat_attr = html_lib.escape(v["category"], quote=True)
        table_rows.append(f"""            <tr data-category="{cat_attr}" data-search="{search_blob}">
                <td class="col-reg"><strong><a href="{{{{ SITEURL }}}}{v['url']}">{html_lib.escape(v['reg_number'])}</a></strong></td>
                <td><a href="{{{{ SITEURL }}}}{v['url']}">{html_lib.escape(v['title'])}</a></td>
                <td><span class="cat-tag">{html_lib.escape(v['category'])}</span></td>
                <td>{html_lib.escape(v['year_built'] or '—')}</td>
                <td>{html_lib.escape(v['built_by'] or '—')}</td>
                <td>{html_lib.escape(v['engine'] or '—')}</td>
            </tr>""")

    vessels_table_html = f"""<table class="register-table" id="vesselsRegisterTable">
        <thead>
            <tr>
                <th>Vessel</th>
                <th>Full Title &amp; History</th>
                <th>Category</th>
                <th>Year</th>
                <th>Builder</th>
                <th>Engine</th>
            </tr>
        </thead>
        <tbody>
{chr(10).join(table_rows)}
        </tbody>
    </table>
"""
    (BASE_DIR / "theme" / "templates" / "vessels_table.html").write_text(vessels_table_html, encoding="utf-8")

    # Print spec enrichment summary
    print(f"Build complete!")
    print(f"  Canonical Joomla entries: {len(all_registry)}")
    print(f"  Early 2004-2007 static pages: {len(early_records)}")
    print(f"  WordPress substantive pages: {len(wp_substantive)} (+ {len(wp_raw_stubs)} tucked in raw stubs drawer)")
    print(f"  Thumbnails generated in content/images/thumbs/: {len(list(THUMBS_DIR.glob('*.jpg')))}")
    print(f"  Search index entries: {len(search_index)} ({(DATA_DIR / 'search_index.json').stat().st_size // 1024} KB)")
    for field in ["built_by", "year_built", "construction", "length", "beam", "engine"]:
        filled = sum(1 for v in all_registry if v.get(field))
        print(f"  Spec coverage - {field:12s}: {filled:3d}/{len(all_registry)} ({filled*100//len(all_registry)}%)")


if __name__ == "__main__":
    main()
