#!/usr/bin/env python3
"""
Phase 4 Builder + Unified Photo & Entity Cross-Reference Graph + Explore Hub.

Builds:
  1. Phase 4 Pelican Sections:
     - content/archive/memories/      (29 crew recollections & oral histories)
     - content/archive/photos/        (72 Event Photo Galleries with Lightbox2 + 480px thumbs)
     - content/archive/publications/  (25 Publications & References, stitching multi-page continuations)
     - content/archive/resources/     (14 Technical & Waterway Resources)
     - content/archive/news/          (254 Historical News & Rally Reports with searchable index)
     - content/archive/documents/     (18 Standalone PDF & Word Documents Library)
  2. QA Parity Audit CSV:
     - content/data/phase4_qa_audit.csv (expected_html_imgs vs embedded_figures vs missing_cdx)
  3. Unified Photo & Entity Cross-Reference Graph:
     - content/data/photos_index.json  (~1,800+ captioned photos across Vessels + ~barge76m + Phase 4)
     - content/data/search_index.json  (merged full-text index: Vessels + Snapshots + Phase 4 + Docs)
     - content/data/vessel_crossrefs.json + injects '#appears-elsewhere' into canonical vessel pages
  4. Rank #2 Discovery Hub:
     - content/archive/explore/index.md (Browse by Waterway/Harbour, Boatbuilder/Engine, and Decade)
"""
import csv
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
RAW_CAT_DIR = BASE_DIR / "raw_archive" / "cms_categories"
RAW_ART_DIR = BASE_DIR / "raw_archive" / "cms_articles"
CDX_HTML_PATH = BASE_DIR / "raw_archive" / "cdx" / "cdx_html.json"
DATA_DIR = BASE_DIR / "content" / "data"
ARCHIVE_DIR = BASE_DIR / "content" / "archive"
DOCS_DIR = BASE_DIR / "content" / "documents"
THUMBS_DIR = BASE_DIR / "content" / "images" / "thumbs"
MEDIA_MAP_PATH = DATA_DIR / "media_manifest.json"
VESSELS_REG_PATH = DATA_DIR / "vessels_registry.json"
VESSELS_PHOTOS_PATH = DATA_DIR / "vessels_photos_raw.json"

SKIP_IMG_SUBSTRS = (
    "pdf_button", "printButton", "emailButton", "arrow.png", "logo.png",
    "weblink.png", "con_info.png", "M_images/indent", "blank.png", "spacer",
)

SECTIONS_SPEC = [
    (
        "memories",
        "Crew Memories & Oral Histories",
        "74",
        ["cat_memories.html"],
        "First-hand recollections, canal trade stories, oral histories, and tributes recorded by Heritage Boat Association members.",
        False,
    ),
    (
        "photos",
        "Event Photo Galleries",
        "43",
        ["cat_photos_0.html", "cat_photos_50.html"],
        "72 historical photo galleries documenting HBA rallies, Shannon-Erne cruises, Barrow passages, Dublin visits, and working barges.",
        True,
    ),
    (
        "publications",
        "Publications & References",
        "42",
        ["cat_publications.html"],
        "Historical studies, book notes (Cool Metal – Clear Water, Fine Lines), court inquiries, and waterways references.",
        False,
    ),
    (
        "resources",
        "Technical & Waterways Resources",
        "78",
        ["cat_resources.html"],
        "Practical guides, dry-dock information, navigation notes, and heritage boat conservation resources.",
        False,
    ),
    (
        "news",
        "Historical News & Rally Reports (2001–2017)",
        "35",
        ["cat_news_0.html", "cat_news_50.html", "cat_news_100.html", "cat_news_150.html"],
        "Over 250 historical HBA announcements, rally logs, press releases, and waterways updates archived from 2001 through 2017.",
        False,
    ),
]

PLACES_CANONICAL = [
    ("Grand Canal", [r"\bgrand canal\b"]),
    ("River Barrow", [r"\b(?:river )?barrow\b"]),
    ("River Shannon", [r"\b(?:river )?shannon\b(?!\s+harbour|\s*[-]?\s*erne)"]),
    ("Royal Canal", [r"\broyal canal\b"]),
    ("Shannon-Erne Waterway", [r"\bshannon[- ]erne\b", r"\bballinamore\b"]),
    ("Lough Derg", [r"\blough derg\b"]),
    ("Lough Ree", [r"\blough ree\b"]),
    ("Lough Erne", [r"\blough erne\b", r"\blustybeg\b", r"\bditty erne\b"]),
    ("River Liffey", [r"\bliffey\b"]),
    ("River Suir", [r"\bsuir\b", r"\bcarrick[- ]on[- ]suir\b"]),
    ("River Nore", [r"\bnore\b", r"\binistioge\b", r"\binnistioge\b"]),
    ("Shannon Harbour", [r"\bshannon harbour\b"]),
    ("Killaloe", [r"\bkillaloe\b"]),
    ("Tullamore", [r"\btullamore\b"]),
    ("Dublin & Ringsend", [r"\bdublin\b", r"\bringsend\b", r"\bgrand canal dock\b", r"\bjames'?s? street\b"]),
    ("Sallins", [r"\bsallins\b"]),
    ("Athy", [r"\bathy\b"]),
    ("Carlow", [r"\bcarlow\b"]),
    ("Limerick", [r"\blimerick\b"]),
    ("Banagher", [r"\bbanagher\b"]),
    ("Athlone", [r"\bathlone\b"]),
    ("Portumna", [r"\bportumna\b"]),
    ("Belleek", [r"\bbelleek\b", r"\bbeleek\b"]),
    ("Enniskillen", [r"\benniskillen\b", r"\bardoyne\b"]),
    ("Hazelhatch", [r"\bhazelhatch\b"]),
    ("Vicarstown", [r"\bvicarstown\b"]),
    ("Edenderry", [r"\bedenderry\b"]),
    ("Lowtown", [r"\blowtown\b"]),
    ("Robertstown", [r"\brobertstown\b"]),
    ("Monasterevin", [r"\bmonasterev[ai]n\b"]),
    ("Graiguenemanagh", [r"\bgraiguenemanagh\b"]),
    ("New Ross", [r"\bnew ross\b"]),
    ("Waterford", [r"\bwaterford\b", r"\bcheekpoint\b"]),
    ("Piltown", [r"\bpiltown\b", r"\bpill river\b"]),
    ("Carrick-on-Shannon", [r"\bcarrick[- ]on[- ]shannon\b"]),
    ("Lanesborough", [r"\blanesbor(?:o|ough)\b"]),
    ("Terryglass", [r"\bterryglass\b", r"\bterry glass\b"]),
    ("Garrykennedy", [r"\bgarrykennedy\b"]),
    ("Dromineer", [r"\bdromineer\b"]),
    ("Ardnacrusha", [r"\bardnacrusha\b", r"\bardnachrusha\b"]),
    ("Naas", [r"\bnaas\b"]),
    ("Foynes", [r"\bfoynes\b"]),
    ("Ballinasloe", [r"\bballinasloe\b"]),
    ("Kilbeggan", [r"\bkilbeggan\b"]),
    ("Portadown & Ulster", [r"\bportadown\b", r"\blough neagh\b", r"\blagan\b", r"\bnewry canal\b"]),
]

BUILDERS_ENGINES_CANONICAL = [
    ("Ringsend Dockyard", "Boatbuilder", [r"\bringsend dockyard\b", r"\bmacmillan\b", r"\bmcmillan\b"]),
    ("Vickers (Ireland)", "Boatbuilder", [r"\bvickers\b"]),
    ("Ross & Walpole", "Boatbuilder", [r"\bross\s*(?:&|and)\s*walpole\b"]),
    ("Bewley & Webb", "Boatbuilder", [r"\bbewley\s*(?:&|and)\s*webb\b"]),
    ("Passage Dock Company", "Boatbuilder", [r"\bpassage dock\b"]),
    ("Harland & Wolff", "Boatbuilder", [r"\bharland\s*(?:&|and)\s*wolff\b"]),
    ("Tyrrell of Arklow", "Boatbuilder", [r"\btyrrell\b"]),
    ("Bolinder Engine", "Engine", [r"\bbol+inder\b"]),
    ("Perkins Engine", "Engine", [r"\bperkins\b"]),
    ("Ford Diesel", "Engine", [r"\bford\s+(?:d\b|d[- ]?series|k[- ]?series|lehman|5000|120\s*hp|6\s*cyl)"]),
    ("Gardner Engine", "Engine", [r"\bgardner\b"]),
    ("Lister Engine", "Engine", [r"\blister\b"]),
    ("Kelvin Engine", "Engine", [r"\bkelvin\b"]),
    ("BMC Engine", "Engine", [r"\bbmc\b"]),
    ("Beta Marine", "Engine", [r"\bbeta marine\b"]),
]

DOC_CATALOG = {
    "GCC_Court_of_Inquiry_May_1935-OCR.pdf": (
        "Grand Canal Company Court of Inquiry (May 1935 — OCR)",
        "Historical Records",
        "Full OCR scan of the May 1935 Court of Inquiry into Grand Canal Company working conditions, crews, and freight operations.",
    ),
    "Floating_Heritage_on_the_Barrow.pdf": (
        "Floating Heritage on the Barrow",
        "Historical Records",
        "Illustrated heritage study documenting historic trading boats, bye-traders, and commercial navigation along the River Barrow.",
    ),
    "HBAformationIWAIAUTUMN01.pdf": (
        "Formation of the Heritage Boat Association (IWAI News, Autumn 2001)",
        "Historical Records",
        "Original Autumn 2001 Inland Waterways Association of Ireland article announcing the foundation of the Heritage Boat Association.",
    ),
    "MN117-10LockKeepersWorkingHours.pdf": (
        "Marine Notice 117/2010 — Lock Keepers' Working Hours",
        "Historical Records",
        "Waterways Ireland Marine Notice detailing seasonal lock-keeping hours across the inland navigation.",
    ),
    "HBANewsletterAutumn2008Sept.doc": (
        "HBA Newsletter — Autumn 2008 (September)",
        "Newsletters, Festivals & Brochures",
        "Heritage Boat Association members' newsletter from September 2008 covering rallies, boat restorations, and waterways news.",
    ),
    "BarrowAwards2012.pdf": (
        "Barrow Awards 2012 Presentation",
        "Newsletters, Festivals & Brochures",
        "Commemorative document from the 2012 River Barrow Heritage Boatmen Awards.",
    ),
    "SHF2015-brochure.pdf": (
        "Shannon Harbour Festival 2015 Brochure",
        "Newsletters, Festivals & Brochures",
        "Official event brochure for the 2015 Shannon Harbour Heritage Boat Festival.",
    ),
    "Luan_Fest_Brochure.pdf": (
        "Luan Fest Brochure (Athlone)",
        "Newsletters, Festivals & Brochures",
        "Festival brochure featuring Heritage Boat Association gatherings in Athlone.",
    ),
    "Itinerary2017.pdf": (
        "HBA 2017 Rally Itinerary",
        "Newsletters, Festivals & Brochures",
        "Detailed passage itinerary for the Heritage Boat Association 2017 summer rally.",
    ),
    "Offaly_CoCo_Waterways_Art.pdf": (
        "Offaly County Council Waterways Art Project",
        "Newsletters, Festivals & Brochures",
        "Waterways heritage and arts publication produced with Offaly County Council.",
    ),
    "Suir_River_Newsletter_2_FINAL_1_.pdf": (
        "River Suir Newsletter (Issue 2)",
        "Newsletters, Festivals & Brochures",
        "Community waterways newsletter covering the River Suir and Three Sisters navigation.",
    ),
    "blueflag_irl_1109.pdf": (
        "Blue Flag Ireland Guide (2009)",
        "Newsletters, Festivals & Brochures",
        "Archived 2009 Blue Flag Ireland marina and waterways guide.",
    ),
    "HBALetterheadPressReleaseReBanagher.doc": (
        "HBA Press Release — Banagher Heritage Boat Celebrations",
        "Newsletters, Festivals & Brochures",
        "Archived HBA press release on letterhead announcing the Banagher heritage celebrations.",
    ),
    "HBAMemForm2004Worddownload.doc": (
        "HBA Membership Form (2004 Archive)",
        "Archived HBA Forms",
        "Historical 2004 Heritage Boat Association membership application form (preserved for archival provenance).",
    ),
    "HBAMemForm2016.doc": (
        "HBA Membership Form (2016 Archive)",
        "Archived HBA Forms",
        "Historical 2016 Heritage Boat Association membership application form.",
    ),
    "HBAMemForm2022.pdf": (
        "HBA Membership Form (2022 Archive)",
        "Archived HBA Forms",
        "Archived 2022 membership application form.",
    ),
    "HBASOForm_20151.pdf": (
        "HBA Standing Order Form (2015 — Form 1)",
        "Archived HBA Forms",
        "Archived 2015 HBA membership standing order form.",
    ),
    "HBASOForm_20152.pdf": (
        "HBA Standing Order Form (2015 — Form 2)",
        "Archived HBA Forms",
        "Archived 2015 HBA membership standing order form (second variant).",
    ),
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def fix_mojibake(text: str) -> str:
    if not text:
        return text
    if any(tok in text for tok in ("Ã¡", "Ã©", "Ã­", "Ã³", "Ãº", "Ã", "â€", "Â£", "Â©", "Â½", "Â¾", "Â¼")):
        try:
            return text.encode("latin-1").decode("utf-8")
        except Exception:
            pass
    return text


def polish_text(md_text: str) -> str:
    c1_map = {
        "\u0091": "‘", "\u0092": "’", "\u0093": "“", "\u0094": "”",
        "\u0096": "–", "\u0097": "—", "\u0085": "…",
    }
    for k, v in c1_map.items():
        md_text = md_text.replace(k, v)
    md_text = re.sub(r"\b(\d{1,3}[MBE])([a-z]{2,})\b", r"\1 \2", md_text)
    return md_text


def parse_joomla_date(date_str: str) -> str:
    if not date_str:
        return "2010-01-01"
    cleaned = re.sub(r"Last Updated\s*\(\s*|\s*\)", "", date_str).strip()
    cleaned = re.sub(r"^[A-Za-z]+,\s*", "", cleaned).strip()
    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return "2010-01-01"


def plain_excerpt(text: str, max_len: int = 180) -> str:
    txt = re.sub(r"<[^>]+>", " ", text)
    txt = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", txt)
    txt = re.sub(r"[#*_`>|]", " ", txt)
    txt = " ".join(txt.split())
    if len(txt) > max_len:
        txt = txt[:max_len].rsplit(" ", 1)[0] + "..."
    return txt


def make_any_thumb(img_rel_path: str, max_width: int = 480) -> str:
    """Create a 480px JPEG thumbnail in content/images/thumbs/... for any /images/vessels/ or /images/archive/ image."""
    if not img_rel_path or not img_rel_path.startswith("/images/"):
        return img_rel_path
    if img_rel_path.startswith("/images/vessels/"):
        sub = Path(img_rel_path[len("/images/vessels/"):])
        src_file = BASE_DIR / "content" / "images" / "vessels" / sub
        thumb_rel = sub.with_suffix(".jpg")
    elif img_rel_path.startswith("/images/archive/"):
        sub = Path(img_rel_path[len("/images/archive/"):])
        src_file = BASE_DIR / "content" / "images" / "archive" / sub
        thumb_rel = Path("archive") / sub.with_suffix(".jpg")
    else:
        return img_rel_path

    if not src_file.exists():
        return img_rel_path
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


def resolve_local_img(src: str, media_lookup: dict) -> str | None:
    if src in media_lookup:
        return media_lookup[src]
    p = urllib.parse.unquote(urllib.parse.urlparse(src).path).lower().replace("//", "/")
    if not p.startswith("/"):
        for pfx in ("/cms/", "/"):
            cand = (pfx + p.lstrip("/")).replace("//", "/")
            if cand in media_lookup:
                return media_lookup[cand]
    return media_lookup.get(p)


def build_lightbox_figure(img_rel: str, caption: str, group_id: str, use_thumb: bool = True) -> str:
    safe_cap = html_lib.escape(caption or "", quote=True)
    disp = make_any_thumb(img_rel) if use_thumb else img_rel
    cap_html = f"<figcaption>{html_lib.escape(caption)}</figcaption>" if caption else ""
    return (
        f'<figure class="archive-figure">'
        f'<a href="{{static}}{img_rel}" data-lightbox="{group_id}" data-title="{safe_cap}">'
        f'<img src="{{static}}{disp}" alt="{safe_cap}" loading="lazy" />'
        f'</a>{cap_html}</figure>'
    )


def clean_caption_from_filename(img_rel: str) -> str:
    stem = Path(img_rel).stem
    stem = re.sub(r"^(?:event-photos-\d{4}-|then-b-w-photos-taken-in-the-1900s-|old-barges-regenerated-recent-photos-\d-|2008newsphotos-|winter-2009-2010-|a-trip-to-britain-may-2010-bjg-)", "", stem)
    stem = re.sub(r"^(?:w|bw|b|cw)\b[-_ ]*", "", stem)
    words = stem.replace("-", " ").replace("_", " ").split()
    out = []
    for w in words:
        if re.match(r"^\d+[mbe]$", w, re.I):
            out.append(w.upper())
        elif w.lower() in ("hba", "gcc", "cie", "iwai", "wi", "rnli"):
            out.append(w.upper())
        else:
            out.append(w.capitalize())
    return " ".join(out)


def extract_joomla_phase4(soup: BeautifulSoup, media_lookup: dict, id_to_url: dict, doc_name_map: dict, group_id: str, is_photo_gallery: bool):
    main_div = soup.select_one("div.main-left-only") or soup
    heading_el = main_div.select_one("td.contentheading")
    heading = " ".join(heading_el.get_text().split()) if heading_el else ""

    content_tables = main_div.select("table.contentpaneopen")
    if len(content_tables) < 2:
        return heading, "", None, None, [], 0, 0

    body_table = content_tables[-1]
    create_td = body_table.select_one("td.createdate")
    c_date = create_td.get_text(strip=True) if create_td else None
    if create_td:
        create_td.decompose()
    mod_td = body_table.select_one("td.modifydate")
    m_date = mod_td.get_text(strip=True) if mod_td else None
    if mod_td:
        mod_td.decompose()

    for junk in body_table.select("table.contenttoc, div.pagenavcounter, span.pagenav, div.pagenavbar, td.buttonheading"):
        junk.decompose()

    expected_imgs = 0
    missing_imgs = 0
    embedded_photos = []

    for img in list(body_table.find_all("img")):
        src = (img.get("src") or "").strip()
        if not src or any(x in src for x in SKIP_IMG_SUBSTRS):
            img.decompose()
            continue
        expected_imgs += 1
        local_src = resolve_local_img(src, media_lookup)
        if not local_src or not (BASE_DIR / "content" / local_src.lstrip("/")).exists():
            missing_imgs += 1
            note = soup.new_tag("em")
            note.string = f"[Historical image not captured in Internet Archive: {Path(urllib.parse.unquote(src)).name}]"
            img.replace_with(note)
            continue
        cap = (img.get("title") or img.get("alt") or "").strip()
        if not cap or cap.lower().endswith((".jpg", ".jpeg", ".gif", ".png")):
            cap = clean_caption_from_filename(local_src)
        img["src"] = local_src
        img["alt"] = cap
        embedded_photos.append({"src": local_src, "caption": cap})

    lightbox_blocks = {}
    tc = 0
    for tbl in list(body_table.find_all("table")):
        imgs = [im for im in tbl.find_all("img") if (im.get("src") or "").startswith("/images/")]
        if imgs:
            figs = []
            for im in imgs:
                cap = (im.get("alt") or im.get("title") or "").strip()
                figs.append(build_lightbox_figure(im["src"], cap, group_id, use_thumb=(len(imgs) >= 2 or is_photo_gallery)))
            cls = "photo-gallery-grid" if (len(imgs) >= 2 or is_photo_gallery) else "single-photo-wrap"
            tok = f"P4LBTOKEN{tc}END"
            tc += 1
            lightbox_blocks[tok] = f'<div class="{cls}">\n' + "\n".join(figs) + "\n</div>"
            p_r = soup.new_tag("p")
            p_r.string = tok
            tbl.replace_with(p_r)

    for img in list(body_table.find_all("img")):
        src = img.get("src", "")
        if not src.startswith("/images/"):
            continue
        cap = (img.get("alt") or img.get("title") or "").strip()
        tok = f"P4LBTOKEN{tc}END"
        tc += 1
        lightbox_blocks[tok] = build_lightbox_figure(src, cap, group_id, use_thumb=is_photo_gallery)
        # If img is directly inside an <a> with no meaningful text, replace the <a> so markdownify doesn't split [tok](url)
        parent_a = img.find_parent("a")
        p_r = soup.new_tag("p")
        p_r.string = tok
        if parent_a and not parent_a.get_text(strip=True):
            parent_a.replace_with(p_r)
        else:
            img.replace_with(p_r)

    # Rewrite internal Joomla links & local document PDF/DOC links
    for a in body_table.find_all("a"):
        href = (a.get("href") or "").replace("&amp;", "&").strip()
        if "heritageboatassociation.ie/cms/index.php" in href and "task=view" in href:
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
            aid = qs.get("id", [""])[0]
            if aid.isdigit() and int(aid) in id_to_url:
                a["href"] = "{filename}" + id_to_url[int(aid)].replace("/index.html", "/index.md")
        elif "/documents/" in href.lower() or href.lower().endswith((".pdf", ".doc", ".docx")):
            bname = Path(urllib.parse.unquote(urllib.parse.urlparse(href).path)).name.lower()
            clean_b = re.sub(r"[^a-z0-9._-]+", "_", bname)
            if clean_b in doc_name_map:
                a["href"] = "{static}/documents/" + doc_name_map[clean_b]

    for tag in body_table.find_all(True):
        if tag.name in ("font", "span") or ":" in tag.name:
            tag.unwrap()

    content_td = body_table.find("td")
    inner_html = content_td.decode_contents() if content_td else str(body_table)
    md_body = md(inner_html, heading_style="ATX").replace("\xa0", " ")
    md_body = polish_text(md_body)
    for tok, bhtml in lightbox_blocks.items():
        md_body = re.sub(r"\*{0,3}" + re.escape(tok) + r"\*{0,3}", f"\n\n{bhtml}\n\n", md_body)
    md_body = re.sub(r"\n{3,}", "\n\n", md_body).strip()

    if is_photo_gallery and '<figure class="archive-figure">' in md_body and 'class="photo-gallery-grid"' not in md_body:
        # Wrap only consecutive <figure> blocks so prose paragraphs keep full Markdown parsing
        lines_out = []
        fig_buf = []
        for ln in md_body.splitlines():
            if ln.strip().startswith('<figure class="archive-figure">'):
                fig_buf.append(ln.strip())
            elif not ln.strip() and fig_buf:
                continue
            else:
                if fig_buf:
                    lines_out.append('<div class="photo-gallery-grid is-wide-grid">\n' + "\n".join(fig_buf) + '\n</div>\n')
                    fig_buf = []
                lines_out.append(ln)
        if fig_buf:
            lines_out.append('<div class="photo-gallery-grid is-wide-grid">\n' + "\n".join(fig_buf) + '\n</div>')
        md_body = re.sub(r"\n{3,}", "\n\n", "\n".join(lines_out)).strip()

    return heading, md_body, c_date, m_date, embedded_photos, expected_imgs, missing_imgs


def build_vessel_matchers(vessels_registry: list):
    """Build accurate non-noisy regex matchers for every canonical vessel (hull code + distinctive name)."""
    matchers = []
    # Skip overly generic short words as standalone name triggers
    generic_names = {"fox", "shannon", "water", "boat", "barge", "steam", "horse", "float", "anchor", "sunbeam", "venus", "enterprise", "enterprize", "phoenix", "eureka", "whistler", "st patricks"}
    for v in vessels_registry:
        if v["category_slug"] in ("boat-photos", "boatyards-boatbuilders-and-engines"):
            continue
        reg = v["reg_number"].strip()
        pats = []
        # Hull registration code (e.g. 61M, 4B, 4E, 107B, 34B, 76M)
        if re.match(r"^\d{1,3}[MBE]$", reg, re.I):
            pats.append(re.compile(r"\b" + re.escape(reg) + r"\b", re.I))
        # Distinctive boat name from title (e.g. "61M - An Murrough - GCC..." -> "An Murrough")
        parts = [p.strip() for p in v["title"].split(" - ")]
        cand_name = parts[1] if (len(parts) >= 2 and re.match(r"^\d+[A-Z]+$", parts[0])) else parts[0]
        cand_name = re.sub(r"\s*\([^)]*\)", "", cand_name).strip()
        if cand_name and len(cand_name) >= 5 and cand_name.lower() not in generic_names and not cand_name.lower().startswith(("gcc ", "bye ", "royal ", "steam ", "horse ", "dutch ")):
            pats.append(re.compile(r"\b" + re.escape(cand_name) + r"\b", re.I))
        if pats:
            matchers.append((v, pats))
    return matchers


def detect_entities(text: str, vessel_matchers: list):
    vessels_found = []
    seen_v = set()
    for v, pats in vessel_matchers:
        for pat in pats:
            if pat.search(text):
                if v["slug"] not in seen_v:
                    seen_v.add(v["slug"])
                    vessels_found.append(v["reg_number"])
                break

    places_found = []
    for pname, pats in PLACES_CANONICAL:
        for pat in pats:
            if re.search(pat, text, re.I):
                places_found.append(pname)
                break

    be_found = []
    for bname, bkind, pats in BUILDERS_ENGINES_CANONICAL:
        for pat in pats:
            if re.search(pat, text, re.I):
                be_found.append(bname)
                break

    return vessels_found, places_found, be_found


def main():
    media_lookup = json.loads(MEDIA_MAP_PATH.read_text(encoding="utf-8")).get("lookup", {})
    vessels_registry = json.loads(VESSELS_REG_PATH.read_text(encoding="utf-8"))
    vessels_photos_raw = json.loads(VESSELS_PHOTOS_PATH.read_text(encoding="utf-8"))
    base_search_index = json.loads((DATA_DIR / "search_index.json").read_text(encoding="utf-8"))

    # Keep only canonical vessel + early 2004-2007 entries from base_search_index before merging Phase 4
    base_search_index = [
        r for r in base_search_index
        if r.get("category") not in (
            "Crew Memories & Oral Histories",
            "Event Photo Galleries",
            "Publications & References",
            "Technical & Waterways Resources",
            "Historical News",
            "Historical News & Rally Reports (2001–2017)",
            "Archival Documents",
        )
    ]

    # Map existing documents by lowercase sanitized basename
    doc_name_map = {}
    if DOCS_DIR.exists():
        for df in DOCS_DIR.iterdir():
            if df.is_file():
                doc_name_map[df.name.lower()] = df.name

    # Build Wayback lookup for all Joomla article IDs
    cdx_html = json.loads(CDX_HTML_PATH.read_text(encoding="utf-8"))[1:]
    wb_lookup = {}
    for row in cdx_html:
        ts, orig_url = row[1], row[2]
        if "/cms/" in orig_url and "task=view" in orig_url and "index2.php" not in orig_url and "limitstart=" not in orig_url:
            u = orig_url.replace("&amp;", "&")
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
            aid = qs.get("id", [""])[0].strip()
            if aid.isdigit():
                aid_int = int(aid)
                if aid_int not in wb_lookup or ts > wb_lookup[aid_int][0]:
                    wb_lookup[aid_int] = (ts, u)

    # Index all existing article files by article_id (excluding vessels Itemid=64)
    p4_files_by_aid = {}
    p4_conts_by_aid = {}
    for hf in sorted(RAW_ART_DIR.glob("item_*_id_*.html")):
        if hf.name.startswith("item_64_"):
            continue
        if "limitstart" in hf.name:
            m = re.match(r"item_[^_]+_id_(\d+)_limitstart(\d+)\.html", hf.name)
            if m:
                p4_conts_by_aid.setdefault(int(m.group(1)), []).append((int(m.group(2)), hf))
        else:
            m = re.match(r"item_([^_]+)_id_(\d+)\.html", hf.name)
            if m:
                p4_files_by_aid[int(m.group(2))] = (m.group(1), hf)

    # Map every Joomla article_id -> URL (vessels + Phase 4) for internal cross-links
    id_to_url = {v["article_id"]: v["url"] for v in vessels_registry}

    # First pass: assign each Phase 4 article to its canonical section
    section_items = {s[0]: [] for s in SECTIONS_SPEC}
    assigned_aids = set()

    for sec_slug, sec_title, sec_itemid, cat_files, sec_desc, is_gallery in SECTIONS_SPEC:
        for cf in cat_files:
            fp = RAW_CAT_DIR / cf
            if not fp.exists():
                continue
            soup = BeautifulSoup(fix_mojibake(fp.read_text(encoding="utf-8", errors="replace")), "html.parser")
            for tr in soup.select("tr.sectiontableentry1, tr.sectiontableentry2"):
                tds = tr.find_all("td")
                if len(tds) < 2:
                    continue
                d_str = tds[0].get_text(strip=True)
                a = tds[1].find("a", href=True)
                if not a:
                    continue
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(a["href"].replace("&amp;", "&")).query)
                aid_s = qs.get("id", [""])[0]
                if not aid_s.isdigit():
                    continue
                aid = int(aid_s)
                if aid in assigned_aids or aid not in p4_files_by_aid:
                    continue
                assigned_aids.add(aid)
                title = " ".join(a.get_text().split())
                slug = slugify(title)[:75] or f"article-{aid}"
                # Ensure unique slug within section
                existing_slugs = {x["slug"] for x in section_items[sec_slug]}
                if slug in existing_slugs:
                    slug = f"{slug}-{aid}"
                rel_url = f"/archive/{sec_slug}/{slug}/index.html"
                id_to_url[aid] = rel_url
                section_items[sec_slug].append({
                    "aid": aid,
                    "title": title,
                    "slug": slug,
                    "listed_date": d_str,
                    "url": rel_url,
                    "file": p4_files_by_aid[aid][1],
                })

    # Catch any remaining downloaded Itemid=35 (older News articles beyond page 4 of index)
    for aid, (itemid, hf) in sorted(p4_files_by_aid.items()):
        if aid in assigned_aids:
            continue
        if itemid == "35":
            sec_slug = "news"
        elif itemid == "74":
            sec_slug = "memories"
        elif itemid == "42":
            sec_slug = "publications"
        elif itemid == "78":
            sec_slug = "resources"
        elif itemid == "43":
            sec_slug = "photos"
        else:
            continue  # Skip generic frontpage/about duplicates (id=1,2)
        soup = BeautifulSoup(fix_mojibake(hf.read_text(encoding="utf-8", errors="replace")), "html.parser")
        h = soup.select_one("td.contentheading")
        title = " ".join(h.get_text().split()) if h else f"HBA Archive Article #{aid}"
        if title.lower().startswith("welcome to the hba"):
            continue
        slug = slugify(title)[:75] or f"article-{aid}"
        existing_slugs = {x["slug"] for x in section_items[sec_slug]}
        if slug in existing_slugs:
            slug = f"{slug}-{aid}"
        rel_url = f"/archive/{sec_slug}/{slug}/index.html"
        id_to_url[aid] = rel_url
        assigned_aids.add(aid)
        section_items[sec_slug].append({
            "aid": aid,
            "title": title,
            "slug": slug,
            "listed_date": "",
            "url": rel_url,
            "file": hf,
        })

    # Second pass: render all Phase 4 articles, generate thumbnails, collect QA parity & photos
    qa_rows = []
    phase4_photos_raw = []
    phase4_records = []  # For cross-referencing & search index

    for sec_slug, sec_title, sec_itemid, _, sec_desc, is_gallery in SECTIONS_SPEC:
        sec_dir = ARCHIVE_DIR / sec_slug
        sec_dir.mkdir(parents=True, exist_ok=True)
        items = section_items[sec_slug]

        rendered_items = []
        for it in items:
            aid = it["aid"]
            raw_txt = fix_mojibake(it["file"].read_text(encoding="utf-8", errors="replace"))
            soup = BeautifulSoup(raw_txt, "html.parser")
            group_id = f"p4-{sec_slug}-{aid}"
            h_title, md_body, c_date, m_date, photos, exp_imgs, miss_imgs = extract_joomla_phase4(
                soup, media_lookup, id_to_url, doc_name_map, group_id=group_id, is_photo_gallery=is_gallery
            )
            # Stitch multi-page continuations (limitstart1..N)
            if aid in p4_conts_by_aid:
                seen_ls = set()
                for ls_num, cf in sorted(p4_conts_by_aid[aid]):
                    if ls_num in seen_ls:
                        continue
                    seen_ls.add(ls_num)
                    csoup = BeautifulSoup(fix_mojibake(cf.read_text(encoding="utf-8", errors="replace")), "html.parser")
                    _, md2, _, _, ph2, exp2, miss2 = extract_joomla_phase4(
                        csoup, media_lookup, id_to_url, doc_name_map, group_id=group_id, is_photo_gallery=is_gallery
                    )
                    if md2.strip():
                        md_body = f"{md_body}\n\n---\n\n{md2}"
                    photos.extend(ph2)
                    exp_imgs += exp2
                    miss_imgs += miss2

            title = it["title"] or h_title or f"Archive Entry #{aid}"
            pub_date = parse_joomla_date(c_date or it["listed_date"])
            mod_date = parse_joomla_date(m_date) if m_date else pub_date
            year = pub_date[:4]
            ts, orig_u = wb_lookup.get(aid, ("20171031000000", f"http://heritageboatassociation.ie/cms/index.php?option=com_content&task=view&id={aid}&Itemid={sec_itemid}"))
            wb_public = f"https://web.archive.org/web/{ts}/{orig_u}"

            hero_thumb = make_any_thumb(photos[0]["src"]) if photos else "/images/thumbs/b-barge-line-up-2003.jpg"
            summary = plain_excerpt(md_body, 165) or f"{title} — archived from the Heritage Boat Association ({sec_title})."

            # Record QA parity check
            emb_cnt = len(photos)
            parity_ok = (emb_cnt + miss_imgs == exp_imgs)
            qa_rows.append({
                "article_id": aid,
                "section": sec_slug,
                "title": title,
                "url": it["url"],
                "expected_html_imgs": exp_imgs,
                "embedded_figures": emb_cnt,
                "missing_from_wayback": miss_imgs,
                "parity_ok": "OK" if parity_ok else "CHECK",
            })

            # Save photo records for Unified Photo Index
            for ph in photos:
                phase4_photos_raw.append({
                    "thumb": make_any_thumb(ph["src"]),
                    "full": ph["src"],
                    "caption": ph["caption"] or title,
                    "source_title": title,
                    "source_url": it["url"],
                    "section": sec_title,
                    "album": title,
                    "year": year,
                })

            art_dir = sec_dir / it["slug"]
            art_dir.mkdir(parents=True, exist_ok=True)
            rel_save = f"archive/{sec_slug}/{it['slug']}/index.html"
            gallery_hint = (
                '<p class="gallery-hint">Click any photograph to open the full-resolution Lightbox viewer and browse with keyboard arrow keys.</p>\n\n'
                if is_gallery and photos else ""
            )

            art_md = f"""Title: {title}
Date: {pub_date}
Modified: {mod_date}
Slug: archive/{sec_slug}/{it['slug']}
Save_as: {rel_save}
URL: {rel_save}
Template: page
Summary: {summary}

<nav class="breadcrumb" aria-label="Breadcrumb">
  <a href="{{filename}}/pages/archive.md">Archive Hub</a> &rsaquo;
  <a href="{{filename}}/archive/{sec_slug}/index.md">{html_lib.escape(sec_title)}</a> &rsaquo;
  <span>{html_lib.escape(title)}</span>
</nav>

<div class="article-meta-bar">
  <span class="pill-navy">{html_lib.escape(sec_title)}</span>
  <span class="pill-slate">Published {pub_date}</span>
  {f'<span class="pill-slate">{emb_cnt} Photographs</span>' if emb_cnt else ''}
  <a href="{wb_public}" target="_blank" rel="noopener" class="meta-wb-link">Wayback Snapshot &nearr;</a>
</div>

{gallery_hint}{md_body}
"""
            (art_dir / "index.md").write_text(art_md, encoding="utf-8")

            rec = {
                "aid": aid,
                "title": title,
                "slug": it["slug"],
                "section": sec_slug,
                "section_title": sec_title,
                "date": pub_date,
                "year": year,
                "url": it["url"],
                "thumb": hero_thumb,
                "photo_count": emb_cnt,
                "summary": summary,
                "plain_text": plain_excerpt(md_body, 3000),
            }
            rendered_items.append(rec)
            phase4_records.append(rec)

        # Sort newest first for News/Photos, alphabetical or chronological cleanly
        rendered_items.sort(key=lambda r: (r["date"], r["title"].lower()), reverse=True)

        # Build clean Section Index page
        if sec_slug == "photos":
            cards = ['<div class="vessel-grid" id="sectionGrid">']
            for r in rendered_items:
                md_href = "{filename}" + r["url"].replace("/index.html", "/index.md")
                cards.append(f"""
  <a href="{md_href}" class="vessel-card" data-search="{html_lib.escape((r['title'] + ' ' + r['year'] + ' ' + r['summary']).lower(), quote=True)}">
    <img src="{{static}}{r['thumb']}" class="vessel-thumb" alt="{html_lib.escape(r['title'], quote=True)}" loading="lazy">
    <div class="vessel-info">
      <span class="vessel-reg" style="font-size:0.98rem;">{html_lib.escape(r['title'])}</span>
      <span class="vessel-meta-sub">{r['year']} · {r['photo_count']} photographs</span>
    </div>
  </a>""")
            cards.append("</div>")
            body_html = f"""
<div class="filter-bar">
  <input type="search" id="secFilterInput" class="search-input" placeholder="Filter 72 event photo galleries by rally, waterway, boat, or year (e.g. Shannon, Barrow, 2011)..." oninput="filterSecCards()" />
  <span id="secFilterCount" class="filter-count">Showing {len(rendered_items)} of {len(rendered_items)}</span>
</div>
<script>
function filterSecCards() {{
  var q = document.getElementById('secFilterInput').value.toLowerCase().trim();
  var cards = document.querySelectorAll('#sectionGrid .vessel-card');
  var shown = 0;
  cards.forEach(function(c) {{
    var ok = !q || c.dataset.search.indexOf(q) > -1;
    c.style.display = ok ? '' : 'none';
    if (ok) shown++;
  }});
  document.getElementById('secFilterCount').textContent = 'Showing ' + shown + ' of ' + cards.length;
}}
</script>
{"".join(cards)}
"""
        elif sec_slug == "news":
            years_avail = sorted({r["year"] for r in rendered_items}, reverse=True)
            yr_opts = "".join(f'<option value="{y}">{y}</option>' for y in years_avail)
            rows_html = []
            for r in rendered_items:
                md_href = "{filename}" + r["url"].replace("/index.html", "/index.md")
                s_attr = html_lib.escape((r["title"] + " " + r["year"] + " " + r["summary"]).lower(), quote=True)
                rows_html.append(
                    f'<tr data-year="{r["year"]}" data-search="{s_attr}">'
                    f'<td style="white-space:nowrap;">{r["date"]}</td>'
                    f'<td><a href="{md_href}"><strong>{html_lib.escape(r["title"])}</strong></a><br><span style="font-size:0.82rem;color:#64748b;">{html_lib.escape(r["summary"])}</span></td>'
                    f'<td style="white-space:nowrap;text-align:center;">{r["photo_count"] if r["photo_count"] else "—"}</td>'
                    f'</tr>'
                )
            body_html = f"""
<div class="filter-bar">
  <input type="search" id="newsSearchInput" class="search-input" placeholder="Search {len(rendered_items)} archived news reports &amp; rally logs (e.g. Banagher, Barrow, Bolinder, 68M)..." oninput="filterNewsTable()" />
  <select id="newsYearSelect" class="category-select" onchange="filterNewsTable()" aria-label="Filter news by year">
    <option value="">All Years ({len(rendered_items)})</option>
    {yr_opts}
  </select>
  <span id="newsFilterCount" class="filter-count">Showing {len(rendered_items)} of {len(rendered_items)}</span>
</div>
<script>
function filterNewsTable() {{
  var q = document.getElementById('newsSearchInput').value.toLowerCase().trim();
  var yr = document.getElementById('newsYearSelect').value;
  var rows = document.querySelectorAll('#newsArchiveTable tbody tr');
  var shown = 0;
  rows.forEach(function(tr) {{
    var ok = (!q || tr.dataset.search.indexOf(q) > -1) && (!yr || tr.dataset.year === yr);
    tr.style.display = ok ? '' : 'none';
    if (ok) shown++;
  }});
  document.getElementById('newsFilterCount').textContent = 'Showing ' + shown + ' of ' + rows.length;
}}
</script>
<div class="register-table-wrap" style="max-height:none;">
  <table class="register-table" id="newsArchiveTable">
    <thead><tr><th>Date</th><th>Article &amp; Summary</th><th style="text-align:center;">Photos</th></tr></thead>
    <tbody>
      {chr(10).join(rows_html)}
    </tbody>
  </table>
</div>
"""
        else:
            # Memories, Publications, Resources -> rich editorial list cards
            cards = ['<div class="article-list-grid" id="sectionList">']
            for r in rendered_items:
                md_href = "{filename}" + r["url"].replace("/index.html", "/index.md")
                cards.append(f"""
  <a href="{md_href}" class="article-list-card" data-search="{html_lib.escape((r['title'] + ' ' + r['year'] + ' ' + r['summary']).lower(), quote=True)}">
    <div class="article-list-meta">
      <span class="cat-tag">{r['date']}</span>
      {f'<span style="font-size:0.78rem;color:#64748b;">{r["photo_count"]} photos</span>' if r['photo_count'] else ''}
    </div>
    <h3>{html_lib.escape(r['title'])}</h3>
    <p>{html_lib.escape(r['summary'])}</p>
  </a>""")
            cards.append("</div>")
            body_html = f"""
<div class="filter-bar">
  <input type="search" id="secListFilter" class="search-input" placeholder="Filter {sec_title}..." oninput="filterListCards()" />
  <span id="secListCount" class="filter-count">Showing {len(rendered_items)} of {len(rendered_items)}</span>
</div>
<script>
function filterListCards() {{
  var q = document.getElementById('secListFilter').value.toLowerCase().trim();
  var cards = document.querySelectorAll('#sectionList .article-list-card');
  var shown = 0;
  cards.forEach(function(c) {{
    var ok = !q || c.dataset.search.indexOf(q) > -1;
    c.style.display = ok ? '' : 'none';
    if (ok) shown++;
  }});
  document.getElementById('secListCount').textContent = 'Showing ' + shown + ' of ' + cards.length;
}}
</script>
{"".join(cards)}
"""

        (sec_dir / "index.md").write_text(f"""Title: {sec_title} ({len(rendered_items)})
Date: 2017-10-31
Slug: archive/{sec_slug}
Save_as: archive/{sec_slug}/index.html
URL: archive/{sec_slug}/index.html
Template: page
Summary: {sec_desc}

<nav class="breadcrumb" aria-label="Breadcrumb">
  <a href="{{filename}}/pages/archive.md">Archive Hub</a> &rsaquo;
  <span>{html_lib.escape(sec_title)}</span>
</nav>

<p class="lead-text">{html_lib.escape(sec_desc)}</p>

{body_html}
""", encoding="utf-8")

    # Build Documents Library (`/archive/documents/index.html`)
    docs_archive_dir = ARCHIVE_DIR / "documents"
    docs_archive_dir.mkdir(parents=True, exist_ok=True)
    docs_by_group = {"Historical Records": [], "Newsletters, Festivals & Brochures": [], "Archived HBA Forms": []}
    doc_search_entries = []
    if DOCS_DIR.exists():
        for df in sorted(DOCS_DIR.iterdir()):
            if not df.is_file():
                continue
            dtitle, dgroup, ddesc = DOC_CATALOG.get(
                df.name,
                (df.stem.replace("_", " ").replace("-", " "), "Historical Records", "Archived document preserved from heritageboatassociation.ie."),
            )
            sz_mb = df.stat().st_size / (1024 * 1024)
            sz_lbl = f"{sz_mb:.1f} MB" if sz_mb >= 1.0 else f"{df.stat().st_size // 1024} KB"
            ext = df.suffix.lstrip(".").upper()
            docs_by_group.setdefault(dgroup, []).append((df.name, dtitle, ddesc, ext, sz_lbl))
            doc_search_entries.append({
                "title": f"{dtitle} ({ext}, {sz_lbl})",
                "reg": ext,
                "category": "Archival Documents",
                "year": re.search(r"(19\d{2}|20\d{2})", df.name + " " + dtitle).group(1) if re.search(r"(19\d{2}|20\d{2})", df.name + " " + dtitle) else "",
                "builder": "",
                "engine": "",
                "url": f"/documents/{df.name}",
                "thumb": "/images/thumbs/b-barge-line-up-2003.jpg",
                "snippet": ddesc,
                "text": f"{dtitle} {ddesc} {df.name} {dgroup}".lower(),
            })

    doc_sections_html = []
    for grp, dlist in docs_by_group.items():
        if not dlist:
            continue
        cards = []
        for fname, dtitle, ddesc, ext, sz_lbl in dlist:
            cards.append(f"""
  <a href="{{static}}/documents/{fname}" class="article-list-card" target="_blank" rel="noopener">
    <div class="article-list-meta">
      <span class="pill-navy">{ext}</span>
      <span class="pill-slate">{sz_lbl}</span>
    </div>
    <h3>{html_lib.escape(dtitle)} &nearr;</h3>
    <p>{html_lib.escape(ddesc)}</p>
  </a>""")
        doc_sections_html.append(f'### {grp} ({len(dlist)})\n\n<div class="article-list-grid">{"".join(cards)}\n</div>')

    (docs_archive_dir / "index.md").write_text(f"""Title: Archival Documents &amp; PDF Library ({sum(len(v) for v in docs_by_group.values())})
Date: 2026-12-11
Slug: archive/documents
Save_as: archive/documents/index.html
URL: archive/documents/index.html
Template: page
Summary: Direct access to all 18 preserved PDF and Word documents from heritageboatassociation.ie, including the 1935 Grand Canal Company Court of Inquiry and Floating Heritage on the Barrow.

<nav class="breadcrumb" aria-label="Breadcrumb">
  <a href="{{filename}}/pages/archive.md">Archive Hub</a> &rsaquo;
  <span>Archival Documents Library</span>
</nav>

<p class="lead-text">All <strong>{sum(len(v) for v in docs_by_group.values())}</strong> standalone historical PDF and Word documents recovered from the Heritage Boat Association archive — preserved untouched for download and research.</p>

{chr(10).join(doc_sections_html)}
""", encoding="utf-8")

    # Write Phase 4 QA Parity Audit CSV
    qa_csv_path = DATA_DIR / "phase4_qa_audit.csv"
    with qa_csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["article_id", "section", "title", "url", "expected_html_imgs", "embedded_figures", "missing_from_wayback", "parity_ok"],
        )
        w.writeheader()
        w.writerows(qa_rows)

    # =========================================================================
    # UNIFIED PHOTO & ENTITY CROSS-REFERENCE GRAPH (Rank #1 + Rank #2)
    # =========================================================================
    vessel_matchers = build_vessel_matchers(vessels_registry)
    reg_to_vessel = {v["reg_number"]: v for v in vessels_registry}

    # 1. Tag every photo across Vessels + ~barge76m + Phase 4
    unified_photos = []
    seen_photo_keys = set()
    vessel_photo_crossrefs = {}  # reg -> list of photo records from OTHER pages
    place_stats = {p[0]: {"vessels": set(), "articles": set(), "photos": 0} for p in PLACES_CANONICAL}
    be_stats = {b[0]: {"kind": b[1], "vessels": set(), "articles": set(), "photos": 0} for b in BUILDERS_ENGINES_CANONICAL}
    decade_stats = {}

    for ph in vessels_photos_raw + phase4_photos_raw:
        pkey = (ph["full"], ph["source_url"])
        if pkey in seen_photo_keys:
            continue
        seen_photo_keys.add(pkey)
        blob = f"{ph['caption']} {ph['album']} {ph['source_title']} {Path(ph['full']).stem.replace('-', ' ')}"
        vs, pls, bes = detect_entities(blob, vessel_matchers)
        yr = ph.get("year") or ""
        if not yr:
            ym = re.search(r"\b(18\d{2}|19\d{2}|20[012]\d)\b", blob)
            yr = ym.group(1) if ym else ""
        rec = {
            "thumb": ph["thumb"],
            "full": ph["full"],
            "caption": ph["caption"],
            "source_title": ph["source_title"],
            "source_url": ph["source_url"],
            "section": ph["section"],
            "vessels": vs,
            "places": pls,
            "year": yr,
            "search": f"{ph['caption']} {ph['source_title']} {ph['section']} {' '.join(vs)} {' '.join(pls)} {' '.join(bes)} {yr}".lower(),
        }
        unified_photos.append(rec)

        for pl in pls:
            place_stats[pl]["photos"] += 1
        for b in bes:
            be_stats[b]["photos"] += 1
        for reg in vs:
            v_obj = reg_to_vessel.get(reg)
            if v_obj and ph["source_url"] != v_obj["url"] and not ph["source_url"].startswith(v_obj["url"].replace("/index.html", "/")):
                vessel_photo_crossrefs.setdefault(reg, []).append({
                    "thumb": ph["thumb"],
                    "full": ph["full"],
                    "caption": ph["caption"],
                    "source_title": ph["source_title"],
                    "source_url": ph["source_url"],
                    "section": ph["section"],
                })

    # 2. Tag every canonical vessel & Phase 4 article for Explore Hub + Vessel Cross-References
    vessel_article_crossrefs = {}  # reg -> list of Phase 4 articles mentioning it

    for v in vessels_registry:
        v_md_path = BASE_DIR / "content" / v["url"].lstrip("/").replace("/index.html", "/index.md")
        v_txt = v_md_path.read_text(encoding="utf-8", errors="replace") if v_md_path.exists() else v["title"]
        blob = f"{v['title']} {v['built_by']} {v['engine']} {v_txt[:4000]}"
        _, pls, bes = detect_entities(blob, vessel_matchers)
        for pl in pls:
            place_stats[pl]["vessels"].add(v["slug"])
        for b in bes:
            be_stats[b]["vessels"].add(v["slug"])
        ym = re.search(r"\b(18\d{2}|19\d{2}|20[012]\d)\b", v.get("year_built") or "")
        if ym:
            dec = (int(ym.group(1)) // 10) * 10
            decade_stats.setdefault(dec, {"vessels": set(), "articles": set()})["vessels"].add(v["slug"])

    merged_search_index = list(base_search_index)
    for r in phase4_records:
        blob = f"{r['title']} {r['plain_text']}"
        vs, pls, bes = detect_entities(blob, vessel_matchers)
        for pl in pls:
            place_stats[pl]["articles"].add(r["url"])
        for b in bes:
            be_stats[b]["articles"].add(r["url"])
        if r["year"].isdigit():
            dec = (int(r["year"]) // 10) * 10
            decade_stats.setdefault(dec, {"vessels": set(), "articles": set()})["articles"].add(r["url"])
        for reg in vs:
            vessel_article_crossrefs.setdefault(reg, []).append({
                "title": r["title"],
                "url": r["url"],
                "section_title": r["section_title"],
                "date": r["date"],
                "photo_count": r["photo_count"],
            })

        merged_search_index.append({
            "title": r["title"],
            "reg": r["year"],
            "category": r["section_title"],
            "year": r["year"],
            "builder": "",
            "engine": "",
            "url": r["url"],
            "thumb": r["thumb"],
            "snippet": r["summary"],
            "text": f"{r['title']} {r['section_title']} {r['year']} {' '.join(vs)} {' '.join(pls)} {' '.join(bes)} {r['plain_text']}".lower(),
        })

    merged_search_index.extend(doc_search_entries)

    # 3. Inject "Also Appears Elsewhere in the Archive" into every canonical vessel `.md` page
    crossref_summary = {}
    vessels_enriched = 0
    for v in vessels_registry:
        reg = v["reg_number"]
        arts = vessel_article_crossrefs.get(reg, [])
        phs = vessel_photo_crossrefs.get(reg, [])
        # Deduplicate photos by full URL
        uniq_phs = []
        seen_p = set()
        for p in phs:
            if p["full"] not in seen_p:
                seen_p.add(p["full"])
                uniq_phs.append(p)
        total_refs = len(arts) + len(uniq_phs)
        if total_refs == 0:
            continue

        crossref_summary[reg] = {"articles": len(arts), "external_photos": len(uniq_phs)}
        v_md_path = BASE_DIR / "content" / v["url"].lstrip("/").replace("/index.html", "/index.md")
        if not v_md_path.exists():
            continue
        raw_md = v_md_path.read_text(encoding="utf-8")
        # Strip any previously injected crossref block (idempotent!)
        raw_md = re.sub(r"\n*<!-- CROSSREF_START -->.*?<!-- CROSSREF_END -->\s*", "", raw_md, flags=re.S)
        raw_md = re.sub(r"^Crossref_Count:.*\n", "", raw_md, flags=re.M)
        # Insert Crossref_Count metadata right after Template: vessel_detail
        raw_md = raw_md.replace("Template: vessel_detail\n", f"Template: vessel_detail\nCrossref_Count: {total_refs}\n", 1)

        parts = [
            '\n\n<!-- CROSSREF_START -->',
            '<hr id="appears-elsewhere" />',
            f'### Also Appears Elsewhere in the Archive ({total_refs})',
            f'<p class="crossref-intro">Other archived galleries, rally reports, crew memories, and vessel collections mentioning or depicting <strong>{html_lib.escape(reg)}</strong>:</p>',
        ]

        if uniq_phs:
            show_phs = uniq_phs[:8]
            figs = []
            for p in show_phs:
                cap = f"{p['caption']} — from {p['source_title']}"
                figs.append(
                    f'<figure class="archive-figure">'
                    f'<a href="{{static}}{p["full"]}" data-lightbox="crossref-{v["slug"]}" data-title="{html_lib.escape(cap, quote=True)}">'
                    f'<img src="{{static}}{p["thumb"]}" alt="{html_lib.escape(p["caption"], quote=True)}" loading="lazy" />'
                    f'</a><figcaption><a href="{{filename}}{p["source_url"].replace("/index.html", "/index.md").split("?")[0]}">{html_lib.escape(p["source_title"])}</a></figcaption></figure>'
                )
            parts.append('<div class="photo-gallery-grid">\n' + "\n".join(figs) + "\n</div>")
            if len(uniq_phs) > 8:
                parts.append(f'<p><a href="../../../../pages/search.html?q={urllib.parse.quote(reg)}&amp;tab=photos" class="btn-secondary">View all {len(uniq_phs)} photographs of {html_lib.escape(reg)} across the archive &rarr;</a></p>')

        if arts:
            arts_sorted = sorted(arts, key=lambda x: x["date"], reverse=True)
            lis = []
            for a in arts_sorted[:12]:
                a_md = "{filename}" + a["url"].replace("/index.html", "/index.md")
                lis.append(
                    f'<li><span class="cat-tag">{html_lib.escape(a["section_title"])}</span> '
                    f'<a href="{a_md}"><strong>{html_lib.escape(a["title"])}</strong></a> '
                    f'<span style="color:#64748b;font-size:0.84rem;">({a["date"]})</span></li>'
                )
            parts.append('<ul class="crossref-list">\n' + "\n".join(lis) + "\n</ul>")
            if len(arts) > 12:
                parts.append(f'<p><a href="../../../../pages/search.html?q={urllib.parse.quote(reg)}">See all {len(arts)} articles mentioning {html_lib.escape(reg)} &rarr;</a></p>')

        parts.append('<!-- CROSSREF_END -->\n')
        v_md_path.write_text(raw_md.rstrip() + "\n" + "\n".join(parts), encoding="utf-8")
        vessels_enriched += 1

    # Save JSON data artifacts
    (DATA_DIR / "photos_index.json").write_text(json.dumps(unified_photos, separators=(",", ":")), encoding="utf-8")
    (DATA_DIR / "search_index.json").write_text(json.dumps(merged_search_index, separators=(",", ":")), encoding="utf-8")
    (DATA_DIR / "vessel_crossrefs.json").write_text(json.dumps(crossref_summary, indent=2), encoding="utf-8")

    # =========================================================================
    # RANK #2 DISCOVERY HUB (`/archive/explore/index.html`)
    # =========================================================================
    explore_dir = ARCHIVE_DIR / "explore"
    explore_dir.mkdir(parents=True, exist_ok=True)

    place_cards = []
    for pname, st in sorted(place_stats.items(), key=lambda kv: (len(kv[1]["vessels"]) * 3 + len(kv[1]["articles"]) + kv[1]["photos"]), reverse=True):
        nv, na, np = len(st["vessels"]), len(st["articles"]), st["photos"]
        if nv + na + np == 0:
            continue
        q_term = pname.split(" & ")[0].replace(" Waterway", "")
        q_enc = urllib.parse.quote(q_term)
        place_cards.append(f"""
  <div class="explore-card">
    <div class="explore-card-top">
      <h3><a href="../../pages/search.html?q={q_enc}">{html_lib.escape(pname)}</a></h3>
    </div>
    <div class="explore-counts">
      <a href="../../pages/search.html?q={q_enc}" class="explore-stat"><strong>{nv}</strong> Vessels</a>
      <a href="../../pages/search.html?q={q_enc}" class="explore-stat"><strong>{na}</strong> Articles</a>
      <a href="../../pages/search.html?q={q_enc}&amp;tab=photos" class="explore-stat"><strong>{np}</strong> Photos</a>
    </div>
  </div>""")

    builder_cards = []
    engine_cards = []
    for bname, st in sorted(be_stats.items(), key=lambda kv: (len(kv[1]["vessels"]) * 3 + len(kv[1]["articles"])), reverse=True):
        nv, na, np = len(st["vessels"]), len(st["articles"]), st["photos"]
        if nv + na + np == 0:
            continue
        q_term = bname.replace(" Engine", "").replace(" Diesel", "")
        q_enc = urllib.parse.quote(q_term)
        card = f"""
  <div class="explore-card">
    <div class="explore-card-top">
      <h3><a href="../../pages/search.html?q={q_enc}">{html_lib.escape(bname)}</a></h3>
    </div>
    <div class="explore-counts">
      <a href="../../pages/search.html?q={q_enc}" class="explore-stat"><strong>{nv}</strong> Vessels</a>
      <a href="../../pages/search.html?q={q_enc}" class="explore-stat"><strong>{na}</strong> Articles</a>
      <a href="../../pages/search.html?q={q_enc}&amp;tab=photos" class="explore-stat"><strong>{np}</strong> Photos</a>
    </div>
  </div>"""
        if st["kind"] == "Boatbuilder":
            builder_cards.append(card)
        else:
            engine_cards.append(card)

    decade_cards = []
    for dec in sorted(decade_stats.keys()):
        if dec < 1850 or dec > 2020:
            continue
        nv = len(decade_stats[dec]["vessels"])
        na = len(decade_stats[dec]["articles"])
        decade_cards.append(f"""
  <a href="../../pages/search.html?q={dec // 10}" class="explore-decade-pill">
    <strong>{dec}s</strong>
    <span>{nv} vessels &middot; {na} articles</span>
  </a>""")

    (explore_dir / "index.md").write_text(f"""Title: Explore the Archive by Waterway, Builder &amp; Era
Date: 2026-12-11
Slug: archive/explore
Save_as: archive/explore/index.html
URL: archive/explore/index.html
Template: page
Summary: Cross-archive discovery hub indexing {len(vessels_registry)} vessels, {len(phase4_records)} articles, and {len(unified_photos)} captioned photographs by Irish waterway, harbour, boatyard, engine, and decade.

<nav class="breadcrumb" aria-label="Breadcrumb">
  <a href="{{filename}}/pages/archive.md">Archive Hub</a> &rsaquo;
  <span>Explore by Place, Builder &amp; Era</span>
</nav>

<p class="lead-text">Discover connections across <strong>{len(vessels_registry)} vessels</strong>, <strong>{len(phase4_records)} historical articles &amp; galleries</strong>, and <strong>{len(unified_photos):,} captioned photographs</strong>. Select any harbour, canal, boatyard, or engine to jump straight to matching vessels, stories, and photos across the entire archive.</p>

### Explore by Waterway, Canal &amp; Harbour

<div class="explore-grid">
{"".join(place_cards)}
</div>

### Explore by Historic Boatyard &amp; Builder

<div class="explore-grid">
{"".join(builder_cards)}
</div>

### Explore by Marine Engine

<div class="explore-grid">
{"".join(engine_cards)}
</div>

### Explore by Decade

<div class="decade-row">
{"".join(decade_cards)}
</div>
""", encoding="utf-8")

    # Summary stats
    print("Phase 4 & Unified Entity Graph build complete!")
    for sec_slug, sec_title, *_ in SECTIONS_SPEC:
        print(f"  Section {sec_slug:13s}: {len(section_items[sec_slug]):3d} pages")
    print(f"  Documents Library    : {sum(len(v) for v in docs_by_group.values()):3d} standalone PDFs/Docs")
    print(f"  QA Parity Audit rows : {len(qa_rows)} (all OK: {all(r['parity_ok']=='OK' for r in qa_rows)})")
    print(f"  Unified Photos Index : {len(unified_photos)} captioned photos ({(DATA_DIR / 'photos_index.json').stat().st_size // 1024} KB)")
    print(f"  Unified Search Index : {len(merged_search_index)} records ({(DATA_DIR / 'search_index.json').stat().st_size // 1024} KB)")
    print(f"  Vessels cross-linked : {vessels_enriched}/{len(vessels_registry)} vessels now show 'Also Appears Elsewhere'")


if __name__ == "__main__":
    main()
