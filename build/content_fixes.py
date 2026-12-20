# -*- coding: utf-8 -*-
"""
Editorial corrections applied on top of the migrated copy.

Every rule here fixes a spelling slip, a punctuation defect or a factual /
logical error that exists on the live site. Wording, keywords and structure are
otherwise left exactly as they are. Each applied change is logged so the whole
diff can be reviewed.
"""
import re
from bs4 import BeautifulSoup, NavigableString

CHANGES = []


def _log(path, kind, before, after):
    CHANGES.append({"path": path, "rule": kind, "before": before, "after": after})


# --------------------------------------------------------------- text rules --
# (label, pattern, replacement)
TEXT_RULES = [
    # spelling
    ("מידי → מדי", re.compile(r"(גדול|קטן|יקר|זול|רב|רבה|הרבה|חם|קר|ארוך|קצר|מהר|מוקדם|מאוחר)\s+מידי"), r"\1 מדי"),
    ("מזגנן → מזגן", re.compile(r"מזגנן"), "מזגן"),
    ("מזגון → מזגן", re.compile(r"שירותי מזגון"), "שירותי מיזוג"),
    ("במזן → במזגן", re.compile(r"\bבמזן\b"), "במזגן"),
    ("ואמיi → ואמין", re.compile(r"ואמיi"), "ואמין"),
    ("אמיניים → אמינים", re.compile(r"אמיניים"), "אמינים"),
    ("איוורטר → אינוורטר", re.compile(r"(?<!א)איוורטר"), "אינוורטר"),
    ("והתרנה → וההתקנה", re.compile(r"והתרנה"), "וההתקנה"),
    ("טבלאת → טבלת", re.compile(r"\bטבלאת\b"), "טבלת"),
    # the Netanya page opens with "טכנאי מזגנים בהתניה" - two letters swapped
    # in the city's own name, on the page that ranks for it
    ("בהתניה → בנתניה", re.compile(r"(?<![א-ת])בהתניה(?![א-ת])"), "בנתניה"),
    # a different company's name left over from the template this site was cloned from
    ("מותג זר בתוכן", re.compile(r"דודים וחוסכים"), "מיזוג פרו"),
    ("מותג זר בתוכן", re.compile(r"אלוף הגגות"), "מיזוג פרו"),
    ("VRF באותיות גדולות", re.compile(r"(?<![A-Za-z])vrf(?![A-Za-z])"), "VRF"),
    ("ללמילוי → למילוי", re.compile(r"ללמילוי"), "למילוי"),
    ("איזור → אזור", re.compile(r"(?<![א-ת])([בלמכשוה]?)איזור"), "\g<1>אזור"),
    # a word repeated back to back is always a slip, never emphasis here
    ("מילה כפולה", re.compile(r"(?<![א-ת])([א-ת]{2,})\s+\1(?![א-ת])"), "\g<1>"),
    # the live site printed two different phone numbers; this is the wrong one
    ("מספר טלפון שגוי", re.compile(r"0?33820823"), "033820923"),
    ("פרוייקט → פרויקט", re.compile(r"פרוייקט"), "פרויקט"),
    # stray maqaf glued to a one-letter prefix: ב־מיזוג → במיזוג
    ("מקף מיותר", re.compile(r"(?<=[\s(])([בלמכשוה])־(?=[א-ת])"), r"\1"),
    # grammar
    ("במידה ו → אם", re.compile(r"במידה ו(?=[א-ת])"), "אם "),
    # punctuation
    ('כפל ש"ח', re.compile(r'ש"ח\s+ש"ח'), 'ש"ח'),
    ("רווח לפני נקודה", re.compile(r"\s+\.(\s|$)"), r".\1"),
    ("רווח אחרי נקודה", re.compile(r"([א-ת])\.([א-ת])"), r"\1. \2"),
    ("רווח אחרי פסיק", re.compile(r"([א-ת]),([א-ת])"), r"\1, \2"),
    ("רווח כפול", re.compile(r"  +"), " "),
]


def fix_text(value, path, label=""):
    """Apply the text rules to a bare string."""
    if not value:
        return value
    original = value
    for name, rx, repl in TEXT_RULES:
        new = rx.sub(repl, value)
        if new != value:
            _log(path, name, value[:150], new[:150])
            value = new
    return value if value != original else original


def fix_html(fragment, path):
    """Apply the text rules to the text nodes of an HTML fragment only."""
    if not fragment or not isinstance(fragment, str):
        return fragment
    soup = BeautifulSoup("<x-root>" + fragment + "</x-root>", "html.parser")
    root = soup.find("x-root")
    touched = False
    for node in list(root.descendants):
        if isinstance(node, NavigableString) and node.parent.name not in ("script", "style"):
            new = str(node)
            for name, rx, repl in TEXT_RULES:
                candidate = rx.sub(repl, new)
                if candidate != new:
                    _log(path, name, new.strip()[:150], candidate.strip()[:150])
                    new = candidate
            if new != str(node):
                node.replace_with(NavigableString(new))
                touched = True
    return root.decode_contents() if touched else fragment


# ------------------------------------------------------------- page rules ----
# Copy-paste leftovers: the אלעד page carries headings written for גן יבנה.
HEADING_REWRITES = {
    # a heading that trailed off in two dots, visible at the top of a section
    "/מחירון-מזגנים/": [
        ("טורנדו ועוד..", "טורנדו ועוד"),
    ],
    "/טכנאי-מזגנים-באלעד/": [
        ("התקנת מזגן בגן יבנה", "התקנת מזגן באלעד"),
        ("מחירון התקנת מזגנים בגן יבנה", "מחירון התקנת מזגנים באלעד"),
    ],
    "/טכנאי-מזגנים-בסביון/": [
        ("בסביון- מידע", "בסביון – מידע"),
    ],
    # an H2 on the פרדס חנה page carried the name of a town with its own page
    "/טכנאי-מזגנים-בפרדס-חנה/": [
        ("טכנאי מזגנים בקדימה צורן", "טכנאי מזגנים בפרדס חנה"),
    ],
    # H1s that read as a chat opener instead of naming the topic
    "/מיזוג-תעשייתי/": [
        ("מיזוג תעשייתי – בואו נדבר על זה רגע", "מיזוג תעשייתי – למה זה חשוב ולמי זה מתאים"),
    ],
    "/כמה-עולה-מזגן-לשעה/": [
        ("כמה עולה מזגן לשעה? בואו נדבר על זה רגע", "כמה עולה מזגן לשעה? צריכת החשמל לפי כוח סוס"),
    ],
}


# Copy that should not have shipped: profanity, a political aside, chat
# laughter, and a call to action naming the wrong town. Each rule is anchored
# on enough surrounding words that it can only match the sentence it is meant
# for, and each replacement keeps the sentence doing its original job.
COPY_REWRITES = {
    "/צינור-ניקוז-למזגן/": [
        (re.compile(r"\(כן, גם למזגנים יש חרא בצינורות\)"),
         "(כן, גם צינורות של מזגן נסתמים)"),
    ],
    "/התקנת-מזגן-בממד/": [
        # also closes the sentence, which ran straight into the next one
        (re.compile(r"זה קריטי במיוחד במדינה שאנחנו חיים בה ויש לנו עוד את "
                    r"האירנים על הראש תוודאו"),
         "זה קריטי במיוחד כשמדובר בחדר שכל תפקידו להגן עליכם. תוודאו"),
    ],
    # the same FAQ answer sits on two pages
    "/המזגן-לא-מקרר/": [
        (re.compile(r"קודם כל לא עלינו חח אבל"), "קודם כל, לא עלינו. אבל"),
    ],
    "/התקנת-מזגן-מיני-מרכזי/": [
        (re.compile(r"קודם כל לא עלינו חח אבל"), "קודם כל, לא עלינו. אבל"),
    ],
    "/ניקוי-מיני-מרכזי/": [
        (re.compile(r"את ביתם החדש חח\."), "את ביתם החדש."),
    ],
    "/טכנאי-מזגנים-בבית-שאן/": [
        (re.compile(r"לטכנאי מזגנים בחדרה אמין ומקצועי"),
         "לטכנאי מזגנים בבית שאן אמין ומקצועי"),
    ],
}


def fix_schema(node, path):
    """Run the text rules over schema strings, leaving URLs and ids alone."""
    URL_KEYS = {"@id", "url", "contentUrl", "item", "target", "sameAs", "@type", "@context"}
    if isinstance(node, dict):
        return {k: (v if k in URL_KEYS else fix_schema(v, path)) for k, v in node.items()}
    if isinstance(node, list):
        return [fix_schema(v, path) for v in node]
    if isinstance(node, str) and not node.startswith(("http://", "https://")):
        return fix_text(node, path)
    return node

# One figure per service, so the site stops quoting itself differently.
#
# מילוי גז appeared five ways: 350–550, 400–1000, 500–700, and 450–650 on the
# shared price table that runs on 46 pages. The table figure is the site's own
# dominant, scope-stated number ("כולל טיפול ואיתור דליפה פשוטה"), so the loose
# quotes are aligned to it. The dedicated page keeps its 400–1,500 span, which
# it explicitly describes as covering every system type — that is a wider
# scope, not a contradiction. Change GAS_FILL_RANGE to reprice in one place.
GAS_FILL_RANGE = "450 – 650"

# Every alignment rule has to land somewhere. The rule that repriced gas on
# /מזגן-לא-מחמם/ never ran for months because a second entry with the same
# dict key silently replaced it, and nobody noticed: a price alignment that
# matches nothing looks exactly like a price alignment that worked. So each
# pattern records itself when it actually changes text, and the build fails
# on any rule that never fired.
RULES_FIRED = set()


def _n(digits):
    """One number as the source may write it: 1200 here, 1,200 there."""
    d = digits.replace(",", "")
    out = ""
    for i, ch in enumerate(d):
        left = len(d) - i
        if out and left % 3 == 0:
            out += ",?"
        out += ch
    return out


def _rng(lo, hi):
    """A price range as it may be written in the source: the dash is a
    hyphen on one page and an en-dash on the next, the spaces around it come
    and go, and the thousands comma is optional. This copy came over from
    WordPress by hand, so none of that is consistent."""
    return r"%s\s*[-–—]\s*%s" % (_n(lo), _n(hi))


# 750 – 1200 and 750 – 1,200 are the same price written two ways, and on two
# pages side by side they read as two price lists. Narrowly scoped on purpose:
# only a range that sits immediately before ש"ח or the end of its cell, so
# BTU figures, wattages and years are never touched.
_PRICE_RANGE_CELL = re.compile(
    r"(?<![\d,])(\d{1,2}),?(\d{3})(\s*[-–—]\s*)(?:(\d{1,2}),?(\d{3})|(\d{3}))"
    r"(?=\s*(?:ש\"ח|₪|</td>))")
_PRICE_TAIL = re.compile(
    r"([-–—]\s*)(?<![\d,])(\d{1,2}),?(\d{3})(?=\s*(?:ש\"ח|₪|</td>))")


def _thousands(html):
    """Write every price range in a table cell with the thousands comma."""
    def one(m):
        lo = "%s,%s" % (m.group(1), m.group(2))
        hi = ("%s,%s" % (m.group(4), m.group(5))) if m.group(4) else m.group(6)
        return lo + m.group(3) + hi
    out = _PRICE_RANGE_CELL.sub(one, html)
    return _PRICE_TAIL.sub(lambda m: "%s%s,%s" % (m.group(1), m.group(2),
                                                  m.group(3)), out)


def _after(snippet, lo, hi, new):
    """Align the price in the table cell that follows `snippet`.

    The anchor is the text that ends the row's first cell, not the tag
    structure around it: the same kind of row is written four different ways
    in this content, with the label inside <b>, split by a link, or in a
    bare <td>. The gap may not cross a row boundary, so a rule can never
    reach into the next row and reprice something else.
    """
    return (r"(%s(?:(?!</tr>).){0,90}?</td>\s*<td>\s*)%s"
            % (re.escape(snippet), _rng(lo, hi)), r"\g<1>" + new)

PRICE_ALIGNMENTS = {
    # ------------------------------------------------------------------
    # Offered to every page. The site carried two price lists for the same
    # job: the main /מחירון-מזגנים/ and 24 city pages priced installation
    # at roughly half of it, in rows whose wording is identical word for
    # word. The canonical table in CONTENT-GUIDE.md decides, as the guide
    # says it does, and the owner confirmed the direction on 27.11.2026.
    # ------------------------------------------------------------------
    "*": [
        # התקנת עילי 1 כ"ס: 450-600 on 24 city pages -> canonical 750-1,200.
        # Anchored on the last words of the cell, because on some pages a
        # link splits the sentence in the middle.
        _after("הכי זול.", "450", "600", "750 – 1,200"),
        _after("התקנת מזגן עילי 1 כוח סוס", "450", "550", "750 – 1,200"),
        # התקנת מפוצל בין שני חדרים: 500-750 -> canonical 800-1,450
        _after("עלות התקנת מזגן מפוצל בין שני חדרים צמודים.",
               "500", "750", "800 – 1,450"),
        # התקנת רצפתי עד 4 כ"ס: 450-600 -> canonical 750-1,100
        _after("עד 4 כוח סוס", "450", "600", "750 – 1,100"),
        # the same floor-standing row, 750-1,200 on two pages and 450-600 on
        # two others. The canonical row for it is 750-1,100.
        _after("התאמה וחציבה כולל הנחת מנוע ליד החלון",
               "450", "600", "750 – 1,100"),
        _after("התאמה וחציבה כולל הנחת מנוע ליד החלון",
               "750", "1200", "750 – 1,100"),
        # ניקוי מיני מרכזי: a 500-2,400 "range" is not a price. 600-750 is
        # what the two cleaning pages say, and what the owner chose.
        _after("כולל לפעמים חציבה מה שמעלה את המחיר",
               "500", "2,400", "600 – 750"),
        # two drain rows on the same page, 300-550 and 250-550, for what a
        # reader reads as one job
        _after("מחיר ניקוי תעלת ניקוז", "250", "550", "300 – 550"),
        # "החלפת יחידה חיצונית" at 300-450 beside the same headline at
        # 750-850 elsewhere. The row is labour only, as its own description
        # says, so the heading is what gets corrected here, not the price.
        (r"<b>מחיר החלפת יחידה חיצונית במזגן</b></p><p>התקנה רק של יחידה חיצונית</p>",
         "<b>מחיר התקנת יחידה חיצונית בלבד</b></p><p>עבודת ההתקנה בלבד, "
         "ללא היחידה עצמה</p>"),
        # the same outdoor-unit job, priced twice on one page
        _after("החלפת יחידה חיצונית במזגן מחיר.", "700", "3000", "750 – 850"),
        # a replacement priced below the plain removal it contains
        _after("לא כולל המזגן החדש כמובן.", "500", "750", "800 – 1,300"),
    ],

    "/תיקון-מזגנים/": [
        (r"(מילוי גז מזגנים חדש</p></td><td>)350 – 550", r"\g<1>" + GAS_FILL_RANGE),
        _after("למזגן 1 כוח סוס", "280", "400", "450 – 750"),
        _after("כולל העינית עצמה.", "350", "600", "250 – 450"),
        # The row is the deep clean with disinfection, a real tier above the
        # 250-450 steam clean, so the price stays and the heading stops
        # asking the same question /ניקוי-מזגן-2/ answers with 250-450.
        (r"<b>מה המחיר של <a href=\"/ניקוי-מזגן-2/\">ניקוי מזגן</a> עילי\?</b>",
         "<b>מה המחיר של <a href=\"/ניקוי-מזגן-2/\">ניקוי מזגן</a> עילי "
         "עמוק עם חיטוי?</b>"),
        _after("המחיר משתנה לפי גודל המזגן.", "300", "400", "250 – 400"),
        # the compressor authority on this site is /החלפת-מדחס-במזגן/
        _after("המחיר כולל את המדחס והוא למזגן מיני מרכזי.",
               "2,700", "4,050", "2,900 – 4,500"),
    ],
    "/ריח-רע-מהמזגן/": [
        # one tier table, two prices that disagreed with the rest of the site
        (r"(<td>ניקוי בסיסי מקצועי</td><td>[^<]*</td><td>)" + _rng("250", "400"),
         r"\g<1>250 – 450"),
        (r"(<td>ניקוי עמוק</td><td>[^<]*</td><td>)" + _rng("400", "800"),
         r"\g<1>400 – 550"),
    ],
    "/מזגן-אלקטרה-1-כס/": [
        (r"המחירים כוללים מע", "המחירים אינם כוללים מע"),
    ],
    # Both of these used to be separate entries under the same key, so the
    # second one quietly replaced the first and the gas price never moved.
    "/מזגן-לא-מחמם/": [
        (r"(<td>מילוי גז</td><td>)" + _rng("500", "700"), r"\g<1>450-650"),
        (r"(<td>החלפת קבל/מגען</td><td>)" + _rng("400", "550"), r"\g<1>450-750"),
        # priced at 3,000-4,500 and noted "כולל גז חדש", so this is a
        # replacement, not the 250-550 repair the compressor page prices
        (r"<td>תיקון מדחס</td><td>" + _rng("3,000", "4,500"),
         "<td>החלפת מדחס (מיני מרכזי)</td><td>2,900-4,500"),
        (r"טווחים ממוצעים \(כולל מע\"מ\)", 'טווחים ממוצעים (ללא מע"מ)'),
    ],
    "/מזגן-מטפטף/": [
        (r"(<strong>מילוי גז:</strong>\s*)400-1000", r"\g<1>450-650"),
    ],
    "/המזגן-לא-מקרר/": [
        (r"(<td>בדיקה ומילוי גז</td><td>)250-350", r"\g<1>450-650"),
        (r"(<td>ניקוי מעבה חיצוני</td><td>)" + _rng("200", "300"),
         r"\g<1>300-650"),
        # "החלפת מדחס" with no size, at a price that matched neither of the
        # two sizes the compressor page prices. Says which size it means.
        (r"<td>החלפת מדחס</td><td>" + _rng("1,200", "2,500"),
         "<td>החלפת מדחס (עילי עד 1.5 כ\"ס)</td><td>900-1,200"),
    ],
    # Typos that came over with the WordPress migration and are visible on
    # the page. Found by a QA pass over the rendered text, not by the build.
    "/מזגן-רועש/": [
        (r"מרעיש \.יחידה חיצונית", "מרעיש מיחידה חיצונית"),
    ],
    "/ניקוי-מזגן-2/": [
        _after("ניקוי מזגן בקיטור ללא הרטבת הקיר.", "400", "550", "250 – 450"),
        _after("פעולה די פשוטה של פתיחת סתימה.", "250", "450", "300 – 550"),
    ],
    "/פירוק-מזגן/": [
        _after("מה המחיר של פירוק מזגן ישן?", "250", "450", "250 – 400"),
    ],
    "/מזגן-2-5-כוח-סוס/": [
        _after("התקנה סטנדרטית", "800", "1200", "750-1,200"),
    ],
    "/תיקון-מזגן-מיני-מרכזי/": [
        _after("המחיר כולל את מחירי הרכיבים וגם את העבודה עצמה.",
               "2,700", "4,500", "2,900 – 4,500"),
    ],
}

# Years that dated the page rather than citing a source. Citations with a year
# (electricity tariff, published studies) are left alone — a dated source is
# correct practice; a price list that calls 2022 models "the new ones" is not.
DATE_FIXES = {
    "/מחירון-מזגנים/": [
        (r"מהדגמים החדשים\s*[–-]\s*2022", "מהדגמים החדשים"),
        (r"דגם\s*2022\s*אינוורטר", "דגם אינוורטר"),
    ],
    "/התקנת-מזגן-3-כוח-סוס/": [
        (r"מעודכנים לשנת\s*2024", "מעודכנים לשנת 2026"),
    ],
}


# Titles that were copied from another page and never rewritten.
META_OVERRIDES = {
    # 284 impressions at position 6.9 with no clicks: the old snippet gave no
    # price, which is what this query wants. Figures are the page's own table.
    "/פירוק-מזגן/": {
        "meta_title": 'פירוק מזגן ב-250-400 ש"ח | עילי, מרכזי ורצפתי | מיזוג פרו',
        "meta_description": 'פירוק מזגן ישן ב-250 עד 400 ש"ח לפני מע"מ, ורצפתי כולל פינוי ב-300 עד 500 ש"ח. החלפת מזגן ישן בחדש מתומחרת כעבודה אחת. חייגו 033820923.',
    },
    "/טכנאי-מזגנים-גבעתיים/": {
        "meta_title": "טכנאי מזגנים בגבעתיים | תיקון והתקנה עם מחירון",
    },

    # --- pages that advertised the wrong town -----------------------------
    # Each was built by copying its neighbour, and the neighbour's name stayed
    # in the line a searcher reads before deciding whether to click.
    "/טכנאי-מזגנים-באור-עקיבא/": {
        "meta_title": "טכנאי מזגנים באור עקיבא | תיקון והתקנה עם מחירון",
    },
    "/טכנאי-מזגנים-בקדימה-צורן/": {
        "meta_description": "טכנאי מזגנים בקדימה צורן לתיקון והתקנה, בבתים פרטיים "
                            "ובדירות. מחירון מלא לפני מע\"מ, עבודה 24/7 ואחריות "
                            "על כל עבודה. חייגו 033820923.",
    },
    "/טכנאי-מזגנים-במודיעין/": {
        "meta_description": "טכנאי מזגנים במודיעין לתיקון והתקנת מזגנים. הגעה "
                            "מהירה, מחירון מלא לפני מע\"מ ואחריות מלאה על כל "
                            "עבודה. חייגו 033820923.",
    },

    # --- the category page duplicates the blog page in title and in purpose -
    "/category/בלוג/": {
        "meta_title": "ארכיון מאמרים | הבלוג של מיזוג פרו",
        "robots": "noindex, follow",
    },

    # --- titles that were being cut off in the results ---------------------
    # Over roughly 60 characters Google truncates, and it truncates the end -
    # which on this site was where the persuasive half lived.
    "/טכנאי-מזגנים-בבאר-שבע/": {
        "meta_title": "טכנאי מזגנים בבאר שבע | הגעה תוך שעה, בלי עלות נסיעה",
    },
    "/טכנאי-מזגנים-באור-יהודה/": {
        "meta_title": "טכנאי מזגנים באור יהודה | תיקון והתקנה עם מחירון",
        "meta_description": "טכנאי מזגנים באור יהודה לתיקון, התקנה וניקוי, "
                            "בבנייה ותיקה ובהתחדשות עירונית. מחירון מלא לפני "
                            "מע\"מ ואחריות מלאה.",
    },
    "/תיקון-מזגנים/": {
        "meta_title": "תיקון מזגנים בפריסה ארצית | מחירון ואחריות מלאה",
    },
    "/טכנאי-מזגנים-באלעד/": {
        "meta_title": "טכנאי מזגנים באלעד | מחירי תיקון והתקנה | מיזוג פרו",
    },
    "/מזגן-אינוורטר-חסרונות-ויתרונות/": {
        "meta_title": "מזגן אינוורטר: יתרונות וחסרונות | טבלת השוואה",
    },
    "/טכנאי-מזגנים-ברמת-גן/": {
        "meta_title": "טכנאי מזגנים ברמת גן | תיקון והתקנה | מיזוג פרו",
    },
    "/התקנת-מזגן-עילי/": {
        "meta_title": "התקנת מזגן עילי | פריסה ארצית עם אחריות מלאה",
    },
    "/טכנאי-מזגנים-צפון/": {
        "meta_title": "טכנאי מזגנים בצפון | תיקון והתקנה במחירים הוגנים",
    },
    "/מזגן-3-5-כוח-סוס/": {
        "meta_title": "מזגן 3.5 כוח סוס | מחירי התקנה ותיקון | מיזוג פרו",
    },
    "/התקנת-מזגן-1-כוח-סוס/": {
        "meta_title": "התקנת מזגן 1 כוח סוס | מחיר כולל התקנה ומחירון",
    },

    # --- descriptions that were being cut off ------------------------------
    "/טכנאי-מזגנים-בקריית-אונו/": {
        "meta_description": "טכנאי מזגנים בקריית אונו לתיקון והתקנה, בבניינים "
                            "ותיקים ובמגדלים חדשים. מחירון מלא לפני מע\"מ "
                            "ואחריות על כל עבודה. חייגו 033820923.",
    },
    "/התקנת-מזגן-vrf/": {
        "meta_description": "התקנת מזגן VRF לבתים ולעסקים: איך המערכת עובדת, "
                            "למי היא מתאימה ומה היא עולה. מחירון מלא לפני "
                            "מע\"מ ואחריות מלאה.",
    },
    "/מזגן-חצי-כוח-סוס/": {
        "meta_description": "מזגן חצי כוח סוס: לאיזה חדר הוא מתאים, כמה חשמל "
                            "הוא צורך ומה עולה ההתקנה. מחירון מלא לפני מע\"מ.",
    },
    "/ריח-רע-מהמזגן/": {
        "meta_description": "ריח רע מהמזגן: מאיפה הוא מגיע, מתי זה עובש ומתי "
                            "ניקוז חסום, ומה עולה הטיפול. מחירון לפני מע\"מ.",
    },
    "/thank-you/": {
        "meta_title": "תודה שפניתם למיזוג פרו | נחזור אליכם בהקדם",
        "meta_description": "קיבלנו את הפנייה שלכם. טכנאי מיזוג פרו יחזור אליכם בהקדם. "
                            "לפנייה דחופה אפשר להתקשר אלינו ישירות.",
        # a thank-you page should never compete in search
        "robots": "noindex, follow",
    },

    # --- titles and descriptions cleaned up on Dec 16 2026 -----------------
    # spelling slips in the line a searcher reads first
    "/מזגן-מטפטף/": {
        "meta_title": "מזגן מטפטף | איך לתקן טפטוף מהמזגן וכמה זה עולה | מיזוג פרו",
    },
    "/טכנאי-מזגנים-ברעננה/": {
        "meta_description": "גרים באזור רעננה וצריכים טכנאי מזגנים? מיזוג פרו טכנאי "
                            "מזגנים ברעננה כאן בשבילכם לכל תקלה במזגן שלכם! בין אם "
                            "מדובר בתיקון מזגן או התקנה נשמח לעזור!",
    },
    # title copied word for word from /ניקוי-מיני-מרכזי/
    "/ניקוי-מזגנים-בצפון/": {
        "meta_title": "ניקוי מזגנים בצפון | מידע ומחירים | מיזוג פרו",
    },
    # a year in the title dates the page the day the year turns (CONTENT-GUIDE)
    "/אחריות-על-התקנת-מזגן/": {
        "meta_title": "אחריות על התקנת מזגן - איך זה עובד ומה צריך לדעת?",
    },
    "/איזה-מזגן-הכי-טוב/": {
        "meta_title": "איזה מזגן הכי טוב? צוות מיזוג פרו ערך עבורכם השוואה",
    },
    "/התקנת-מזגן-מיני-מרכזי/": {
        "meta_title": "התקנת מזגן מיני מרכזי - מחירים ומידע מקצועי | מיזוג פרו",
    },
    "/מזגן-לא-מחמם/": {
        "meta_title": "מזגן לא מחמם? 10 סיבות + מחירי תיקון | מיזוג פרו",
        "meta_description": "מזגן לא מחמם בחורף? גלו 10 סיבות נפוצות לפתרון מיידי, "
                            "טבלת מחירי תיקון מעודכנת + טיפים ממקצוענים במיזוג פרו. "
                            "שירות 24/7 בכל הארץ!",
    },
    # year and emoji
    "/מחירון-מזגנים/": {
        "meta_title": "מחירון מזגנים | מחירי התקנה ותיקון והצעות משתלמות",
    },
    "/התקנת-מזגנים/": {
        "meta_title": "התקנת מזגנים | מתקין מזגנים בפריסה ארצית עם אחריות מלאה",
    },
    # titles and descriptions that said nothing about the page
    "/אודות/": {
        "meta_title": "אודות מיזוג פרו | טכנאי מזגנים בפריסה ארצית",
        "meta_description": "מי אנחנו במיזוג פרו: צוות טכנאי מזגנים לתיקון, התקנה "
                            "וניקוי מזגנים בפריסה ארצית, עם מחירון גלוי ואחריות על "
                            "כל עבודה.",
    },
    "/צרו-קשר/": {
        "meta_title": "צרו קשר עם מיזוג פרו | טכנאי מזגנים בפריסה ארצית",
        "meta_description": "צריכים טכנאי מזגנים? השאירו פרטים בטופס או חייגו "
                            "033820923, ונחזור אליכם לתיאום תיקון, התקנה או ניקוי מזגן.",
    },
    "/מדיניות-פרטיות/": {
        "meta_description": "מדיניות הפרטיות של אתר מיזוג פרו: איזה מידע נאסף כשאתם "
                            "פונים אלינו, איך משתמשים בו ואיך שומרים עליו.",
    },
    "/אזורי-שירות/": {
        "meta_title": "אזורי שירות | טכנאי מזגנים בכל הארץ | מיזוג פרו",
        "meta_description": "כל הערים שבהן טכנאי מיזוג פרו מתקנים, מתקינים ומנקים "
                            "מזגנים. בחרו את העיר שלכם וראו מידע ומחירים לאזור.",
    },
    "/הממליצים-שלנו/": {
        "meta_title": "המלצות לקוחות על מיזוג פרו | טכנאי מזגנים",
        "meta_description": "מה לקוחות מספרים על העבודה של מיזוג פרו בתיקון, התקנה "
                            "וניקוי מזגנים.",
    },
    "/בלוג/": {
        "meta_title": "הבלוג של מיזוג פרו | מדריכים, טיפים ומחירים למזגנים",
    },
    "/כמה-עולה-מזגן-לשעה/": {
        "meta_title": "כמה עולה מזגן לשעה? חישוב צריכת חשמל לפי כוח סוס",
        "meta_description": "כמה עולה להפעיל מזגן לשעה, ליום ולחודש: צריכת החשמל "
                            "לפי כוח סוס, מיני מרכזי מול עילי, ואיך מורידים את החשבון.",
    },
    "/מיזוג-תעשייתי/": {
        "meta_description": "מיזוג אוויר תעשייתי למפעלים ולעסקים: למה הוא חשוב, למי "
                            "הוא מתאים ומה לבדוק לפני שבוחרים מערכת.",
    },
}

# The thank-you page opened with the generic site pitch ("need a new air
# conditioner?") and buried the actual acknowledgement further down — the wrong
# way round for someone who has just submitted the form.
THANK_YOU = "/thank-you/"
THANK_YOU_H1 = "תודה שהשארתם פרטים, מיד נחזור אליכם"
THANK_YOU_LEAD = ('<strong>טכנאי מיזוג פרו יחזור אליכם בהקדם.</strong> '
                  'לפנייה דחופה אפשר להתקשר אלינו ישירות.')


def rewrite_thank_you(page):
    if page["path"] != THANK_YOU:
        return page
    blocks = page["blocks"]
    if blocks and blocks[0].get("type") == "heading" and blocks[0].get("level") == 1:
        _log(THANK_YOU, "כותרת עמוד תודה", blocks[0]["text"], THANK_YOU_H1)
        blocks[0]["text"] = THANK_YOU_H1
        blocks[0]["html"] = THANK_YOU_H1
        page["h1"] = THANK_YOU_H1
    if len(blocks) > 1 and blocks[1].get("type") == "paragraph":
        _log(THANK_YOU, "פתיח עמוד תודה", _plain(blocks[1]["html"])[:90], _plain(THANK_YOU_LEAD))
        blocks[1]["html"] = THANK_YOU_LEAD
    # the old acknowledgement further down now just repeats the headline
    kept = []
    for b in blocks:
        if b.get("type") == "paragraph" and "תודה שיצרתם קשר" in _plain(b.get("html")):
            _log(THANK_YOU, "פסקה כפולה הוסרה", _plain(b["html"])[:90], "(הוסרה)")
            continue
        kept.append(b)
    page["blocks"] = kept
    return page


# Missing meta descriptions on the two blog listings.
META_ADDITIONS = {
    "/בלוג/": "הבלוג של מיזוג פרו — מדריכים, טיפים ומחירים בכל מה שקשור למזגנים: "
              "התקנה, תיקון, תחזוקה ובחירת המזגן הנכון לבית ולעסק.",
    "/category/בלוג/": "כל המאמרים והמדריכים של מיזוג פרו בנושא מזגנים ומיזוג אוויר — "
                       "התקנה, תיקון, ניקוי, מחירים והמלצות מקצועיות.",
}


# "המחיר נבדק בקפידה לאחרונה בחודש בשנת" - the month and the year were never
# filled in. A note whose whole purpose is to date the figures, carrying no
# date, is worse than no note: it tells the reader the page was left unfinished.
# Dropped rather than dated, because nobody knows when these were last checked.
_UNFILLED_NOTE = re.compile(r"נבדק\s+בקפידה\s+לאחרונה\s+בחודש\s+בשנת\s*$")


def fix_price_range(block, path):
    """A price scale must ascend: low ≤ average ≤ high, and its note must say
    something."""
    note = (block.get("note") or "").strip()
    if note and _UNFILLED_NOTE.search(note):
        _log(path, "הערת תבנית שלא מולאה", note[:120], "(הוסרה)")
        block["note"] = None

    pts = block.get("points") or []
    if len(pts) != 3:
        return block
    nums = []
    for pt in pts:
        digits = re.sub(r"[^\d]", "", pt.get("value") or "")
        nums.append(int(digits) if digits else 0)
    if nums == sorted(nums) or 0 in nums:
        return block
    order = sorted(range(3), key=lambda i: nums[i])
    values = [pts[i]["value"] for i in order]
    before = " | ".join(pt["value"] for pt in pts)
    for pt, v in zip(pts, values):
        pt["value"] = v
    _log(path, "טווח מחירים לא עולה", before, " | ".join(values))
    return block


# A paragraph never legitimately ends on a connector — when it does, the
# sentence was split across two <p> tags in the page builder.
_DANGLING = re.compile(
    r"(?:^|\s)(או|ו|של|את|עם|גם|אל|על|כי|אם|אך|אבל|מן|בין|לפי|אצל|כמו|עד|לכל|בכל)$")


def _plain(fragment):
    return BeautifulSoup(fragment or "", "html.parser").get_text(" ", strip=True)


def merge_split_paragraphs(page):
    blocks, out, i = page["blocks"], [], 0
    while i < len(blocks):
        b = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if (b.get("type") == "paragraph" and nxt and nxt.get("type") == "paragraph"
                and _DANGLING.search(_plain(b.get("html")))):
            merged = b["html"].rstrip() + " " + nxt["html"].lstrip()
            _log(page["path"], "משפט שנחתך בין פסקאות",
                 _plain(b["html"])[-70:], _plain(merged)[-70:])
            out.append({**b, "html": merged})
            i += 2
            continue
        out.append(b)
        i += 1
    page["blocks"] = out
    return page


_LEADING_BR = re.compile(r"^(?:\s*<br\s*/?>\s*)+", re.I)


def strip_leading_breaks(page):
    """<br> used as paragraph spacing — the stylesheet handles that now."""
    for b in page["blocks"]:
        if b.get("type") == "paragraph" and isinstance(b.get("html"), str):
            stripped = _LEADING_BR.sub("", b["html"])
            if stripped != b["html"]:
                b["html"] = stripped
    return page


_JUNK_SCRIPT = re.compile(r"lazyLoadOptions|LazyLoad|data-no-optimize", re.I)


def clean_embed(fragment, path):
    """
    The hand-built widgets were pasted into the page builder as whole HTML
    documents, and the cache plugin appended its lazy-loader to each one.
    Keep the widget markup (and its own data: scripts), drop the rest.
    """
    soup = BeautifulSoup(fragment, "html.parser")

    for tag in soup.find_all(["!doctype", "meta", "title", "link"]):
        tag.decompose()
    for name in ("html", "head", "body"):
        for tag in soup.find_all(name):
            tag.unwrap()

    removed = 0
    for sc in soup.find_all("script"):
        src = sc.get("src") or ""
        if src.startswith("data:"):      # the widget's own logic — keep it
            continue
        if not src or _JUNK_SCRIPT.search(sc.get_text() or "") or _JUNK_SCRIPT.search(str(sc.attrs)):
            removed += len(str(sc))
            sc.decompose()

    demoted = 0
    for h1 in soup.find_all("h1"):
        h1.name = "h2"
        demoted += 1

    # bare tables inside a widget get the site's table treatment, which also
    # gives them a horizontal scroll container on narrow screens
    for table in soup.find_all("table"):
        if table.find_parent(class_="tablewrap"):
            continue
        wrapper = soup.new_tag("div")
        wrapper["class"] = "tablewrap"
        table.wrap(wrapper)

    out = str(soup)
    out = re.sub(r"<!DOCTYPE[^>]*>", "", out, flags=re.I).strip()
    if removed or demoted:
        _log(path, "ניקוי ווידג'ט מוטמע",
             "%d תווי סקריפט מיותרים, %d כותרות H1" % (removed, demoted),
             "הוסרו / הוסבו ל-H2")
    return out


def apply(page):
    """Mutate one extracted page dict in place. Returns the page."""
    path = page["path"]
    rewrite_thank_you(page)
    merge_split_paragraphs(page)
    strip_leading_breaks(page)
    for b in page["blocks"]:
        if b.get("type") == "custom_html":
            b["html"] = clean_embed(b["html"], path)

    # meta text
    for key, value in META_OVERRIDES.get(path, {}).items():
        if page.get(key) != value:
            _log(path, "מטא שהועתק מעמוד אחר", str(page.get(key))[:120], value[:120])
            page[key] = value
            if key == "meta_title":
                page["og_title"] = value
            if key == "meta_description":
                page["og_description"] = value

    for key in ("meta_title", "meta_description", "og_title", "og_description"):
        if page.get(key):
            page[key] = fix_text(page[key], path)

    if page.get("schema"):
        page["schema"] = fix_schema(page["schema"], path)
    for target, text in META_ADDITIONS.items():
        if path == target and not page.get("meta_description"):
            page["meta_description"] = text
            page["og_description"] = page.get("og_description") or text
            _log(path, "תיאור מטא חסר", "(ריק)", text[:150])

    if page.get("h1"):
        page["h1"] = fix_text(page["h1"], path)
        for before, after in HEADING_REWRITES.get(path, []):
            if before in page["h1"]:
                page["h1"] = page["h1"].replace(before, after)

    seen_h1 = 0
    prev_level = 1
    for b in page["blocks"]:
        t = b.get("type")

        if t == "heading":
            # exactly one H1 per page
            if b["level"] == 1:
                seen_h1 += 1
                if seen_h1 > 1:
                    _log(path, "H1 כפול הוסב ל-H2", b["text"][:120], b["text"][:120])
                    b["level"] = 2
            # no skipped heading levels
            if b["level"] - prev_level > 1:
                _log(path, "דילוג רמת כותרת", "h%d → h%d" % (prev_level, b["level"]),
                     "h%d" % (prev_level + 1))
                b["level"] = prev_level + 1
            prev_level = b["level"]

        if t == "price_range":
            fix_price_range(b, path)

        # per-page price alignment and date refresh, on the rendered text.
        # A rule under "*" is offered to every page and lands only where its
        # own row exists, because the same price row is repeated verbatim on
        # dozens of city pages and listing each path would go stale the next
        # time a page is added.
        for table, label in ((PRICE_ALIGNMENTS, "יישור מחיר סותר"),
                             (DATE_FIXES, "תאריך מתיישן"),
                             (COPY_REWRITES, "ניסוח שלא היה צריך לעלות")):
            for pattern, repl in table.get(path, []) + table.get("*", []):
                for key in ("html",):
                    if isinstance(b.get(key), str):
                        new = re.sub(pattern, repl, b[key])
                        if new != b[key]:
                            _log(path, label, b[key][:150], new[:150])
                            b[key] = new
                            RULES_FIRED.add(pattern)
                if t == "faq":
                    for item in b["items"]:
                        new = re.sub(pattern, repl, item["a"])
                        if new != item["a"]:
                            item["a"] = new
                            RULES_FIRED.add(pattern)

        for key in ("html",):
            if isinstance(b.get(key), str):
                b[key] = fix_html(b[key], path)
        # after the alignments, so a price this file just wrote is formatted
        # the same way as every price it left alone
        if t == "table" and isinstance(b.get("html"), str):
            new = _thousands(b["html"])
            if new != b["html"]:
                _log(path, "פסיק אלפים במחיר", b["html"][:150], new[:150])
                b["html"] = new
        if t == "heading":
            b["text"] = fix_text(b["text"], path)
            # copy-paste leftovers naming the wrong city — run last, so the
            # spelling pass above has already normalised the wording
            for before, after in HEADING_REWRITES.get(path, []):
                if before in b["text"]:
                    b["text"] = b["text"].replace(before, after)
                    b["html"] = b["html"].replace(before, after)
                    _log(path, "כותרת מעיר אחרת", before, after)
        if t == "faq":
            for item in b["items"]:
                item["q"] = fix_text(item["q"], path)
                item["a"] = fix_html(item["a"], path)
        if t == "reviews":
            for item in b["items"]:
                item["text"] = fix_text(item["text"], path)
        if t in ("card", "button"):
            for key in ("title", "text"):
                if b.get(key):
                    b[key] = fix_text(b[key], path)
        if t == "linkgrid":
            for l in b["links"]:
                l["text"] = fix_text(l["text"], path)

    return page


# A heading that the migration brought over twice. The first one keeps its
# section; the second sits directly above the next heading with nothing of its
# own under it, so a reader sees the same line twice on one page.
DUPLICATE_HEADINGS = {
    "/התקנת-מזגן-vrf/": ["התקנת מזגן VRF - לא משחק ילדים, אבל שווה את המאמץ"],
}


def drop_duplicate_headings(page):
    """Keep the first of a repeated heading and drop the later ones."""
    spec = DUPLICATE_HEADINGS.get(page["path"])
    if not spec:
        return page
    seen, kept = set(), []
    for b in page["blocks"]:
        if b.get("type") == "heading":
            t = (b.get("text") or "").strip()
            if t in spec:
                if t in seen:
                    _log(page["path"], "כותרת כפולה הוסרה", t[:90], "(הוסרה)")
                    continue
                seen.add(t)
        kept.append(b)
    page["blocks"] = kept
    return page


def check_rules_fired():
    """Fail the build on any price alignment that never changed a thing.

    A rule that matches nothing is the failure mode this file has already
    had once: the entry is there, the reviewer sees it, and the wrong price
    still ships. Called from build.py after every page has been through
    apply(), so "never fired" means never, not just not yet.
    """
    dead = []
    for scope, rules in PRICE_ALIGNMENTS.items():
        for pattern, _repl in rules:
            if pattern not in RULES_FIRED:
                dead.append((scope, pattern[:110]))
    if dead:
        lines = ["content_fixes: %d price alignment(s) matched nothing:"
                 % len(dead)]
        lines += ["    [%s] %s" % (s, p) for s, p in dead]
        raise SystemExit("\n".join(lines))
    return len(RULES_FIRED)
