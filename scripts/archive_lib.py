#!/usr/bin/env python3
"""
Shared library for the Friends of Floating Heritage (FFHSIG) Archive Builder.
Consolidates all text normalization, Joomla HTML parsing (with full <td> prose &
caption rescue), thumbnail generation, Lightbox2 rendering, entity extraction,
and declarative 76M Companion Site / Custom Vessel builders.
"""
import html as html_lib
import re
import urllib.parse
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "content"
DATA_DIR = CONTENT_DIR / "data"
ARCHIVE_DIR = CONTENT_DIR / "archive"
THUMBS_DIR = CONTENT_DIR / "images" / "thumbs"
VESSEL_IMG_DIR = CONTENT_DIR / "images" / "vessels"
ARCHIVE_IMG_DIR = CONTENT_DIR / "images" / "archive"

SKIP_IMG_SUBSTRS = (
    "pdf_button", "printButton", "emailButton", "arrow.png", "logo.png",
    "weblink.png", "con_info.png", "M_images/indent", "blank.png", "spacer",
    "menubutton", "headerimage", "hbalogo", "ornamental", "wiwwwlogo",
)

BUILDERS_KNOWN = [
    "Ringsend Dockyard Company", "Vickers (Ireland) Ltd.", "Vickers (Ireland)", "Vickers",
    "Ross & Walpole", "Liffey Dockyard", "Bewley & Webb", "Passage Dock Company, Cork",
    "Passage Dock Company", "Harland & Wolff", "W.J. Yarwood", "Hawker Siddeley",
    "John Tyrrell", "Tyrrell of Arklow", "Dublin Dockyard", "C.J. Broom", "Boot",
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


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def natural_vessel_sort_key(reg_number: str, title: str):
    m = re.match(r"^(?:No\.?\s*|Float\s+No\.?\s*)?(\d+)\s*([A-Za-z]*)", reg_number.strip(), re.I)
    if m:
        return (0, int(m.group(1)), m.group(2).upper(), title.lower())
    return (1, 99999, "", title.lower())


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
    for old, new in {"RhodeBridge": "Rhode Bridge", "P addy": "Paddy", "hand.Peadar": "hand. Peadar"}.items():
        md_text = md_text.replace(old, new)
    # Remove Joomla email-cloak noise
    md_text = re.sub(r"This e-mail address is being protected from spam bots,?\s*you need JavaScript enabled to view it\.?", "", md_text, flags=re.I)

    def _hdr(m):
        inner = m.group(1).strip()
        if "LBTOKEN" in inner or "LIGHTBOXBLOCKTOKEN" in inner:
            return m.group(0)
        return f"#### {inner.title()}"

    md_text = re.sub(r"^\*{2,3}([A-Z0-9][A-Z0-9\s–\-&']{3,50})\*{2,3}\s*$", _hdr, md_text, flags=re.M)
    return md_text


def parse_joomla_date(date_str: str, default: str = "2008-09-01") -> str:
    if not date_str:
        return default
    cleaned = re.sub(r"Last Updated\s*\(\s*|\s*\)", "", date_str).strip()
    cleaned = re.sub(r"^[A-Za-z]+,\s*", "", cleaned).strip()
    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return default


def plain_excerpt(text: str, max_len: int = 180) -> str:
    txt = re.sub(r"<[^>]+>", " ", text)
    txt = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", txt)
    txt = re.sub(r"[#*_`>|]", " ", txt)
    txt = " ".join(txt.split())
    if len(txt) > max_len:
        txt = txt[:max_len].rsplit(" ", 1)[0] + "..."
    return txt


def normalize_spec_key(raw_key: str) -> str:
    k = raw_key.lower().replace(":", "").replace(".", "").strip()
    mapping = {
        "reg number": "reg_number", "registration number": "reg_number", "reg no": "reg_number",
        "previous no's": "former_names", "previous nos": "former_names",
        "built by": "built_by", "builder": "built_by", "designed by": "designer",
        "year": "year_built", "year of build": "year_built", "built": "year_built",
        "construction": "construction", "hull": "construction",
        "length": "length", "loa": "length", "beam": "beam",
        "payload": "payload", "cargo capacity": "payload",
        "draft": "draft", "draught": "draft", "depth": "draft", "current draft": "draft", "draft - original": "draft",
        "weighed": "weighed", "engine": "engine", "engines": "engine",
        "former name": "former_names", "former names": "former_names", "names": "former_names",
        "name": "boat_name", "home base": "home_base", "class": "vessel_class",
    }
    return mapping.get(k, re.sub(r"[^a-z0-9]+", "_", k).strip("_"))


def extract_prose_specs(md_body: str, specs: dict) -> dict:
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
        found = []
        for label, pat in ENGINES_KNOWN:
            m = re.search(pat, md_body, re.I)
            if m:
                snip = " ".join(m.group(0).split()).strip(" ,;-")
                if label.lower() not in " ".join(found).lower():
                    found.append(snip)
            if len(found) >= 2:
                break
        if found:
            specs["engine"] = " / ".join(found)
    if not specs.get("construction"):
        for mat in ["Riveted Steel", "Riveted Iron", "Swedish iron", "Wrought iron", "Steel", "Timber", "Oak", "Wooden"]:
            if mat.lower() in md_body.lower():
                specs["construction"] = mat.title() if mat.islower() else mat
                break
    return specs


def resolve_local_img(src: str, media_lookup: dict) -> str | None:
    if src in media_lookup:
        res = media_lookup[src]
    else:
        p = urllib.parse.unquote(urllib.parse.urlparse(src).path).lower().replace("//", "/")
        res = None
        if not p.startswith("/"):
            for pfx in ("/cms/", "/hbasitespring2007/", "/"):
                cand = (pfx + p.lstrip("/")).replace("//", "/")
                if cand in media_lookup:
                    res = media_lookup[cand]
                    break
        if not res:
            res = media_lookup.get(p)
    if res and res.endswith(".php"):
        return "/images/vessels/b-barge-line-up-2003.jpg"
    return res


def is_decorative_button_img(img_rel: str) -> bool:
    """Detect small legacy Joomla navigation/press-release icon graphics so they don't pollute Photo Search."""
    if not img_rel:
        return True
    name = Path(img_rel).name.lower()
    if any(k in name for k in ("pr-buttons", "buttons-b-parrot", "ivvcc-logo", "logo", "banner-btn")):
        return True
    if name.startswith("buttons-"):
        # Check pixel width — tiny UI/nav icons (<240px) are decorative; larger boat photos are kept
        fp = CONTENT_DIR / img_rel.lstrip("/")
        if fp.exists():
            try:
                with Image.open(fp) as im:
                    if max(im.width, im.height) < 240:
                        return True
            except Exception:
                return True
    return False


def make_thumb(img_rel_path: str, max_width: int = 480) -> str:
    if not img_rel_path or not img_rel_path.startswith("/images/"):
        return img_rel_path
    if img_rel_path.startswith("/images/vessels/"):
        sub = Path(img_rel_path[len("/images/vessels/"):])
        src_file = VESSEL_IMG_DIR / sub
        thumb_rel = sub.with_suffix(".jpg")
    elif img_rel_path.startswith("/images/archive/"):
        sub = Path(img_rel_path[len("/images/archive/"):])
        src_file = ARCHIVE_IMG_DIR / sub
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
                    im = im.resize((max_width, max(1, int(im.height * ratio))), Image.Resampling.LANCZOS)
                im.save(thumb_file, "JPEG", quality=82, optimize=True)
        except Exception:
            return img_rel_path
    return f"/images/thumbs/{thumb_rel.as_posix()}"


def clean_caption_from_filename(img_rel: str) -> str:
    stem = Path(img_rel).stem
    stem = re.sub(
        r"^(?:event-photos-\d{4}-|then-b-w-photos-taken-in-the-1900s-|old-barges-regenerated-recent-photos-\d-|"
        r"2008newsphotos-|winter-2009-2010-|a-trip-to-britain-may-2010-bjg-|buttons-b-|buttons-ww-)",
        "", stem,
    )
    stem = re.sub(r"^(?:w|bw|b|cw)\b[-_ ]*", "", stem)
    out = []
    for w in stem.replace("-", " ").replace("_", " ").split():
        if re.match(r"^\d+[mbe]$", w, re.I) or w.lower() in ("hba", "gcc", "cie", "iwai", "wi", "rnli"):
            out.append(w.upper())
        else:
            out.append(w.capitalize())
    return " ".join(out)


def build_lightbox_figure(img_rel: str, caption: str, group_id: str, use_thumb: bool = True) -> str:
    safe_cap = html_lib.escape(caption or "", quote=True)
    disp = make_thumb(img_rel) if use_thumb else img_rel
    cap_html = f"<figcaption>{html_lib.escape(caption)}</figcaption>" if caption else ""
    return (
        f'<figure class="archive-figure">'
        f'<a href="{{static}}{img_rel}" data-lightbox="{group_id}" data-title="{safe_cap}">'
        f'<img src="{{static}}{disp}" alt="{safe_cap}" loading="lazy" />'
        f'</a>{cap_html}</figure>'
    )


def extract_joomla_article(
    soup: BeautifulSoup,
    media_lookup: dict,
    id_to_url: dict,
    doc_name_map: dict,
    group_id: str,
    is_photo_gallery: bool = False,
    extract_specs: bool = False,
):
    """
    Unified Joomla article extractor WITH full <td> prose & caption rescue!
    Returns dict: heading, specs, md_body, created_date, modified_date, hero_img, hero_caption,
                  photos[], expected_imgs, missing_imgs, rescued_td_texts.
    """
    main_div = soup.select_one("div.main-left-only") or soup
    heading_el = main_div.select_one("td.contentheading")
    heading = " ".join(heading_el.get_text().split()) if heading_el else ""
    content_tables = main_div.select("table.contentpaneopen")
    if len(content_tables) < 2:
        return {
            "heading": heading, "specs": {}, "md_body": "", "created_date": None,
            "modified_date": None, "hero_img": None, "hero_caption": None,
            "photos": [], "expected_imgs": 0, "missing_imgs": 0, "rescued_td_texts": 0,
        }

    body_table = content_tables[-1]
    create_td = body_table.select_one("td.createdate")
    c_date = create_td.get_text(strip=True) if create_td else None
    if create_td:
        create_td.decompose()
    mod_td = body_table.select_one("td.modifydate")
    m_date = mod_td.get_text(strip=True) if mod_td else None
    if mod_td:
        mod_td.decompose()

    for junk in body_table.select("table.contenttoc, div.pagenavcounter, span.pagenav, div.pagenavbar, td.buttonheading, script, noscript, style"):
        junk.decompose()

    specs = {}
    hero_img = None
    hero_caption = None

    if extract_specs:
        for p in body_table.find_all(["p", "div", "b", "strong"]):
            if p.get_text(strip=True).lower() == "technical details":
                p.decompose()
        spec_markers = ["Technical Details", "Built By", "Reg Number", "Reg. No", "Reg No:", "Year of Build", "LOA", "Names:"]
        for tbl in list(body_table.find_all("table")):
            txt = tbl.get_text()
            hits = sum(1 for m in spec_markers if m.lower() in txt.lower())
            has_dims = ("length" in txt.lower() or "loa" in txt.lower()) and any(x in txt.lower() for x in ("beam", "draft", "year"))
            if "technical details" in txt.lower() or hits >= 2 or has_dims:
                first_img = tbl.find("img")
                if first_img and first_img.get("src"):
                    cand = resolve_local_img(first_img["src"].strip(), media_lookup)
                    if cand and (CONTENT_DIR / cand.lstrip("/")).exists():
                        hero_img = cand
                        ptd = first_img.find_parent("td")
                        hero_caption = (" ".join(ptd.get_text().split()) if ptd else "") or first_img.get("alt") or first_img.get("title") or ""
                for tr in tbl.find_all("tr"):
                    tds = tr.find_all("td")
                    data_tds = [td for td in tds if not td.find("img") and td.get_text(strip=True)]
                    if len(data_tds) >= 2:
                        rk = " ".join(data_tds[0].get_text().split())
                        rv = " / ".join(
                            [" ".join(p.get_text().split()) for p in data_tds[1].find_all("p") if p.get_text(strip=True)]
                        ) or " ".join(data_tds[1].get_text().split())
                        if rk and rv and len(rk) < 40:
                            specs[normalize_spec_key(rk)] = rv
                tbl.decompose()
                break

    expected_imgs = 0
    missing_imgs = 0
    rescued_td_texts = 0
    photos = []

    # Normalize all remaining images
    for img in list(body_table.find_all("img")):
        src = (img.get("src") or "").strip()
        if not src or any(x in src.lower() for x in SKIP_IMG_SUBSTRS):
            img.decompose()
            continue
        expected_imgs += 1
        local_src = resolve_local_img(src, media_lookup)
        if not local_src or not (CONTENT_DIR / local_src.lstrip("/")).exists():
            missing_imgs += 1
            note = soup.new_tag("em")
            note.string = f"[Historical image not captured in Internet Archive: {Path(urllib.parse.unquote(src)).name}]"
            img.replace_with(note)
            continue
        cap = (img.get("title") or img.get("alt") or "").strip()
        if cap.lower().endswith((".jpg", ".jpeg", ".gif", ".png")):
            cap = ""
        img["src"] = local_src
        img["alt"] = cap

    # Rewrite internal Joomla & local document links BEFORE extracting table prose!
    for a in list(body_table.find_all("a")):
        href = (a.get("href") or "").replace("&amp;", "&").strip()
        if "<script" in href.lower() or "document.write" in href.lower():
            a.decompose()
            continue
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

    # Convert layout tables containing images WHILE RESCUING ALL <td> PROSE & CAPTIONS!
    lightbox_blocks = {}
    tc = 0
    for tbl in list(body_table.find_all("table")):
        if tbl.find_parent("table") and tbl.find_parent("table") != body_table:
            continue  # handle outer layout table cleanly
        imgs = [im for im in tbl.find_all("img") if (im.get("src") or "").startswith("/images/")]
        if not imgs:
            continue

        # Rescue text cells inside the table:
        # 1. Text inside the same <td> as a single image (or right below it in next <tr>) -> caption if short (<160 chars), else prose
        # 2. Separate <td> cells with prose paragraphs -> preserved cleanly above the photo grid!
        prose_blocks = []
        rows = tbl.find_all("tr")
        used_caption_tds = set()

        # First pair image rows with an immediately following text-only caption row of same column count
        for r_idx, tr in enumerate(rows):
            tds = tr.find_all("td", recursive=False) or tr.find_all("td")
            if r_idx + 1 < len(rows):
                next_tds = rows[r_idx + 1].find_all("td", recursive=False) or rows[r_idx + 1].find_all("td")
                if len(tds) == len(next_tds):
                    for c_i, td in enumerate(tds):
                        im = td.find("img")
                        ntd = next_tds[c_i]
                        if im and (im.get("src") or "").startswith("/images/") and not ntd.find("img"):
                            ntxt = " ".join(ntd.get_text().split())
                            if 3 < len(ntxt) < 170 and "prev - next" not in ntxt.lower() and "last updated" not in ntxt.lower():
                                if not im.get("alt"):
                                    im["alt"] = ntxt
                                elif ntxt.lower() not in im["alt"].lower():
                                    im["alt"] = f"{im['alt']} — {ntxt}"
                                used_caption_tds.add(id(ntd))
                                rescued_td_texts += 1

        # Next inspect every <td> in the table for remaining text (same-cell caption or prose essay)
        for td in tbl.find_all("td"):
            if id(td) in used_caption_tds or td.find("table"):
                continue
            txt = " ".join(td.get_text().split())
            if not txt or len(txt) <= 3:
                continue
            low_t = txt.lower()
            if any(skip in low_t for skip in ("prev - next", "last updated (", "page 1 of")):
                continue
            im = td.find("img")
            if im and (im.get("src") or "").startswith("/images/") and len(txt) < 170:
                if not im.get("alt"):
                    im["alt"] = txt
                elif txt.lower() not in im["alt"].lower():
                    im["alt"] = f"{im['alt']} — {txt}"
                rescued_td_texts += 1
            else:
                # Preserve full prose paragraph (including links) cleanly via markdownify!
                td_clone = BeautifulSoup(str(td), "html.parser")
                for c_im in td_clone.find_all("img"):
                    c_im.decompose()
                p_md = polish_text(md(str(td_clone), heading_style="ATX").replace("\xa0", " ")).strip()
                if p_md and len(p_md) > 3:
                    prose_blocks.append(p_md)
                    rescued_td_texts += 1

        figs = []
        for im in imgs:
            cap = (im.get("alt") or "").strip() or clean_caption_from_filename(im["src"])
            photos.append({"src": im["src"], "caption": cap})
            figs.append(build_lightbox_figure(im["src"], cap, group_id, use_thumb=(len(imgs) >= 2 or is_photo_gallery)))

        grid_cls = "photo-gallery-grid is-wide-grid" if is_photo_gallery else ("photo-gallery-grid" if len(imgs) >= 2 else "single-photo-wrap")
        gallery_html = f'<div class="{grid_cls}">\n' + "\n".join(figs) + "\n</div>"
        combined = ("\n\n".join(prose_blocks) + "\n\n" + gallery_html) if prose_blocks else gallery_html

        tok = f"FFHLBTOKEN{tc}END"
        tc += 1
        lightbox_blocks[tok] = combined
        p_r = soup.new_tag("p")
        p_r.string = tok
        tbl.replace_with(p_r)

    # Wrap remaining standalone inline images
    for img in list(body_table.find_all("img")):
        src = img.get("src", "")
        if not src.startswith("/images/"):
            continue
        cap = (img.get("alt") or "").strip() or clean_caption_from_filename(src)
        photos.append({"src": src, "caption": cap})
        if extract_specs and hero_img is None and not is_photo_gallery:
            hero_img = src
            hero_caption = cap
            img.decompose()
            continue
        tok = f"FFHLBTOKEN{tc}END"
        tc += 1
        lightbox_blocks[tok] = build_lightbox_figure(src, cap, group_id, use_thumb=is_photo_gallery)
        parent_a = img.find_parent("a")
        p_r = soup.new_tag("p")
        p_r.string = tok
        if parent_a and not parent_a.get_text(strip=True):
            parent_a.replace_with(p_r)
        else:
            img.replace_with(p_r)

    for tag in body_table.find_all(True):
        if tag.name in ("font", "span") or ":" in tag.name:
            tag.unwrap()

    content_td = body_table.find("td")
    inner_html = content_td.decode_contents() if content_td else str(body_table)
    md_body = polish_text(md(inner_html, heading_style="ATX").replace("\xa0", " "))
    for tok, bhtml in lightbox_blocks.items():
        md_body = re.sub(r"\*{0,3}" + re.escape(tok) + r"\*{0,3}", f"\n\n{bhtml}\n\n", md_body)
    md_body = re.sub(r"\n{3,}", "\n\n", md_body).strip()

    # For photo galleries with loose figures, wrap ONLY consecutive <figure> lines so prose keeps Markdown parsing
    if is_photo_gallery and '<figure class="archive-figure">' in md_body and 'class="photo-gallery-grid' not in md_body:
        lines_out, fig_buf = [], []
        for ln in md_body.splitlines():
            if ln.strip().startswith('<figure class="archive-figure">'):
                fig_buf.append(ln.strip())
            elif not ln.strip() and fig_buf:
                continue
            else:
                if fig_buf:
                    lines_out.append('<div class="photo-gallery-grid is-wide-grid">\n' + "\n".join(fig_buf) + "\n</div>\n")
                    fig_buf = []
                lines_out.append(ln)
        if fig_buf:
            lines_out.append('<div class="photo-gallery-grid is-wide-grid">\n' + "\n".join(fig_buf) + "\n</div>")
        md_body = re.sub(r"\n{3,}", "\n\n", "\n".join(lines_out)).strip()

    return {
        "heading": heading, "specs": specs, "md_body": md_body,
        "created_date": c_date, "modified_date": m_date,
        "hero_img": hero_img, "hero_caption": hero_caption,
        "photos": photos, "expected_imgs": expected_imgs,
        "missing_imgs": missing_imgs, "rescued_td_texts": rescued_td_texts,
    }


def build_vessel_matchers(vessels_registry: list):
    matchers = []
    generic = {"fox", "shannon", "water", "boat", "barge", "steam", "horse", "float", "anchor", "sunbeam", "venus", "enterprise", "enterprize", "phoenix", "eureka", "whistler", "st patricks"}
    for v in vessels_registry:
        if v["category_slug"] in ("boat-photos", "boatyards-boatbuilders-and-engines"):
            continue
        reg = v["reg_number"].strip()
        pats = []
        if re.match(r"^\d{1,3}[MBE]$", reg, re.I):
            pats.append(re.compile(r"\b" + re.escape(reg) + r"\b", re.I))
        parts = [p.strip() for p in v["title"].split(" - ")]
        cname = parts[1] if (len(parts) >= 2 and re.match(r"^\d+[A-Z]+$", parts[0])) else parts[0]
        cname = re.sub(r"\s*\([^)]*\)", "", cname).strip()
        if cname and len(cname) >= 5 and cname.lower() not in generic and not cname.lower().startswith(("gcc ", "bye ", "royal ", "steam ", "horse ", "dutch ")):
            pats.append(re.compile(r"\b" + re.escape(cname) + r"\b", re.I))
        if pats:
            matchers.append((v, pats))
    return matchers


def detect_entities(text: str, vessel_matchers: list):
    vs, seen_v = [], set()
    for v, pats in vessel_matchers:
        for pat in pats:
            if pat.search(text):
                if v["slug"] not in seen_v:
                    seen_v.add(v["slug"])
                    vs.append(v["reg_number"])
                break
    pls = [pn for pn, pats in PLACES_CANONICAL if any(re.search(p, text, re.I) for p in pats)]
    bes = [bn for bn, _, pats in BUILDERS_ENGINES_CANONICAL if any(re.search(p, text, re.I) for p in pats)]
    return vs, pls, bes
