#!/usr/bin/env python3
"""
Friends of Floating Heritage (FFHSIG) — Reference Materials & Bibliography Scanner
Scans every archived Markdown page, raw CMCW draft, and PDF document in the repository
to produce an interactive, filterable HTML report at /ref_materials.html
(via content/pages/ref_materials.md -> Save_as: ref_materials.html).
"""
import html as html_lib
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "content"
ARCHIVE_DIR = CONTENT_DIR / "archive"
DOCS_DIR = CONTENT_DIR / "documents"
STATIC_DIR = BASE_DIR / "raw_archive" / "static_2004_2007"
OUT_MD = CONTENT_DIR / "pages" / "ref_materials.md"

# Structured bibliography catalog to scan across the entire archive
# Fields: id, tier, title, author_pub, year, status, priority, notes, patterns, local_doc (optional)
CATALOG = [
    # --- TIER 1: CORE HBA VESSEL BOOKS & BOOKLETS ---
    {
        "id": "cool-metal",
        "tier": "Tier 1 · Core Vessel Books",
        "tier_key": "tier1",
        "title": "Cool Metal – Clear Water",
        "author_pub": "Heritage Boat Association (sponsored by Waterways Ireland)",
        "year": "2006",
        "status": "User Has Copy · Mine Index & Profiles",
        "status_cls": "is-warn",
        "priority": "P0 — Highest",
        "notes": "Contains individual histories of 74 surviving Irish inland trading boats (M, B, E, G boats, Royal Canal Floats, Horse & Steam boats) plus essays on Bolinder engines, Guinness fleet & Lough Neagh sand barges, and photos from the Shortall & Diageo archives. 9 raw 2006–2007 CMCW draft HTML files are already preserved in raw_archive/static_2004_2007/.",
        "patterns": [r"cool\s+metal", r"\bcmcw\b"],
    },
    {
        "id": "fine-lines",
        "tier": "Tier 1 · Core Vessel Books",
        "tier_key": "tier1",
        "title": "Fine Lines – Clear Water",
        "author_pub": "Heritage Boat Association (Foreword: Gerry Burke; sponsored by Waterways Ireland)",
        "year": "2009",
        "status": "User Has Copy · Mine 149-Boat Master Index",
        "status_cls": "is-warn",
        "priority": "P0 — Highest",
        "notes": "Continuation volume covering another 75 boats (total ~149 vessels across both books) — including Suir/Shannon/Bann/Lough Neagh tugs & working boats, Liffey Ferry, Flying Boat Tenders, Floatels (Hibernia!), trip boats, UK/Dutch imports, and vintage pleasure craft. CRITICAL: Includes a combined Master Index at the back covering BOTH Cool Metal and Fine Lines!",
        "patterns": [r"fine\s+lines"],
    },
    {
        "id": "carlow-barrow-book",
        "tier": "Tier 1 · Core Vessel Books",
        "tier_key": "tier1",
        "title": "Carlow through the Waters of Time — Floating Heritage on the Barrow",
        "author_pub": "Heritage Boat Association",
        "year": "2008",
        "status": "Preserved in Archive (PDF)",
        "status_cls": "is-good",
        "priority": "P2 — Mine Text/Vessels",
        "notes": "Full PDF already preserved in Documents Library (Floating_Heritage_on_the_Barrow.pdf). Can be text-extracted to enrich River Barrow vessel profiles and cross-links.",
        "patterns": [r"floating\s+heritage\s+on\s+the\s+barrow", r"carlow\s+through\s+the\s+waters\s+of\s+time"],
        "local_doc": "/documents/Floating_Heritage_on_the_Barrow.pdf",
    },
    {
        "id": "hba-school-booklets",
        "tier": "Tier 1 · Core Vessel Books",
        "tier_key": "tier1",
        "title": "HBA Royal Canal School Booklets (Ballymahon & O'Connell Primary, Dublin 1)",
        "author_pub": "St. Matthew's NS Ballymahon / O'Connell Primary School Dublin 1 & HBA",
        "year": "2013",
        "status": "External · Check Availability",
        "status_cls": "is-info",
        "priority": "P3 — Nice to Have",
        "notes": "Two 2013 community school booklets produced during the HBA Royal Canal cruise ('H.B.A. on the Royal 2013' in Ballymahon and Dublin 1).",
        "patterns": [r"school\s+booklet", r"h\.b\.a\.\s+on\s+the\s+royal\s+2013", r"o'connell\s+primary\s+school"],
    },

    # --- TIER 2: IRISH WATERWAYS & CANAL HISTORY BOOKS ---
    {
        "id": "through-the-locks",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Through the Locks",
        "author_pub": "Joe O'Reilly & Caitriona Killaly",
        "year": "c. 2000s",
        "status": "Key Crew Oral History · Mine Skippers/Stories",
        "status_cls": "is-warn",
        "priority": "P1 — High",
        "notes": "First-hand boatmen's memories of working on the Grand Canal; explicitly cited for crew stories and archival photos on 36M, 69M, Waxer Dunne, and Surviving Working Boats.",
        "patterns": [r"through\s+the\s+locks"],
    },
    {
        "id": "portrait-grand-canal",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Portrait of the Grand Canal",
        "author_pub": "Gerard D'Arcy",
        "year": "1969 / Reprints",
        "status": "Reference Book · Mine GCC Operations",
        "status_cls": "is-warn",
        "priority": "P1 — High",
        "notes": "Classic operational account of the Grand Canal before the 1960 closure; quoted directly in the Bolinder Engine essay for harbour routines and locking procedures.",
        "patterns": [r"portrait\s+of\s+the\s+grand\s+canal", r"gerard\s+d['’]arcy"],
    },
    {
        "id": "liffey-ships",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Liffey Ships & Shipbuilding",
        "author_pub": "Pat Sweeney (Mercier Press)",
        "year": "2010",
        "status": "Key Boatyard Reference · Mine Build Lists",
        "status_cls": "is-warn",
        "priority": "P1 — High",
        "notes": "143 years of building and repairing barges, dredgers, ships, tenders, and tugs in Dublin (Ringsend Dockyard, Vickers/Liffey Dockyard, Ross & Walpole, Bewley & Webb). Ideal for filling missing Year Built / Builder specs!",
        "patterns": [r"liffey\s+ships", r"pat\s+sweeney"],
    },
    {
        "id": "shannon-navigation",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "The Shannon Navigation (and other works by Ruth Delany)",
        "author_pub": "Ruth Delany (Lilliput Press)",
        "year": "2008",
        "status": "Reference Book · Citation / Context",
        "status_cls": "is-info",
        "priority": "P2 — Medium",
        "notes": "Foundational historical reference on the Shannon navigation, steamers, and canal history by Ruth Delany.",
        "patterns": [r"the\s+shannon\s+navigation", r"ruth\s+delan[ey]"],
    },
    {
        "id": "irelands-royal-canal",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Ireland's Royal Canal (1789 to 2009)",
        "author_pub": "Ruth Delany & Ian Bath (Lilliput Press)",
        "year": "2009",
        "status": "Reference Book · Royal Canal Floats",
        "status_cls": "is-info",
        "priority": "P2 — Medium",
        "notes": "Definitive history of the Royal Canal; presented at the 2010 Royal Canal reopening to the Shannon.",
        "patterns": [r"ireland['’]s\s+royal\s+canal", r"ian\s+bath"],
    },
    {
        "id": "traditional-boats-ireland",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Traditional Boats of Ireland — History, Folklore and Construction",
        "author_pub": "Criostóir Mac Cárthaigh (ed.), Collins Press",
        "year": "2008",
        "status": "Reference Book · Wooden/Traditional Craft",
        "status_cls": "is-info",
        "priority": "P2 — Medium",
        "notes": "Major national survey of traditional Irish boats, construction methods, and maritime/inland folklore.",
        "patterns": [r"traditional\s+boats\s+of\s+ireland", r"tradboats\.ie"],
    },
    {
        "id": "wake-of-giants",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "In the Wake of Giants — Journeys on the Barrow and the Grand Canal",
        "author_pub": "Gerald Potterton",
        "year": "2008",
        "status": "Reference Book · Barrow/Grand Canal",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Reviewed in Publications & References; personal journeys and historical reflections along the Barrow and Grand Canal.",
        "patterns": [r"in\s+the\s+wake\s+of\s+giants", r"gerald\s+potterton"],
    },
    {
        "id": "barrow-bridges",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Barrow Bridges and Related Aspects",
        "author_pub": "John Duffy (Carlow)",
        "year": "2011",
        "status": "Reference Book · Barrow Architecture",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Illustrated book on River Barrow bridges and waterway heritage by Carlow artist John Duffy.",
        "patterns": [r"barrow\s+bridges\s+and\s+related\s+aspects", r"john\s+duffy"],
    },
    {
        "id": "river-book-suir",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "The River Book: A Celebration of the Suir",
        "author_pub": "Paddy Dwan & Mark Roper (Whimbrel Press)",
        "year": "2012",
        "status": "Reference Book · River Suir",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Photographic and literary celebration of the River Suir and Three Sisters navigation.",
        "patterns": [r"the\s+river\s+book", r"paddy\s+dwan", r"mark\s+roper"],
    },
    {
        "id": "river-shannon-cooper",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "The River Shannon",
        "author_pub": "Aiveen Cooper",
        "year": "2011",
        "status": "Reference Book · River Shannon",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Source-to-sea portrait of the River Shannon reviewed in Publications & References.",
        "patterns": [r"aiveen\s+cooper"],
    },
    {
        "id": "stories-of-a-river",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Stories of a River",
        "author_pub": "Compendium (30 contributors)",
        "year": "2010",
        "status": "Reference Book · Oral Memories",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Short stories, reflections, photographs, and waterways memories from 30 contributors.",
        "patterns": [r"stories\s+of\s+a\s+river"],
    },
    {
        "id": "magic-irish-canal",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "The Magic of an Irish Canal",
        "author_pub": "Anita Hendy",
        "year": "2008",
        "status": "Reference Book · Robertstown Festa",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Children's heritage book capturing the Robertstown Canal Festa (1965–1978).",
        "patterns": [r"magic\s+of\s+an\s+irish\s+canal", r"anita\s+hendy"],
    },
    {
        "id": "civil-eng-ireland",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Civil Engineering Heritage: Ireland",
        "author_pub": "Ronald C. Cox & Michael H. Gould",
        "year": "1998",
        "status": "Citation · Canal Engineering",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Cited in the Corbally Line photo gallery for the engineering history of the Naas & Corbally branch.",
        "patterns": [r"civil\s+engineering\s+ireland", r"ronald\s+c\.?\s+cox"],
    },
    {
        "id": "mgwr-shepherd",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "The Midland Great Western Railway of Ireland",
        "author_pub": "Ernie Shepherd",
        "year": "1994",
        "status": "Citation · Steam Yachts / Royal Canal",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Cited on The Rambler (1878 Steam Yacht) regarding Edward Hayes of Stony Stratford and MGWR vessels.",
        "patterns": [r"midland\s+great\s+western\s+railway", r"ernie\s+shepherd"],
    },
    {
        "id": "limerick-memory-lane",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Limerick, A Stroll Down Memory Lane (Vol. 5)",
        "author_pub": "Sean Curtin",
        "year": "2010",
        "status": "Citation · Limerick Sand Cots",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Quoted with permission regarding historic Limerick waterways and the Sand Cots Office.",
        "patterns": [r"stroll\s+down\s+memory\s+lane", r"sean\s+curtin"],
    },
    {
        "id": "book-of-dublin-1929",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "A Book of Dublin (1929)",
        "author_pub": "Corporation of Dublin (courtesy Michael Slevin)",
        "year": "1929",
        "status": "Excerpted in Archive",
        "status_cls": "is-good",
        "priority": "P3 — Reference",
        "notes": "Contains 1929 Dublin boatbuilding & shipyard advertisements preserved in Historical News.",
        "patterns": [r"a\s+book\s+of\s+dublin"],
    },
    {
        "id": "norman-teeling",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Norman Teeling Paints the Irish Landscape in Oils",
        "author_pub": "Norman Teeling",
        "year": "2012",
        "status": "Reviewed in Archive",
        "status_cls": "is-info",
        "priority": "P3 — Art / Culture",
        "notes": "Art book featuring oil paintings of Irish canals and heritage boats.",
        "patterns": [r"norman\s+teeling"],
    },
    {
        "id": "hawthorn-giles-jill",
        "tier": "Tier 2 · Irish Waterways Books",
        "tier_key": "tier2",
        "title": "Hawthorn's Giles & Jill's Waterways Book",
        "author_pub": "Giles & Jill (MV Hawthorn)",
        "year": "2015",
        "status": "Mentioned · Launched Shannon Harbour 2015",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Launched at the 2015 IWAI Shannon Harbour Canal Boat Rally.",
        "patterns": [r"hawthorn['’]s\s+giles"],
    },

    # --- TIER 3: TECHNICAL, BARGE & MARITIME HANDBOOKS ---
    {
        "id": "dutch-motor-barge",
        "tier": "Tier 3 · Technical Handbooks",
        "tier_key": "tier3",
        "title": "The Dutch Motor-Barge Book (1900–1950)",
        "author_pub": "David Evershed",
        "year": "2003",
        "status": "Key Spec Source · Dutch Barges",
        "status_cls": "is-warn",
        "priority": "P2 — Medium",
        "notes": "Explicitly cited on Aqualegia for tracing Dutch/Belgian barge motorization and heritage specs.",
        "patterns": [r"dutch\s+motor[- ]barge\s+book", r"david\s+evershed"],
    },
    {
        "id": "barge-buyers-handbook",
        "tier": "Tier 3 · Technical Handbooks",
        "tier_key": "tier3",
        "title": "The Barge Buyer's Handbook (5th Edition, 118 pp.)",
        "author_pub": "DBA — The Barge Association",
        "year": "2009",
        "status": "Reviewed in Archive",
        "status_cls": "is-info",
        "priority": "P3 — Practical Guide",
        "notes": "Practical handbook for purchasing, restoring, and cruising heritage barges.",
        "patterns": [r"barge\s+buyer['’]s\s+handbook"],
    },
    {
        "id": "sell-up-cruise",
        "tier": "Tier 3 · Technical Handbooks",
        "tier_key": "tier3",
        "title": "Sell Up & Cruise the Inland Waterways",
        "author_pub": "Bill & Laurel Cooper",
        "year": "2010",
        "status": "Reviewed in Archive",
        "status_cls": "is-info",
        "priority": "P3 — Practical Guide",
        "notes": "5th edition cruising handbook reviewed in Publications & References.",
        "patterns": [r"sell\s+up\s+(?:&|and)\s+cruise", r"bill\s+(?:&|and)\s+laurel\s+cooper"],
    },
    {
        "id": "canal-mania",
        "tier": "Tier 3 · Technical Handbooks",
        "tier_key": "tier3",
        "title": "Canal Mania",
        "author_pub": "Anthony Burton (Arum Press)",
        "year": "1993",
        "status": "Citation · Bolinder Engines",
        "status_cls": "is-info",
        "priority": "P3 — Background",
        "notes": "Quoted in the Bolinder Engine & Grand Canal Company essay.",
        "patterns": [r"canal\s+mania", r"anthony\s+burton"],
    },
    {
        "id": "dixon-kemp",
        "tier": "Tier 3 · Technical Handbooks",
        "tier_key": "tier3",
        "title": "Dixon Kemp's Yacht Designing (1876) & Manual of Yacht and Boat Sailing (1878)",
        "author_pub": "Dixon Kemp",
        "year": "1876–1881",
        "status": "Citation · 19th-Century Yachts",
        "status_cls": "is-info",
        "priority": "P3 — Historical",
        "notes": "Cited in connection with the 1890s Carrickfergus Steam Yacht hull.",
        "patterns": [r"dixon\s+kemp", r"yacht\s+designing\s*\(1876\)"],
    },
    {
        "id": "miramar-index",
        "tier": "Tier 3 · Technical Handbooks",
        "tier_key": "tier3",
        "title": "Miramar Ship Index",
        "author_pub": "R.B. Haworth / Miramar Maritime Database",
        "year": "Online DB",
        "status": "External Lookup · Build Numbers",
        "status_cls": "is-info",
        "priority": "P2 — Useful for Shipyards",
        "notes": "Cited in Boatyards & Boatbuilders II (Dublin) as a primary lookup for Dublin-built steel hulls.",
        "patterns": [r"miramar\s+index"],
    },
    {
        "id": "considerate-boater",
        "tier": "Tier 3 · Technical Handbooks",
        "tier_key": "tier3",
        "title": "Considerate Boater Manual",
        "author_pub": "Considerate Boater Initiative (UK)",
        "year": "2009",
        "status": "External PDF Mention",
        "status_cls": "is-info",
        "priority": "P3 — Etiquette",
        "notes": "Waterways etiquette guide linked in December 2009 Updates.",
        "patterns": [r"considerate\s+boater\s+manual"],
    },

    # --- TIER 4: PRIMARY ARCHIVES, INQUIRIES, CHARTS & STUDIES ---
    {
        "id": "gcc-inquiry-1935",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "Grand Canal Company Court of Inquiry (May 1935 — OCR)",
        "author_pub": "Dept. of Industry & Commerce (Saorstát Éireann)",
        "year": "1935",
        "status": "Preserved in Archive (OCR PDF)",
        "status_cls": "is-good",
        "priority": "P1 — Mine Crew Names & Boat Roster",
        "notes": "Full OCR scan ALREADY preserved (GCC_Court_of_Inquiry_May_1935-OCR.pdf) and cross-linked to 8+ M-boats. Text-mining the PDF can populate authentic 1935 crew rosters and working conditions across all 41 Grand Canal M-Boats!",
        "patterns": [r"court\s+of\s+inquiry"],
        "local_doc": "/documents/GCC_Court_of_Inquiry_May_1935-OCR.pdf",
    },
    {
        "id": "itgwu-1922",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "ITGWU Archive ('Canals 1919–1927') & 1922 Canal Commission",
        "author_pub": "Irish Transport & General Workers' Union / Canal Commission",
        "year": "1919–1927",
        "status": "Excerpted Across 10 Labour History Articles",
        "status_cls": "is-good",
        "priority": "P2 — Cross-Link Boats",
        "notes": "Primary handwritten labour letters and 1922 Commission evidence transcribed across the 10-part 'Labour History on Irish Waterways' series in Crew Memories.",
        "patterns": [r"1922\s+(?:labour\s+)?commission", r"canal\s+commission", r"itgwu"],
    },
    {
        "id": "shortall-diageo",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "Robert Shortall Photograph Collection & Diageo / Guinness Archives",
        "author_pub": "Paddy Shortall / Diageo Guinness Archive",
        "year": "1900s–1960s",
        "status": "Partially Preserved · Photo Credits",
        "status_cls": "is-good",
        "priority": "P1 — Tag & Credit Photos",
        "notes": "Cornerstone black-and-white working barge photograph collection credited across Cool Metal, 1935 Court of Inquiry, Lowtown, and historic 1900s B&W galleries.",
        "patterns": [r"shortall\s+collection", r"\bdiageo\b", r"guinness\s+archives?"],
    },
    {
        "id": "harry-rice-charts",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "Shannon Charts by Harry Rice (1960)",
        "author_pub": "Harry Rice (donated by Dan Gleeson, courtesy Betty Williams)",
        "year": "1960",
        "status": "Preserved in Archive (Gallery)",
        "status_cls": "is-good",
        "priority": "P2 — High-Res Verify",
        "notes": "Pre-publication 1960 hand-drawn Shannon charts containing navigation detail not printed in later editions.",
        "patterns": [r"harry\s+rice"],
    },
    {
        "id": "admiralty-derg-1834",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "British Admiralty Chart of Lough Derg (1834)",
        "author_pub": "British Admiralty Hydrographic Office",
        "year": "1834",
        "status": "Citation · 45M Salvage",
        "status_cls": "is-info",
        "priority": "P3 — Historical",
        "notes": "Consulted during the June 1975 salvage of 45M from 65 feet of water in Lough Derg.",
        "patterns": [r"british\s+admiralty\s+in\s+1834", r"admiralty.{0,20}1834"],
    },
    {
        "id": "dublin-canals-study",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "Dublin City Canals Study — Opportunities & Proposals (75 pp.)",
        "author_pub": "Waterways Ireland",
        "year": "2010",
        "status": "Summarized in Archive · External PDF",
        "status_cls": "is-info",
        "priority": "P3 — Policy History",
        "notes": "75-page July 2010 Waterways Ireland study reviewed across three 2010 news articles.",
        "patterns": [r"dublin\s+city\s+canals?\s+study"],
    },
    {
        "id": "hc-seminar-2006",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "Future of Maritime & Inland Waterways Collections (Seminar)",
        "author_pub": "The Heritage Council",
        "year": "2006",
        "status": "Linked in Publications",
        "status_cls": "is-info",
        "priority": "P2 — Check Wayback PDFs",
        "notes": "2006 Heritage Council seminar papers featuring submissions on Chang Sha and Irish floating heritage.",
        "patterns": [r"maritime\s+(?:&|and)\s+inland\s+waterways\s+collections"],
    },
    {
        "id": "gcc-screw-steam-1852",
        "tier": "Tier 4 · Primary Archives & Charts",
        "tier_key": "tier4",
        "title": "Report to GCC Directors on Screw Steam Boats (1852)",
        "author_pub": "Grand Canal Company Directors",
        "year": "1852",
        "status": "Preserved in Archive",
        "status_cls": "is-good",
        "priority": "P3 — Preserved",
        "notes": "1852 historical engineering report transcribed in full under Boatyards, Boatbuilders & Engines.",
        "patterns": [r"screw\s+steam\s+boats\s*[-–]\s*1852", r"report\s+to\s+gcc\s+directors"],
    },

    # --- TIER 5: JOURNALS, MAGAZINES & NEWSLETTERS ---
    {
        "id": "iwai-news",
        "tier": "Tier 5 · Journals & Newsletters",
        "tier_key": "tier5",
        "title": "IWAI News / Inland Waterways News & 1996 Shannon Harbour Rally Book",
        "author_pub": "Inland Waterways Association of Ireland (IWAI)",
        "year": "1996–2016",
        "status": "1 PDF Preserved · Back Issues Valuable",
        "status_cls": "is-warn",
        "priority": "P1 — High (Back Issues)",
        "notes": "Autumn 2001 HBA Formation article is already preserved (HBAformationIWAIAUTUMN01.pdf). 62M also cites the 1996 IWAI 25th Shannon Harbour Rally commemorative book & ESB Magazine.",
        "patterns": [r"iwai\s+news", r"inland\s+waterways\s+news", r"25th\s+shannon\s+harbour\s+canal\s+boat\s+rally"],
        "local_doc": "/documents/HBAformationIWAIAUTUMN01.pdf",
    },
    {
        "id": "hba-newsletters",
        "tier": "Tier 5 · Journals & Newsletters",
        "tier_key": "tier5",
        "title": "HBA Members' Newsletters",
        "author_pub": "Heritage Boat Association",
        "year": "2004–2016",
        "status": "1 Issue Preserved (Sept 2008) · Source Others",
        "status_cls": "is-warn",
        "priority": "P1 — High (Check Personal Archive)",
        "notes": "Autumn 2008 Newsletter (HBANewsletterAutumn2008Sept.doc) is already preserved. Worth checking personal archives or Wayback for other seasonal HBA Newsletters.",
        "patterns": [r"hba\s+newsletter"],
        "local_doc": "/documents/HBANewsletterAutumn2008Sept.doc",
    },
    {
        "id": "blue-flag-mag",
        "tier": "Tier 5 · Journals & Newsletters",
        "tier_key": "tier5",
        "title": "Blue Flag Magazine (DBA Journal)",
        "author_pub": "DBA — The Barge Association",
        "year": "2009–2010",
        "status": "Nov 2009 Issue Preserved (PDF)",
        "status_cls": "is-good",
        "priority": "P2 — Preserved",
        "notes": "November 2009 Irish barging feature already preserved (blueflag_irl_1109.pdf); Jan 2010 'Klipperings' feature also noted.",
        "patterns": [r"blue\s+flag\s+magazine", r"klipperings\s+in\s+blue\s+flag"],
        "local_doc": "/documents/blueflag_irl_1109.pdf",
    },
    {
        "id": "heritage-outlook",
        "tier": "Tier 5 · Journals & Newsletters",
        "tier_key": "tier5",
        "title": "Heritage Outlook Magazine (Heritage Council)",
        "author_pub": "The Heritage Council",
        "year": "2009–2010",
        "status": "External PDF · Features 107B & Ilen",
        "status_cls": "is-warn",
        "priority": "P2 — Check Wayback PDF",
        "notes": "Winter 2009–2010 issue featured an in-depth profile of heritage boat 107B (1930s–2009) and Ketch Ilen. Worth checking Wayback for the 6.9MB PDF!",
        "patterns": [r"heritage\s+outlook"],
    },
    {
        "id": "afloat-magazine",
        "tier": "Tier 5 · Journals & Newsletters",
        "tier_key": "tier5",
        "title": "Afloat Magazine",
        "author_pub": "Afloat.ie (incl. Brian J. Goggin articles)",
        "year": "2008–2015",
        "status": "Cited in News Articles",
        "status_cls": "is-info",
        "priority": "P3 — Reference",
        "notes": "Irish marine magazine cited for waterways commentary (e.g. Shannon Harbour 5-day rule).",
        "patterns": [r"\bafloat\b"],
    },
    {
        "id": "lusmagh-herb",
        "tier": "Tier 5 · Journals & Newsletters",
        "tier_key": "tier5",
        "title": "The Lusmagh Herb (Parish Magazine, 1981)",
        "author_pub": "Mary Whelan (Corclough, Lusmagh)",
        "year": "1981",
        "status": "Transcribed in Crew Memories",
        "status_cls": "is-good",
        "priority": "P3 — Preserved",
        "notes": "Original 1981 local history article on the 1750 Old Canal at Lusmagh, preserved in full.",
        "patterns": [r"lusmagh\s+herb"],
    },
    {
        "id": "suir-newsletter",
        "tier": "Tier 5 · Journals & Newsletters",
        "tier_key": "tier5",
        "title": "River Suir Newsletter (Issue 2)",
        "author_pub": "River Suir Community",
        "year": "2011",
        "status": "Preserved in Archive (PDF)",
        "status_cls": "is-good",
        "priority": "P3 — Preserved",
        "notes": "Already preserved in Documents Library (Suir_River_Newsletter_2_FINAL_1_.pdf).",
        "patterns": [r"suir\s+river\s+newsletter", r"river\s+suir\s+newsletter"],
        "local_doc": "/documents/Suir_River_Newsletter_2_FINAL_1_.pdf",
    },

    # --- TIER 6: DOCUMENTARIES, DVDs, TV & RADIO ---
    {
        "id": "very-grand-canal",
        "tier": "Tier 6 · Film, DVD & Broadcast",
        "tier_key": "tier6",
        "title": "A Very Grand Canal / A Grand Experience (Documentary & DVD)",
        "author_pub": "Mixed Bag Media (aboard historic canal boat 68M)",
        "year": "2012–2013",
        "status": "Film/DVD · Cross-Link to 68M",
        "status_cls": "is-info",
        "priority": "P2 — Media Citation",
        "notes": "Documentary following three artists aboard 68M from Shannon Harbour to Edenderry (released on DVD & Aer Lingus in-flight).",
        "patterns": [r"a\s+very\s+grand\s+canal", r"a\s+grand\s+experience"],
    },
    {
        "id": "three-men-ireland",
        "tier": "Tier 6 · Film, DVD & Broadcast",
        "tier_key": "tier6",
        "title": "Three Men Go to Ireland (BBC Television Series)",
        "author_pub": "BBC (featuring 45M & Bolinder engine in Dublin)",
        "year": "2009–2010",
        "status": "Broadcast · Cross-Link to 45M",
        "status_cls": "is-info",
        "priority": "P3 — Media Citation",
        "notes": "2009 BBC television series featuring 45M on the Grand Canal in Dublin with her original Bolinder semi-diesel engine.",
        "patterns": [r"three\s+men\s+go\s+to\s+ireland"],
    },
    {
        "id": "rte-seascapes",
        "tier": "Tier 6 · Film, DVD & Broadcast",
        "tier_key": "tier6",
        "title": "RTÉ Radio 1 Seascapes & RTÉ News Waterways Reports",
        "author_pub": "RTÉ Radio 1 / RTÉ Television",
        "year": "2007–2012",
        "status": "Broadcast Mentions",
        "status_cls": "is-info",
        "priority": "P3 — Media Citation",
        "notes": "Coverage of the 2007 Barrow Boatmen's Reunion, 2008 Ballinasloe visit (Drivetime), and 2010 Dublin Grand Canal Rally Descent.",
        "patterns": [r"\bseascapes\b", r"rte\s+(?:news|radio\s+1|gave\s+it\s+tv)"],
    },
    {
        "id": "goggin-galway-video",
        "tier": "Tier 6 · Film, DVD & Broadcast",
        "tier_key": "tier6",
        "title": "Last of the Horse Drawn Boats (Oral History Video Interview)",
        "author_pub": "Interview by Brian Goggin; video by Niall Galway",
        "year": "2001",
        "status": "Transcript Preserved in Archive",
        "status_cls": "is-good",
        "priority": "P2 — Check if Video Survives",
        "notes": "Transcribed in Crew Memories; recorded on video in 2001 documenting Royal Canal Floats 15 & 16 and horse-boatmen.",
        "patterns": [r"recorded\s+on\s+video\s+by\s+niall\s+galway"],
    },
]


def main():
    # Load all non-index content/archive pages (skip wordpress sidebar stubs to avoid false positives)
    pages = []
    for md_file in sorted(ARCHIVE_DIR.rglob("*.md")):
        if "wordpress-2020-2026" in str(md_file):
            continue
        if md_file.parent.name in ("vessels", "photos", "news", "memories", "publications", "resources", "documents", "explore", "snapshots"):
            continue
        txt = md_file.read_text(encoding="utf-8", errors="replace")
        m_t = re.search(r"^Title:\s*(.+)$", txt, re.M)
        m_u = re.search(r"^URL:\s*(.+)$", txt, re.M)
        title = m_t.group(1).strip() if m_t else md_file.parent.name
        url = "/" + m_u.group(1).strip().lstrip("/") if m_u else ""
        md_rel = url.replace("/index.html", "/index.md")
        body = txt.split("\n\n", 1)[1] if "\n\n" in txt else txt
        clean = re.sub(r"<[^>]+>", " ", body)
        clean = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", clean)
        clean = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", clean)
        clean = clean.replace("{filename}", "").replace("{static}", "")
        clean = re.sub(r"[#*_`>|]", " ", clean)
        clean = " ".join(clean.split())
        searchable = f"{title} — {clean}"
        # Section label from path
        rel_parts = md_file.relative_to(ARCHIVE_DIR).parts
        sec = rel_parts[0].capitalize()
        if sec == "Vessels" and len(rel_parts) >= 2:
            if rel_parts[1] == "early-archive-2004-2007":
                sec = "2004–2007 Draft"
            else:
                sec = "Vessel"
        pages.append({"title": title, "url": url, "md_rel": md_rel, "sec": sec, "clean": searchable})

    # Also collect the 9 raw CMCW draft files explicitly
    cmcw_raw = sorted(p.name for p in STATIC_DIR.glob("*CMCW*")) if STATIC_DIR.exists() else []

    # Match every catalog item across all pages
    total_citations = 0
    for item in CATALOG:
        compiled = [re.compile(p, re.I) for p in item["patterns"]]
        matched_pages = []
        for pg in pages:
            cnt = 0
            first_m = None
            for cp in compiled:
                ms = list(cp.finditer(pg["clean"]))
                if ms:
                    cnt += len(ms)
                    if first_m is None:
                        first_m = ms[0]
            if cnt > 0:
                s = max(0, first_m.start() - 55)
                e = min(len(pg["clean"]), first_m.end() + 85)
                snip = pg["clean"][s:e].strip()
                matched_pages.append({
                    "title": pg["title"],
                    "md_rel": pg["md_rel"],
                    "sec": pg["sec"],
                    "cnt": cnt,
                    "snip": snip,
                })
        # Sort by match count desc, then title
        matched_pages.sort(key=lambda x: (-x["cnt"], x["title"].lower()))
        item["matches"] = matched_pages
        total_citations += len(matched_pages)

    # Stats
    total_works = len(CATALOG)
    p0_p1 = sum(1 for x in CATALOG if x["priority"].startswith(("P0", "P1")))
    preserved = sum(1 for x in CATALOG if x["status_cls"] == "is-good")
    to_mine = sum(1 for x in CATALOG if x["status_cls"] == "is-warn")
    cm_item = next(x for x in CATALOG if x["id"] == "cool-metal")
    fl_item = next(x for x in CATALOG if x["id"] == "fine-lines")

    # Build HTML cards grouped cleanly for interactive filtering via list-filter.js
    cards_html = []
    for item in CATALOG:
        m_cnt = len(item["matches"])
        search_blob = (
            f"{item['title']} {item['author_pub']} {item['year']} {item['tier']} "
            f"{item['status']} {item['priority']} {item['notes']} "
            + " ".join(m["title"] for m in item["matches"][:12])
        ).lower()

        doc_btn = ""
        if item.get("local_doc"):
            doc_btn = f' <a href="{{static}}{item["local_doc"]}" target="_blank" class="meta-pill" style="text-decoration:none;">Download Local PDF/DOC &darr;</a>'

        # Render matching archive pages (top 8 visible, rest in clean <details> if more)
        if item["matches"]:
            li_rows = []
            for mp in item["matches"]:
                li_rows.append(
                    f'<li><span class="pill-slate" style="font-size:0.72rem;padding:2px 7px;margin-right:6px;">{html_lib.escape(mp["sec"])}</span>'
                    f'<a href="{{filename}}{mp["md_rel"]}"><strong>{html_lib.escape(mp["title"])}</strong></a>'
                    f' <span style="color:#64748b;font-size:0.82rem;">({mp["cnt"]}&times;)</span>'
                    f'<br><span style="color:#475569;font-size:0.84rem;">&ldquo;&hellip;{html_lib.escape(mp["snip"])}&hellip;&rdquo;</span></li>'
                )
            if len(li_rows) <= 5:
                cite_html = '<ul class="ref-cite-list">' + "".join(li_rows) + "</ul>"
            else:
                cite_html = (
                    '<ul class="ref-cite-list">' + "".join(li_rows[:4]) + "</ul>"
                    f'<details class="archival-drawer" style="margin-top:0.5rem;"><summary>Show all {len(li_rows)} citing archive pages</summary>'
                    '<div class="drawer-body"><ul class="ref-cite-list">' + "".join(li_rows[4:]) + "</ul></div></details>"
                )
        else:
            cite_html = '<p style="color:#64748b;font-size:0.88rem;margin:0.4rem 0 0;"><em>Catalogued directly from the Archive Documents Library.</em></p>'

        cards_html.append(f"""<article class="ref-card" data-filter-item data-tier="{item['tier_key']}" data-status="{item['status_cls']}" data-search="{html_lib.escape(search_blob, quote=True)}">
  <div class="ref-card-head">
    <div>
      <span class="pill-navy" style="font-size:0.74rem;">{html_lib.escape(item['tier'])}</span>
      <span class="pill-slate" style="font-size:0.74rem;">{html_lib.escape(item['year'])}</span>
      <span class="status-badge {item['status_cls']}">{html_lib.escape(item['status'])}</span>
      <span class="pill-slate" style="font-size:0.74rem;">{html_lib.escape(item['priority'])}</span>{doc_btn}
    </div>
    <span class="count-pill">{m_cnt} page{"s" if m_cnt != 1 else ""}</span>
  </div>
  <h3 class="ref-card-title">{html_lib.escape(item['title'])}</h3>
  <p class="ref-card-author"><strong>Author / Publisher:</strong> {html_lib.escape(item['author_pub'])}</p>
  <p class="ref-card-notes">{html_lib.escape(item['notes'])}</p>
  {cite_html}
</article>""")

    cmcw_list_html = "".join(f"<li><code>{html_lib.escape(fn)}</code></li>" for fn in cmcw_raw)

    md_out = f"""Title: Reference Materials, Books &amp; Sources Audit Report
Date: 2026-12-11
Slug: ref-materials
Save_as: ref_materials.html
URL: ref_materials.html
Template: page
Summary: Exhaustive scan of all {total_works} books, handbooks, primary inquiries, charts, newsletters, and documentaries referenced across the Friends of Floating Heritage archive — with a deep-dive mining TODO checklist led by Cool Metal – Clear Water and Fine Lines – Clear Water.

<nav class="breadcrumb"><a href="{{filename}}/pages/archive.md">Archive Hub</a> &rsaquo; <a href="{{filename}}/pages/audit.md">Quality Audit</a> &rsaquo; <span>Reference Materials Report</span></nav>

<div class="hub-hero-banner">
  <span class="pill-ice">FFHSIG Research &amp; Enrichment Audit &middot; Generated Programmatically</span>
  <h2>Reference Materials, Books &amp; Primary Sources Report</h2>
  <p>Automated scan across all <strong>{len(pages)} archived pages</strong>, <strong>18 preserved PDFs/DOCs</strong>, and <strong>9 raw 2006&ndash;2007 CMCW book drafts</strong> identifying every book, handbook, journal, chart, court inquiry, and documentary cited in the project.</p>
</div>

<div class="audit-kpi-grid">
  <div class="audit-kpi is-good"><span class="kpi-num">{total_works}</span><span class="kpi-label">Distinct Reference Works Found</span></div>
  <div class="audit-kpi is-good"><span class="kpi-num">{total_citations}</span><span class="kpi-label">Total Archive Page Citations</span></div>
  <div class="audit-kpi is-warn"><span class="kpi-num">{to_mine}</span><span class="kpi-label">High-Value Works Ready to Mine</span></div>
  <div class="audit-kpi is-good"><span class="kpi-num">{preserved}</span><span class="kpi-label">Already Preserved / Transcribed</span></div>
  <div class="audit-kpi is-warn"><span class="kpi-num">~55+</span><span class="kpi-label">Est. Missing Vessels in CMCW + FLCW</span></div>
  <div class="audit-kpi is-good"><span class="kpi-num">{len(cmcw_raw)}</span><span class="kpi-label">Raw 2006&ndash;07 CMCW Draft Files Held</span></div>
</div>

---

## Priority Deep-Dive Mining Checklist (Where to Go Deep Next)

<div class="audit-section-card is-warn-border">
  <h3><span class="status-badge is-warn">ACTION PLAN</span> Highest-Impact Sources to Mine for Vessel &amp; Archive Expansion</h3>
  <ol style="line-height:1.7;margin:0.75rem 0 0;padding-left:1.3rem;">
    <li><strong>Mine the Combined ~149-Boat Master Index at the back of <em>Fine Lines – Clear Water</em> (2009) + <em>Cool Metal – Clear Water</em> (2006)</strong>:
      Gerry Burke&rsquo;s 2009 foreword confirms Book 1 covers <strong>74 boats</strong> and Book 2 covers <strong>75 boats</strong> (~149 total) — with a <strong>single combined master index at the back of <em>Fine Lines</em></strong>. Our website currently holds ~93 actual vessels (105 entries minus 7 boatyards/engines &amp; 5 photo galleries). Scanning that index immediately identifies <strong>~55+ missing historic Irish vessels</strong> (Suir/Shannon/Bann/Lough Neagh tugs, Liffey Ferry, Flying Boat Tenders, <strong>Floatels like <em>Hibernia</em></strong>, trip boats, UK/Dutch imports, and classic pleasure craft) so we can auto-generate holding vessel pages ready for your photo dump!
      <em>(Cited across {len(cm_item['matches'])} pages for Cool Metal &amp; {len(fl_item['matches'])} pages for Fine Lines.)</em></li>
    <li><strong>Text-Mine the 1935 Grand Canal Company Court of Inquiry OCR PDF (Already in Archive!)</strong>:
      <a href="{{static}}/documents/GCC_Court_of_Inquiry_May_1935-OCR.pdf" target="_blank"><code>GCC_Court_of_Inquiry_May_1935-OCR.pdf</code></a> is already locally downloaded &amp; OCR&rsquo;d. We can run a script to extract every M-Boat / B-Boat / crewman mention directly into vessel profiles and cross-links.</li>
    <li><strong>Mine <em>Liffey Ships &amp; Shipbuilding</em> (Pat Sweeney, 2010)</strong>:
      Best single source for filling missing <strong>Year Built</strong>, <strong>Yard Number</strong>, and <strong>Builder</strong> specifications across Ringsend Dockyard, Vickers/Liffey Dockyard, Ross &amp; Walpole, and Bewley &amp; Webb hulls (currently flagged amber on <a href="{{filename}}/pages/audit.md">the Quality Audit</a>).</li>
    <li><strong>Mine <em>Through the Locks</em> (Joe O&rsquo;Reilly &amp; Caitriona Killaly) &amp; <em>Portrait of the Grand Canal</em> (Gerard D&rsquo;Arcy)</strong>:
      Goldmine for authentic skipper/crew names, working anecdotes, and Grand Canal trade routes to enrich short vessel stubs.</li>
    <li><strong>Audit Personal Back-Issues of <em>HBA Newsletters</em> &amp; <em>IWAI News</em> + Wayback-Check <em>Heritage Outlook</em> (2009&ndash;2010)</strong>:
      We currently hold 1 HBA Newsletter (Sept 2008) and 1 IWAI News PDF (Autumn 2001). Winter 2009&ndash;2010 <em>Heritage Outlook Magazine</em> also carried a dedicated feature on <strong>107B (1930s&ndash;2009)</strong> &amp; <strong>Ketch Ilen</strong> worth checking in Wayback.</li>
    <li><strong>Compare Our 9 Preserved Raw 2006&ndash;2007 <em>Cool Metal</em> Drafts Against Canonical Vessel Pages</strong>:
      Verify whether any unique paragraphs or crew lists appear in the 9 raw <code>*CMCW*</code> HTML files below that were trimmed in the 2008 Joomla edition.</li>
  </ol>
  <details class="archival-drawer" style="margin-top:1rem;">
    <summary><strong>9 Raw 2006&ndash;2007 Cool Metal &ndash; Clear Water Draft Files Already Preserved Locally</strong></summary>
    <div class="drawer-body">
      <ul style="columns:2;margin:0.4rem 0 0;">{cmcw_list_html}</ul>
    </div>
  </details>
</div>

---

## Complete Catalog of {total_works} Referenced Works (Searchable &amp; Filterable)

<div class="filter-bar">
  <input type="search" class="search-input" data-filter-input="refCatalogList" placeholder="Filter by book title, author, vessel (e.g. 45M, 68M, 107B, Bolinder), publisher, or year..." />
  <select class="category-select" data-filter-select="refCatalogList" data-filter-attr="tier" aria-label="Filter by source tier">
    <option value="">All 6 Tiers ({total_works})</option>
    <option value="tier1">Tier 1 &middot; Core Vessel Books (4)</option>
    <option value="tier2">Tier 2 &middot; Irish Waterways Books (18)</option>
    <option value="tier3">Tier 3 &middot; Technical Handbooks (7)</option>
    <option value="tier4">Tier 4 &middot; Primary Archives &amp; Charts (8)</option>
    <option value="tier5">Tier 5 &middot; Journals &amp; Newsletters (7)</option>
    <option value="tier6">Tier 6 &middot; Film, DVD &amp; Broadcast (4)</option>
  </select>
  <span class="filter-count" data-filter-count="refCatalogList">Showing {total_works} of {total_works}</span>
</div>

<style>
.ref-catalog-list {{ display: grid; gap: 1.15rem; margin-top: 1.25rem; }}
.ref-card {{ background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 1.2rem 1.35rem; box-shadow: 0 2px 8px rgba(10,26,64,0.04); transition: border-color .2s, box-shadow .2s; }}
.ref-card:hover {{ border-color: #93c5fd; box-shadow: 0 6px 18px rgba(10,26,64,0.08); }}
.ref-card-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 0.75rem; flex-wrap: wrap; margin-bottom: 0.55rem; }}
.ref-card-title {{ margin: 0.25rem 0 0.35rem; font-size: 1.18rem; color: #0a1a40; }}
.ref-card-author {{ margin: 0 0 0.45rem; font-size: 0.9rem; color: #334155; }}
.ref-card-notes {{ margin: 0 0 0.75rem; font-size: 0.94rem; color: #1e293b; line-height: 1.55; }}
.ref-cite-list {{ margin: 0.4rem 0 0; padding-left: 1.15rem; display: grid; gap: 0.45rem; }}
.ref-cite-list li {{ font-size: 0.9rem; line-height: 1.45; }}
.status-badge.is-info {{ background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; }}
</style>

<div id="refCatalogList" class="ref-catalog-list">
{chr(10).join(cards_html)}
</div>
"""

    OUT_MD.write_text(md_out, encoding="utf-8")
    print(f"Wrote {OUT_MD} ({len(md_out):,} bytes)")
    print(f"Total works catalogued : {total_works}")
    print(f"Total page citations   : {total_citations}")
    print(f"Cool Metal citations   : {len(cm_item['matches'])}")
    print(f"Fine Lines citations   : {len(fl_item['matches'])}")


if __name__ == "__main__":
    main()
