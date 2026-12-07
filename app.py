from flask import Flask, jsonify, request, send_from_directory
from pathlib import Path
from datetime import date, timedelta
import re
import hashlib
import json
import os
import tempfile
import threading
import requests
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

app = Flask(__name__, static_folder=None)
BASE_DIR = Path(__file__).resolve().parent

COUNTRY_CODES = {
    "afghanistan": "af", "albania": "al", "algeria": "dz", "american samoa": "as", "andorra": "ad",
    "angola": "ao", "anguilla": "ai", "antarctica": "aq", "antigua and barbuda": "ag",
    "arab republic of egypt": "eg", "argentina": "ar", "argentine republic": "ar", "armenia": "am",
    "aruba": "aw", "australia": "au", "austria": "at", "azerbaijan": "az", "bahamas": "bs",
    "bahrain": "bh", "bangladesh": "bd", "barbados": "bb", "belarus": "by", "belgium": "be",
    "belize": "bz", "benin": "bj", "bermuda": "bm", "bhutan": "bt",
    "bolivarian republic of venezuela": "ve", "bolivia": "bo", "bolivia, plurinational state of": "bo",
    "bonaire, sint eustatius and saba": "bq", "bosnia and herzegovina": "ba", "botswana": "bw",
    "bouvet island": "bv", "brazil": "br", "britain": "uk", "british indian ocean territory": "io",
    "british virgin islands": "vg", "brunei": "bn", "brunei darussalam": "bn", "bulgaria": "bg",
    "burkina faso": "bf", "burma": "mm", "burundi": "bi", "cabo verde": "cv", "cambodia": "kh",
    "cameroon": "cm", "canada": "ca", "cape verde": "cv", "cayman islands": "ky",
    "central african republic": "cf", "chad": "td", "chile": "cl", "china": "cn",
    "christmas island": "cx", "cocos (keeling) islands": "cc", "colombia": "co",
    "commonwealth of dominica": "dm", "commonwealth of the bahamas": "bs",
    "commonwealth of the northern mariana islands": "mp", "comoros": "km", "congo": "cg",
    "congo, the democratic republic of the": "cd", "cook islands": "ck", "costa rica": "cr",
    "cote d'ivoire": "ci", "cote d’ivoire": "ci", "croatia": "hr", "cuba": "cu", "curaçao": "cw",
    "cyprus": "cy", "czech republic": "cz", "czechia": "cz", "côte d'ivoire": "ci",
    "democratic people's republic of korea": "kp", "democratic republic of sao tome and principe": "st",
    "democratic republic of the congo": "cd", "democratic republic of timor-leste": "tl",
    "democratic socialist republic of sri lanka": "lk", "denmark": "dk", "djibouti": "dj",
    "dominica": "dm", "dominican republic": "do", "dr congo": "cd", "east timor": "tl",
    "eastern republic of uruguay": "uy", "ecuador": "ec", "egypt": "eg", "el salvador": "sv",
    "england": "uk", "equatorial guinea": "gq", "eritrea": "er", "estonia": "ee", "eswatini": "sz",
    "ethiopia": "et", "falkland islands (malvinas)": "fk", "faroe islands": "fo",
    "federal democratic republic of ethiopia": "et", "federal democratic republic of nepal": "np",
    "federal republic of germany": "de", "federal republic of nigeria": "ng",
    "federal republic of somalia": "so", "federated states of micronesia": "fm",
    "federative republic of brazil": "br", "fiji": "fj", "finland": "fi", "france": "fr",
    "french guiana": "gf", "french polynesia": "pf", "french republic": "fr",
    "french southern territories": "tf", "gabon": "ga", "gabonese republic": "ga", "gambia": "gm",
    "georgia": "ge", "germany": "de", "ghana": "gh", "gibraltar": "gi",
    "grand duchy of luxembourg": "lu", "great britain": "uk", "greece": "gr", "greenland": "gl",
    "grenada": "gd", "guadeloupe": "gp", "guam": "gu", "guatemala": "gt", "guernsey": "gg",
    "guinea": "gn", "guinea-bissau": "gw", "guyana": "gy", "haiti": "ht",
    "hashemite kingdom of jordan": "jo", "heard island and mcdonald islands": "hm",
    "hellenic republic": "gr", "holy see": "va", "holy see (vatican city state)": "va",
    "honduras": "hn", "hong kong": "hk", "hong kong special administrative region of china": "hk",
    "hungary": "hu", "iceland": "is", "independent state of papua new guinea": "pg",
    "independent state of samoa": "ws", "india": "in", "indonesia": "id", "iran": "ir",
    "iran, islamic republic of": "ir", "iraq": "iq", "ireland": "ie",
    "islamic republic of afghanistan": "af", "islamic republic of iran": "ir",
    "islamic republic of mauritania": "mr", "islamic republic of pakistan": "pk",
    "isle of man": "im", "israel": "il", "italian republic": "it", "italy": "it",
    "ivory coast": "ci", "jamaica": "jm", "japan": "jp", "jersey": "je", "jordan": "jo",
    "kazakhstan": "kz", "kenya": "ke", "kingdom of bahrain": "bh", "kingdom of belgium": "be",
    "kingdom of bhutan": "bt", "kingdom of cambodia": "kh", "kingdom of denmark": "dk",
    "kingdom of eswatini": "sz", "kingdom of lesotho": "ls", "kingdom of morocco": "ma",
    "kingdom of norway": "no", "kingdom of saudi arabia": "sa", "kingdom of spain": "es",
    "kingdom of sweden": "se", "kingdom of thailand": "th", "kingdom of the netherlands": "nl",
    "kingdom of tonga": "to", "kiribati": "ki", "korea, democratic people's republic of": "kp",
    "korea, republic of": "kr", "kosovo": "xk", "kuwait": "kw", "kyrgyz republic": "kg",
    "kyrgyzstan": "kg", "lao people's democratic republic": "la", "laos": "la", "latvia": "lv",
    "lebanese republic": "lb", "lebanon": "lb", "lesotho": "ls", "liberia": "lr", "libya": "ly",
    "liechtenstein": "li", "lithuania": "lt", "luxembourg": "lu", "macao": "mo",
    "macao special administrative region of china": "mo", "macau": "mo", "madagascar": "mg",
    "malawi": "mw", "malaysia": "my", "maldives": "mv", "mali": "ml", "malta": "mt",
    "marshall islands": "mh", "martinique": "mq", "mauritania": "mr", "mauritius": "mu",
    "mayotte": "yt", "mexico": "mx", "micronesia": "fm", "micronesia, federated states of": "fm",
    "moldova": "md", "moldova, republic of": "md", "monaco": "mc", "mongolia": "mn",
    "montenegro": "me", "montserrat": "ms", "morocco": "ma", "mozambique": "mz", "myanmar": "mm",
    "namibia": "na", "nauru": "nr", "nepal": "np", "netherlands": "nl", "new caledonia": "nc",
    "new zealand": "nz", "nicaragua": "ni", "niger": "ne", "nigeria": "ng", "niue": "nu",
    "norfolk island": "nf", "north korea": "kp", "north macedonia": "mk",
    "northern mariana islands": "mp", "norway": "no", "oman": "om", "pakistan": "pk", "palau": "pw",
    "palestine": "ps", "palestine, state of": "ps", "palestinian territories": "ps", "panama": "pa",
    "papua new guinea": "pg", "paraguay": "py", "people's democratic republic of algeria": "dz",
    "people's republic of bangladesh": "bd", "people's republic of china": "cn", "peru": "pe",
    "philippines": "ph", "pitcairn": "pn", "plurinational state of bolivia": "bo", "poland": "pl",
    "portugal": "pt", "portuguese republic": "pt", "principality of andorra": "ad",
    "principality of liechtenstein": "li", "principality of monaco": "mc", "puerto rico": "pr",
    "qatar": "qa", "republic of albania": "al", "republic of angola": "ao",
    "republic of armenia": "am", "republic of austria": "at", "republic of azerbaijan": "az",
    "republic of belarus": "by", "republic of benin": "bj", "republic of bosnia and herzegovina": "ba",
    "republic of botswana": "bw", "republic of bulgaria": "bg", "republic of burundi": "bi",
    "republic of cabo verde": "cv", "republic of cameroon": "cm", "republic of chad": "td",
    "republic of chile": "cl", "republic of colombia": "co", "republic of costa rica": "cr",
    "republic of croatia": "hr", "republic of cuba": "cu", "republic of cyprus": "cy",
    "republic of côte d'ivoire": "ci", "republic of djibouti": "dj", "republic of ecuador": "ec",
    "republic of el salvador": "sv", "republic of equatorial guinea": "gq",
    "republic of estonia": "ee", "republic of fiji": "fj", "republic of finland": "fi",
    "republic of ghana": "gh", "republic of guatemala": "gt", "republic of guinea": "gn",
    "republic of guinea-bissau": "gw", "republic of guyana": "gy", "republic of haiti": "ht",
    "republic of honduras": "hn", "republic of iceland": "is", "republic of india": "in",
    "republic of indonesia": "id", "republic of iraq": "iq", "republic of kazakhstan": "kz",
    "republic of kenya": "ke", "republic of kiribati": "ki", "republic of korea": "kr",
    "republic of latvia": "lv", "republic of liberia": "lr", "republic of lithuania": "lt",
    "republic of madagascar": "mg", "republic of malawi": "mw", "republic of maldives": "mv",
    "republic of mali": "ml", "republic of malta": "mt", "republic of mauritius": "mu",
    "republic of moldova": "md", "republic of mozambique": "mz", "republic of myanmar": "mm",
    "republic of namibia": "na", "republic of nauru": "nr", "republic of nicaragua": "ni",
    "republic of north macedonia": "mk", "republic of palau": "pw", "republic of panama": "pa",
    "republic of paraguay": "py", "republic of peru": "pe", "republic of poland": "pl",
    "republic of san marino": "sm", "republic of senegal": "sn", "republic of serbia": "rs",
    "republic of seychelles": "sc", "republic of sierra leone": "sl", "republic of singapore": "sg",
    "republic of slovenia": "si", "republic of south africa": "za", "republic of south sudan": "ss",
    "republic of suriname": "sr", "republic of tajikistan": "tj", "republic of the congo": "cg",
    "republic of the gambia": "gm", "republic of the marshall islands": "mh",
    "republic of the niger": "ne", "republic of the philippines": "ph", "republic of the sudan": "sd",
    "republic of trinidad and tobago": "tt", "republic of tunisia": "tn", "republic of türkiye": "tr",
    "republic of uganda": "ug", "republic of uzbekistan": "uz", "republic of vanuatu": "vu",
    "republic of yemen": "ye", "republic of zambia": "zm", "republic of zimbabwe": "zw",
    "romania": "ro", "russia": "ru", "russian federation": "ru", "rwanda": "rw",
    "rwandese republic": "rw", "réunion": "re", "saint barthélemy": "bl",
    "saint helena, ascension and tristan da cunha": "sh", "saint kitts and nevis": "kn",
    "saint lucia": "lc", "saint martin (french part)": "mf", "saint pierre and miquelon": "pm",
    "saint vincent and the grenadines": "vc", "samoa": "ws", "san marino": "sm",
    "sao tome and principe": "st", "saudi arabia": "sa", "senegal": "sn", "serbia": "rs",
    "seychelles": "sc", "sierra leone": "sl", "singapore": "sg", "sint maarten (dutch part)": "sx",
    "slovak republic": "sk", "slovakia": "sk", "slovenia": "si",
    "socialist republic of viet nam": "vn", "solomon islands": "sb", "somalia": "so",
    "south africa": "za", "south georgia and the south sandwich islands": "gs", "south korea": "kr",
    "south sudan": "ss", "spain": "es", "sri lanka": "lk", "state of israel": "il",
    "state of kuwait": "kw", "state of qatar": "qa", "sudan": "sd", "sultanate of oman": "om",
    "suriname": "sr", "svalbard and jan mayen": "sj", "swaziland": "sz", "sweden": "se",
    "swiss confederation": "ch", "switzerland": "ch", "syria": "sy", "syrian arab republic": "sy",
    "taiwan": "tw", "taiwan, province of china": "tw", "tajikistan": "tj", "tanzania": "tz",
    "tanzania, united republic of": "tz", "thailand": "th", "the gambia": "gm",
    "the state of eritrea": "er", "the state of palestine": "ps", "timor-leste": "tl", "togo": "tg",
    "togolese republic": "tg", "tokelau": "tk", "tonga": "to", "trinidad and tobago": "tt",
    "tunisia": "tn", "turkey": "tr", "turkmenistan": "tm", "turks and caicos islands": "tc",
    "tuvalu": "tv", "türkiye": "tr", "u.k.": "uk", "u.s.a.": "us", "uae": "ae", "uganda": "ug",
    "uk": "uk", "ukraine": "ua", "union of the comoros": "km", "united arab emirates": "ae",
    "united kingdom": "gb", "united kingdom of great britain and northern ireland": "gb",
    "united mexican states": "mx", "united republic of tanzania": "tz", "united states": "us",
    "united states minor outlying islands": "um", "united states of america": "us", "uruguay": "uy",
    "us": "us", "usa": "us", "uzbekistan": "uz", "vanuatu": "vu", "vatican city": "va",
    "venezuela": "ve", "venezuela, bolivarian republic of": "ve", "viet nam": "vn", "vietnam": "vn",
    "virgin islands of the united states": "vi", "virgin islands, british": "vg",
    "virgin islands, u.s.": "vi", "wallis and futuna": "wf", "western sahara": "eh", "yemen": "ye",
    "zambia": "zm", "zimbabwe": "zw", "åland islands": "ax",
}

ALLOWED_SLUGS = {
    "pmp-certification-training", "csm-certification-training",
    "cspo-certification-training", "ai-for-product-owners-microcredential-course",
    "a-cspo-certification-training", "a-csm-certification-training",
    "safe-scrum-master-certification", "leading-safe-certification-training",
    "safe-product-owner-product-manager-certification", "safe-rte-certification",
    "safe-devops-certification", "spc-certification-training",
    "ai-for-scrum-masters-microcredential-course", "itil-5-foundation-certification-training",
    "psm-certification", "psm-ai-essentials-certification-training",
    "pspo-certification-training", "pspo-ai-essentials-certification-training",
    "program-management-professional-certification-training",
    "ccba-certification-training", "cbap-certification-training",
    "ecba-certification-training", "advanced-spc-certification-path",
    "safe-agile-product-management-certification-training", "capm-certification-training",
    "pmi-acp-certification-training", "cpmai-certification-training",
    "prince2-foundation-practitioner-course", "prince2-foundation-certification",
    "prince2-practitioner-certification",
    "lean-portfolio-management-certification-training",
    "safe-advanced-scrum-master-certification", "cal-i-certification-training",
    "cal-ii-certification-training", "pfmp-certification-training",
    "pspo-advanced-certification-training",
}


# Content fingerprint works on Vercel and local hosting without manual version numbers.
_PAGE_HTML = (BASE_DIR / "index.html").read_text(encoding="utf-8")
APP_VERSION = hashlib.sha256(
    _PAGE_HTML.encode("utf-8") + b"\0" + Path(__file__).read_bytes()
    + b"\0" + os.environ.get("VERCEL_DEPLOYMENT_ID", "").encode("utf-8")
).hexdigest()

@app.get("/")
def home():
    return app.response_class(_PAGE_HTML.replace("__SIMPLIAXIS_BUILD_VERSION__", APP_VERSION), mimetype="text/html")

@app.get("/api/version")
def api_version():
    return jsonify(version=APP_VERSION)


@app.after_request
def _no_cache(resp):
    if request.path == "/" or request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store, max-age=0"
    return resp

MONTH_PATTERN = r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?"
MONTH_NUM = {name.lower(): number for number, names in enumerate([
    ("jan", "january"), ("feb", "february"), ("mar", "march"),
    ("apr", "april"), ("may",), ("jun", "june"), ("jul", "july"),
    ("aug", "august"), ("sep", "sept", "september"), ("oct", "october"),
    ("nov", "november"), ("dec", "december")
], start=1) for name in names}


def _month_number(value):
    return MONTH_NUM[value.lower().rstrip(".")]


def _classify_batch(start, end, official_days=None):
    """'weekend' or 'weekday' from the REAL calendar dates (fallback when the site gives no tag).

    - every date Sat/Sun -> weekend;  every date Mon-Fri -> weekday
    - spans both: the official "N Days" decides if it equals only the Sat/Sun count or only the Mon-Fri count
    - otherwise: starts AND ends on Sat/Sun -> weekend, else weekday
    """
    span = (end - start).days + 1
    weekend_dates = sum(1 for i in range(span) if (start + timedelta(days=i)).weekday() >= 5)
    weekday_dates = span - weekend_dates
    if weekend_dates == span:
        return "weekend"
    if weekday_dates == span:
        return "weekday"
    if official_days is not None:
        if official_days == weekend_dates and official_days != weekday_dates:
            return "weekend"
        if official_days == weekday_dates and official_days != weekend_dates:
            return "weekday"
    if start.weekday() >= 5 and end.weekday() >= 5:
        return "weekend"
    return "weekday"


def _fmt_range(start, end, batch_type="calendar", official_days=None):
    """'Mon-DD - Mon-DD (N Days)'. The website's own N wins; otherwise count by batch type."""
    span = (end - start).days + 1
    if official_days is not None and not (1 <= official_days <= span):
        official_days = None
    if official_days is not None:
        days = official_days
    else:
        weekend_n = sum(1 for i in range(span) if (start + timedelta(days=i)).weekday() >= 5)
        weekday_n = span - weekend_n
        if batch_type == "weekend":
            days = weekend_n
        elif batch_type == "weekday":
            # Mon-Fri window: count only Mon-Fri. Starts/ends on a weekend (Fri-Sun, Thu-Sat): every day counts.
            days = weekday_n if (start.weekday() < 5 and end.weekday() < 5) else span
        else:
            days = span
    if days < 1:
        days = span
    day_label = "Day" if days == 1 else "Days"
    start_txt = f"{start.strftime('%b')}-{start.day:02d}"
    if start == end:
        return f"{start_txt} ({days} {day_label})"
    return f"{start_txt} - {end.strftime('%b')}-{end.day:02d} ({days} {day_label})"


_TYPE_WORD_RE = re.compile(r"(?<![a-z])(weekend|weekday)s?(?![a-z])", re.I)


def _extract_structured_events(html, labels=None):
    """Read SimpliAxis's embedded event data (startDate / endDate / duration).
    Returns a list of (start_date, end_date, official_days)."""
    soup = BeautifulSoup(html, "html.parser")
    events, seen = [], set()

    def add(sd, ed, dur):
        try:
            start = date.fromisoformat(str(sd)[:10])
            end = date.fromisoformat(str(ed or sd)[:10])
        except ValueError:
            return
        if end < start or end < date.today() or (end - start).days > 45:
            return
        m = re.search(r"(\d{1,2})", str(dur or ""))
        n = int(m.group(1)) if m else None
        key = (start, end)
        if key not in seen:
            seen.add(key)
            events.append((start, end, n))

    def walk(obj):
        if isinstance(obj, dict):
            if obj.get("startDate"):
                add(obj.get("startDate"), obj.get("endDate"), obj.get("duration"))
                if labels is not None:
                    try:
                        k = (date.fromisoformat(str(obj["startDate"])[:10]),
                             date.fromisoformat(str(obj.get("endDate") or obj["startDate"])[:10]))
                    except ValueError:
                        k = None
                    if k:
                        for v in obj.values():
                            if isinstance(v, str):
                                tm = _TYPE_WORD_RE.search(v)
                                if tm:
                                    labels.setdefault(k, tm.group(1).lower())
                                    break
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    raw_blobs = []
    for sc in soup.find_all("script"):
        blob = sc.string or sc.get_text() or ""
        raw_blobs.append(blob)
        if "startDate" in blob:
            try:
                walk(json.loads(blob))
            except ValueError:
                pass
    pat = re.compile(r'"startDate"\s*:\s*"(\d{4}-\d{2}-\d{2})[^"]*"\s*,\s*"endDate"\s*:\s*"(\d{4}-\d{2}-\d{2})[^"]*"'
                     r'(?:\s*,\s*"duration"\s*:\s*"([^"]*)")?')
    for blob in raw_blobs + [html]:
        for m in pat.finditer(blob):
            add(m.group(1), m.group(2), m.group(3))
    events.sort(key=lambda e: (e[0], e[1]))
    return events


_MONTH_TOKEN = rf"(?:{MONTH_PATTERN})\.?"
_TIME_RE = re.compile(r"\d{1,2}:\d{2}\s*[AaPp]\.?[Mm]")
# Case-sensitive on purpose so "3 DaysOnline" (text glued together) still matches.
_DAYS_RE = re.compile(r"(?<![\w:])(\d{1,2})\s*[Dd]ays?(?![a-z])")
_CARD_DATE_RE = re.compile(
    rf"(?P<sm>{_MONTH_TOKEN})\s+(?P<sd>\d{{1,2}})(?:st|nd|rd|th)?"
    rf"(?:\s*,\s*(?P<sy>20\d{{2}}))?"
    rf"(?:\s*(?:[-\u2013\u2014]|to)\s*(?:(?P<em>{_MONTH_TOKEN})\s+)?(?P<ed>\d{{1,2}})(?![\d:])(?:st|nd|rd|th)?)?"
    rf"(?:\s*,?\s*(?P<y>20\d{{2}})(?!\d))?",
    re.IGNORECASE,
)


def _extract_card_events(html, labels=None):
    """Read the visible schedule cards (range, one-day, year-crossing, with or without 'N Days').
    Returns a list of (start_date, end_date, official_days_or_None)."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
    matches = list(_CARD_DATE_RE.finditer(text))
    events, seen = [], set()
    today = date.today()
    card_label = {}
    if labels is not None and matches:
        words = list(_TYPE_WORD_RE.finditer(text))
        # Filter tabs ("Weekday Batch | Weekend Batch") describe no particular card: ignore them.
        tab_ids = set()
        for w, o in zip(words, words[1:]):
            gap = re.sub(r"(?i)\b(?:batch(?:es)?|classes|schedules?)\b", "", text[w.end():o.start()])
            if w.group(1).lower() != o.group(1).lower() and not re.search(r"[A-Za-z0-9]", gap):
                tab_ids.update((id(w), id(o)))
        words = [w for w in words if id(w) not in tab_ids]
        before = any(0 <= matches[0].start() - w.end() <= 60 for w in words)
        best = {}
        for w in words:
            if before:
                cands = [(dm_.start() - w.end(), k) for k, dm_ in enumerate(matches)
                         if dm_.start() >= w.end() and dm_.start() - w.end() <= 260]
            else:
                cands = [(w.start() - dm_.end(), k) for k, dm_ in enumerate(matches)
                         if dm_.end() <= w.start() and w.start() - dm_.end() <= 260]
            pick = min(cands) if cands else None
            if pick and (pick[1] not in best or pick[0] < best[pick[1]][0]):
                best[pick[1]] = (pick[0], w.group(1).lower())
        card_label = {k: v[1] for k, v in best.items()}
    for i, m in enumerate(matches):
        if not m.group("sm")[0].isupper():
            continue
        try:
            sm = _month_number(m.group("sm"))
            em = _month_number(m.group("em") or m.group("sm"))
            sd = int(m.group("sd"))
            ed = int(m.group("ed") or sd)
            if m.group("y"):
                y = int(m.group("y"))
                if m.group("sy"):
                    sy = int(m.group("sy"))
                else:
                    sy = y - 1 if (em, ed) < (sm, sd) else y
                start, end = date(sy, sm, sd), date(y, em, ed)
            else:
                sy = int(m.group("sy")) if m.group("sy") else today.year
                start, end = date(sy, sm, sd), date(sy, em, ed)
                if end < start:
                    end = date(sy + 1, em, ed)
                if end < today and not m.group("sy"):
                    start = date(start.year + 1, start.month, start.day)
                    end = date(end.year + 1, end.month, end.day)
        except (ValueError, KeyError):
            continue
        if end < start or end < today or (end - start).days > 45:
            continue
        limit = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        tail = text[m.end():min(limit, m.end() + 220)]
        dm = _DAYS_RE.search(tail)
        n = int(dm.group(1)) if dm else None
        if n is None and not _TIME_RE.search(tail[:120]):
            continue
        if not m.group("y") and not _TIME_RE.search(tail[:120]):
            continue
        key = (start, end)
        if key not in seen:
            seen.add(key)
            events.append((start, end, n))
            if labels is not None and i in card_label:
                labels[key] = card_label[i]
    return events


def _collect_events(html, labels=None):
    """Visible cards are authoritative: exactly what the website shows.

    Embedded JSON is used ONLY when the page has no visible cards at all. When cards
    exist, JSON never adds a batch; it only fills a missing 'N Days' count or
    Weekday/Weekend label for a batch the cards already show. This stops removed /
    hidden batches that linger in the page JSON from appearing in the tool."""
    card_labels, json_labels = {}, {}
    cards = _extract_card_events(html, card_labels)
    structured = _extract_structured_events(html, json_labels)

    if cards:
        merged = {(st, en): n for st, en, n in cards}
        for st, en, n in structured:
            if (st, en) in merged and merged[(st, en)] is None:
                merged[(st, en)] = n
        if labels is not None:
            for k, v in json_labels.items():
                if k in merged:
                    labels[k] = v
            for k, v in card_labels.items():      # the label printed on the card wins
                if k in merged:
                    labels[k] = v
        return merged

    merged = {(st, en): n for st, en, n in structured}
    if labels is not None:
        for k, v in json_labels.items():
            if k in merged:
                labels[k] = v
    return merged


def _events_from_json(data, labels=None):
    """Events from a JSON (AJAX) schedule response: structured dates plus any HTML snippets inside it."""
    strings = []

    def walk(o):
        if isinstance(o, str):
            strings.append(o)
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(data)
    pseudo = "\n".join(strings) + "<script>" + json.dumps(data) + "</script>"
    return _collect_events(pseudo, labels)

# ---------------------------------------------------------------------------
# Country handling: only a country SimpliAxis really serves may be used.
# ---------------------------------------------------------------------------
_UK_ALIASES = {"uk", "gb"}

# Countries with verified localized SimpliAxis pages (a valid ISO code is not enough).
_SUPPORTED_NAMES = {
    'af': 'afghanistan', 'al': 'albania', 'dz': 'algeria', 'ad': 'andorra', 'ao': 'angola',
    'ar': 'argentina', 'am': 'armenia', 'au': 'australia', 'at': 'austria', 'az': 'azerbaijan',
    'bh': 'bahrain', 'bd': 'bangladesh', 'by': 'belarus', 'be': 'belgium', 'bj': 'benin',
    'bm': 'bermuda', 'bo': 'bolivia', 'bw': 'botswana', 'br': 'brazil', 'bg': 'bulgaria',
    'kh': 'cambodia', 'cm': 'cameroon', 'ca': 'canada', 'cf': 'central african republic',
    'cl': 'chile', 'cn': 'china', 'co': 'colombia', 'hr': 'croatia', 'cu': 'cuba', 'cy': 'cyprus',
    'cz': 'czech republic', 'dk': 'denmark', 'do': 'dominican republic', 'eg': 'egypt',
    'ee': 'estonia', 'et': 'ethiopia', 'fj': 'fiji', 'fi': 'finland', 'fr': 'france',
    'ge': 'georgia', 'de': 'germany', 'gh': 'ghana', 'gr': 'greece', 'hk': 'hong kong',
    'hu': 'hungary', 'is': 'iceland', 'in': 'india', 'id': 'indonesia', 'ir': 'iran', 'iq': 'iraq',
    'ie': 'ireland', 'il': 'israel', 'it': 'italy', 'jm': 'jamaica', 'jp': 'japan', 'jo': 'jordan',
    'ke': 'kenya', 'kw': 'kuwait', 'lv': 'latvia', 'lb': 'lebanon', 'lr': 'liberia', 'ly': 'libya',
    'lt': 'lithuania', 'lu': 'luxembourg', 'my': 'malaysia', 'mv': 'maldives', 'mt': 'malta',
    'mx': 'mexico', 'mn': 'mongolia', 'me': 'montenegro', 'mm': 'myanmar', 'np': 'nepal',
    'nl': 'netherlands', 'nz': 'new zealand', 'ng': 'nigeria', 'kp': 'north korea',
    'ni': 'northern ireland', 'no': 'norway', 'om': 'oman', 'pk': 'pakistan', 'pa': 'panama',
    'pg': 'papua new guinea', 'py': 'paraguay', 'pe': 'peru', 'ph': 'philippines', 'pl': 'poland',
    'pt': 'portugal', 'qa': 'qatar', 're': 'reunion', 'ro': 'romania', 'ru': 'russia',
    'sm': 'san marino', 'sa': 'saudi arabia', 'sn': 'senegal', 'rs': 'serbia', 'sg': 'singapore',
    'sk': 'slovakia', 'si': 'slovenia', 'so': 'somalia', 'za': 'south africa', 'kr': 'south korea',
    'ss': 'south sudan', 'es': 'spain', 'lk': 'sri lanka', 'sd': 'sudan', 'se': 'sweden',
    'ch': 'switzerland', 'sy': 'syria', 'tw': 'taiwan', 'tz': 'tanzania', 'th': 'thailand',
    'tn': 'tunisia', 'tr': 'turkey', 'ug': 'uganda', 'ua': 'ukraine', 'uy': 'uruguay',
    'uz': 'uzbekistan', 've': 'venezuela', 'vn': 'vietnam', 'ye': 'yemen', 'zm': 'zambia',
    'zw': 'zimbabwe',
}
SUPPORTED_SITE_COUNTRIES = {c: {c, n} for c, n in _SUPPORTED_NAMES.items()}
SUPPORTED_SITE_COUNTRIES['ae'] = {'ae', 'uae', 'united arab emirates', 'united arab emirates (uae)'}
SUPPORTED_SITE_COUNTRIES['gb'] = {'britain', 'england', 'gb', 'great britain', 'uk', 'united kingdom',
                                  'united kingdom / uk'}
SUPPORTED_SITE_COUNTRIES['us'] = {'united states', 'united states of america', 'united states / usa',
                                  'united states/usa', 'us', 'usa'}


def _resolve_country(raw):
    """Resolve only country markets known to have localized SimpliAxis pages."""
    value = re.sub(r"\s+", " ", (raw or "").strip().lower())
    if not value:
        return None
    value = value.replace(" / ", "/")
    for code, aliases in SUPPORTED_SITE_COUNTRIES.items():
        if value in aliases:
            return code
    code = COUNTRY_CODES.get(value)
    if code in SUPPORTED_SITE_COUNTRIES:
        return code
    if re.fullmatch(r"[a-z]{2}", value) and value in SUPPORTED_SITE_COUNTRIES:
        return value
    return None


def _country_variants(code):
    return ["uk", "gb"] if code in _UK_ALIASES else [code]


def _want_codes(code):
    return set(_UK_ALIASES) if code in _UK_ALIASES else {code}


def _page_country(html):
    """The country SimpliAxis actually rendered, from the heading
    'Schedules for ... in USA' -> 'USA'."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all(["h1", "h2", "h3", "h4"]):
        text = re.sub(r"\s+", " ", tag.get_text(" ", strip=True))
        m = re.match(r"^Schedules? for .+ in ([A-Za-z][A-Za-z .,'&()\u2019-]{1,60})$", text)
        if m:
            return m.group(1).strip()
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
    m = re.search(r"Schedules? for [^|]{3,160}? Training in ([A-Z][A-Za-z.' -]{1,40}?)(?= [A-Z\u00ae(]| Upcoming|$)", text)
    return m.group(1).strip() if m else None


def _name_matches(site_name, want, requested_name):
    n = re.sub(r"\s+", " ", (site_name or "").strip().lower())
    if not n:
        return False
    if n == requested_name:
        return True
    code = COUNTRY_CODES.get(n)
    return bool(code) and code in want


def _page_verdict(resp, html, want, prefixes, requested_name):
    """(is_requested_country, country_name_shown_by_site)."""
    shown = _page_country(html)
    if shown:
        return _name_matches(shown, want, requested_name), shown
    path = urlparse(resp.url).path
    kept = any(path == f"/{p}" or path.startswith(f"/{p}/") for p in prefixes)
    return kept, None


_STATIC_EXT = re.compile(r"\.(?:js|css|png|jpe?g|gif|svg|webp|ico|woff2?|ttf|map)(?:\?|$)", re.I)
_MAX_EXTRA_PAGES = 8
_MAX_PAGES = 12


def _discover_more_urls(html, base_url, slug):
    """Further pages of THIS course's schedule list: ?page=N links, rel=next, AJAX endpoints."""
    soup = BeautifulSoup(html, "html.parser")
    base = urlparse(base_url)
    found = []

    def keep(u):
        p = urlparse(u)
        if p.netloc.replace("www.", "") != base.netloc.replace("www.", "") or _STATIC_EXT.search(u):
            return
        u = u.split("#")[0]
        if u != base_url and u not in found:
            found.append(u)

    for tag in soup.select("a[href], link[rel~=next]"):
        href = tag.get("href") or ""
        full = urljoin(base_url, href)
        p = urlparse(full)
        if re.search(r"[?&](?:page|p|pg|offset|start)=\d+", href) and p.path.rstrip("/") == base.path.rstrip("/"):
            keep(full)
    for sc in soup.find_all("script"):
        blob = sc.string or sc.get_text() or ""
        for m in re.finditer(r"""["']((?:https?:)?//[^"'\s]+|/[^"'\s]+)["']""", blob):
            raw = m.group(1)
            if slug in raw and re.search(r"schedul|batch|load|more|page=", raw, re.I):
                keep(urljoin(base_url, raw))
    return found[:_MAX_EXTRA_PAGES]


def _fetch_events(url, headers, slug, debug_log, labels=None, verify=None):
    """Fetch one URL (+ its extra pages) -> merged {(start, end): official_days}.
    With verify, the first page must prove it is the requested country's page, else nothing is used."""
    merged = {}
    queue, visited = [url], set()
    first_ok = verify is None
    while queue and len(visited) <= _MAX_PAGES + _MAX_EXTRA_PAGES:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        try:
            h = dict(headers)
            if current != url:
                h["X-Requested-With"] = "XMLHttpRequest"
            resp = requests.get(current, headers=h, timeout=20, allow_redirects=True)
            resp.raise_for_status()
        except requests.RequestException as exc:
            debug_log.append({"url": current, "error": str(exc)})
            continue
        ctype = resp.headers.get("Content-Type", "").lower()
        events = {}
        if "json" in ctype:
            if first_ok:
                try:
                    events = _events_from_json(resp.json(), labels)
                except ValueError:
                    pass
        else:
            if current == url and verify is not None:
                first_ok, shown = _page_verdict(resp, resp.text, verify["want"], verify["prefixes"], verify["name"])
                debug_log.append({"url": current, "final_url": resp.url, "site_country": shown,
                                  "country_ok": first_ok})
                if not first_ok:
                    break
            if first_ok:
                events = _collect_events(resp.text, labels)
            if first_ok and current == url:
                for extra in _discover_more_urls(resp.text, resp.url, slug):
                    if extra not in visited and extra not in queue:
                        queue.append(extra)
                page_text = re.sub(r"\s+", " ", BeautifulSoup(resp.text, "html.parser").get_text(" "))
                tm = re.search(r"of\s+(\d+)\s+results", page_text, re.I)
                if tm and events:
                    total = int(tm.group(1))
                    pages = min(-(-total // len(events)), _MAX_PAGES)
                    sep = "&" if "?" in url else "?"
                    paged = [f"{url}{sep}page={n}" for n in range(2, pages + 1)]
                    queue = [q for q in queue if q not in paged] + paged
                    debug_log.append({"url": current, "total_results": total, "page_urls": len(paged)})
        debug_log.append({"url": current, "final_url": resp.url, "events": len(events)})
        fresh = [k for k in events if k not in merged]
        for key, n in events.items():
            if n is not None or key not in merged:
                merged[key] = n
        if re.search(r"[?&]page=\d+$", current) and not fresh:
            queue = [q for q in queue if not re.search(r"[?&]page=\d+$", q)]
    return merged


@app.get("/api/live-schedules")
def api_live_schedules():
    requested_name = re.sub(r"\s+", " ", (request.args.get("country") or "").strip().lower())
    slug = (request.args.get("slug") or "").strip().strip("/")
    requested_path = (request.args.get("path") or "").strip()
    want_debug = request.args.get("debug") == "1"
    country_code = _resolve_country(requested_name)
    if not country_code:
        return jsonify(error=f"'{request.args.get('country', '')}' is not a country SimpliAxis lists. "
                             "Choose a country listed in the Country dropdown. Only verified SimpliAxis country pages are supported."), 400
    prefixes = _country_variants(country_code)
    verify = dict(want=_want_codes(country_code), prefixes=prefixes, name=requested_name)

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        return jsonify(error="Invalid course slug. Enter only the slug, without https:// or query parameters."), 400

    # Read ONLY the page the "Open Live Schedule Page" button opens, so the list matches
    # what the customer sees. Never accept a full external URL.
    paths = []
    if requested_path:
        requested_path = requested_path.split("#")[0]
        if not requested_path.startswith("/") or ".." in requested_path or "?" in requested_path:
            return jsonify(error="Invalid page path."), 400
        paths.append(requested_path)
    if not paths:
        paths.append(f"/schedules/{slug}")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    }

    # Country-prefixed site (/in/..., /us/...) and the country-neutral site. A variant is used
    # ONLY if SimpliAxis itself shows it is the requested country. Variants are never mixed.
    variants = {}
    for pre in prefixes:
        variants[f"country:{pre}"] = [f"https://www.simpliaxis.com/{pre}{p}" for p in paths]
    variants["neutral"] = [f"https://www.simpliaxis.com{p}" for p in paths]

    def run_variant(name):
        log, merged, labels = [], {}, {}
        for page_url in variants[name]:
            for key, n in _fetch_events(page_url, headers, slug, log, labels, verify).items():
                if n is not None or key not in merged:
                    merged[key] = n
        return name, merged, log, labels

    results, all_labels = {}, {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name, merged, log, labels in pool.map(run_variant, list(variants)):
            results[name] = (merged, log)
            all_labels[name] = labels

    debug = {name: log for name, (_, log) in results.items()}
    reachable = any(("final_url" in entry) for _, log in results.values() for entry in log)
    if not reachable:
        app.logger.error("Failed to fetch SimpliAxis schedule page: %s", debug)
        body = dict(error="The server could not fetch the SimpliAxis course page. Verify the page path and check the server error log.")
        if want_debug:
            body["debug"] = debug
        return jsonify(body), 502

    seen_countries = sorted({e["site_country"] for _, log in results.values() for e in log
                             if e.get("site_country") and not e.get("country_ok")})
    good = {n: r for n, r in results.items() if r[0]}
    if not good:
        shown = ", ".join(seen_countries)
        msg = (f"SimpliAxis did not return {requested_name.title()} schedules for this course"
               + (f" (it showed: {shown})" if shown else "")
               + ". Nothing was added, so no wrong dates reach the email. Open Live Schedule Page and copy the dates manually.")
        body = dict(schedules=[], message=msg, site_country=shown or None, country_verified=False,
                    source=variants["neutral"][0])
        if want_debug:
            body["debug"] = debug
        return jsonify(body)

    best_name = max(good, key=lambda n: len(good[n][0]))
    merged = results[best_name][0]
    source = next((e["final_url"] for e in results[best_name][1] if e.get("events")), variants[best_name][0])

    schedules, schedule_types = [], []
    if merged:
        ordered = sorted(merged.items())
        site_labels = all_labels.get(best_name, {})
        # 1) type: the website's own tag wins, the calendar is only a fallback
        schedule_types = [site_labels.get((st, en)) or _classify_batch(st, en, n) for (st, en), n in ordered]
        # 2) days: counted with that SAME type, so tag and count can never disagree
        schedules = [_fmt_range(st, en, t, n) for ((st, en), n), t in zip(ordered, schedule_types)]
        if want_debug:
            debug["site_labels_found"] = {f"{a}..{b}": t for (a, b), t in site_labels.items()}

    if not schedules:
        body = dict(
            schedules=[], schedule_types=[], source=source, country_verified=True,
            country=requested_name.title(),
            message=(f"No upcoming schedules were found on the verified SimpliAxis page for {requested_name.title()} and this course. "
                     "Open Live Schedule Page to confirm the website's current availability. No dates from another country were used.")
        )
    else:
        totals = [e["total_results"] for e in results[best_name][1] if e.get("total_results")]
        body = dict(schedules=schedules, schedule_types=schedule_types, source=source,
                    country_verified=True, country=requested_name.title())
        if totals:
            body["total_results"] = max(totals)
    if want_debug:
        body["debug"] = debug
    return jsonify(body)

# ---------------------------------------------------------------------------
# Shared salesperson list (names only). Redis on Vercel, salespeople.json elsewhere.
# ---------------------------------------------------------------------------
SALES_FILE = BASE_DIR / "salespeople.json"
SALES_DEFAULT = ["Guruprasad"]
_sales_lock = threading.Lock()

def _redis_env():
    """(url, token), also when Vercel adds a custom prefix such as STORAGE_KV_REST_API_URL."""
    for url_name, token_name in (("KV_REST_API_URL", "KV_REST_API_TOKEN"),
                                 ("UPSTASH_REDIS_REST_URL", "UPSTASH_REDIS_REST_TOKEN")):
        for key in sorted(os.environ, key=len):
            if key.endswith(url_name):
                url = os.environ[key].strip().strip('"').rstrip("/")
                token = os.environ.get(key[:-len(url_name)] + token_name, "").strip().strip('"')
                if url and token:
                    return url, token
    return "", ""


_REDIS_URL, _REDIS_TOKEN = _redis_env()
_SALES_HASH = "simpliaxis:salespeople"
_SALES_INIT = "simpliaxis:salespeople:init"
_NO_DISK = ("Server cannot save names here ({}). On Vercel, connect an Upstash Redis "
            "database (Storage tab) and redeploy.")


class SalesStoreError(Exception):
    pass


def _redis(*cmd):
    try:
        r = requests.post(_REDIS_URL, json=list(cmd),
                          headers={"Authorization": "Bearer " + _REDIS_TOKEN}, timeout=8)
        data = r.json()
    except (requests.RequestException, ValueError) as e:
        raise SalesStoreError(f"Cannot reach the Redis database ({e.__class__.__name__}).")
    if r.status_code != 200 or "error" in data:
        raise SalesStoreError("Redis error: " + str(data.get("error", r.status_code)))
    return data.get("result")


def _redis_names():
    if _redis("SETNX", _SALES_INIT, "1") == 1:
        for n in SALES_DEFAULT:
            _redis("HSETNX", _SALES_HASH, n.lower(), n)
    flat = _redis("HGETALL", _SALES_HASH) or []
    return [flat[i + 1] for i in range(0, len(flat) - 1, 2)]


def _read_sales():
    if _REDIS_URL and _REDIS_TOKEN:
        return _redis_names()
    try:
        data = json.loads(SALES_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [x for x in data if isinstance(x, str) and x.strip()]
    except (OSError, ValueError):
        pass
    return list(SALES_DEFAULT)


def _write_sales(names):
    fd, tmp = tempfile.mkstemp(dir=str(BASE_DIR), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(names, f, ensure_ascii=False, indent=1)
    os.replace(tmp, SALES_FILE)


def _sales_add(name):
    """Returns (final_name, names). Case-insensitive duplicate reuses the existing spelling."""
    if _REDIS_URL and _REDIS_TOKEN:
        _redis_names()
        _redis("HSETNX", _SALES_HASH, name.lower(), name)
        names = _redis_names()
        final = next((n for n in names if n.lower() == name.lower()), name)
        return final, names
    with _sales_lock:
        names = _read_sales()
        hit = next((n for n in names if n.lower() == name.lower()), None)
        if hit:
            return hit, names
        names.append(name)
        try:
            _write_sales(names)
        except OSError as e:
            raise SalesStoreError(_NO_DISK.format(e.strerror or e))
        return name, names


def _sales_remove(name):
    if _REDIS_URL and _REDIS_TOKEN:
        _redis_names()
        _redis("HDEL", _SALES_HASH, name.lower())
        return _redis_names()
    with _sales_lock:
        names = [n for n in _read_sales() if n.lower() != name.lower()]
        try:
            _write_sales(names)
        except OSError as e:
            raise SalesStoreError(_NO_DISK.format(e.strerror or e))
        return names


def _clean_name(raw):
    name = re.sub(r"\s+", " ", str(raw or "")).strip().lstrip("@").strip()
    return name[:60]


@app.get("/api/salespeople")
def api_salespeople_get():
    try:
        names = _read_sales()
    except SalesStoreError as e:
        return jsonify(error=str(e)), 500
    return jsonify(names=names)


@app.post("/api/salespeople")
def api_salespeople_add():
    name = _clean_name((request.get_json(silent=True) or {}).get("name"))
    if not name:
        return jsonify(error="Please type a name."), 400
    try:
        final, names = _sales_add(name)
    except SalesStoreError as e:
        return jsonify(error=str(e)), 500
    return jsonify(names=names, name=final)


@app.delete("/api/salespeople")
def api_salespeople_delete():
    name = _clean_name((request.get_json(silent=True) or {}).get("name"))
    try:
        names = _sales_remove(name)
    except SalesStoreError as e:
        return jsonify(error=str(e)), 500
    return jsonify(names=names)


# ---------------------------------------------------------------------------
# Shared regional sales and custom courses. Redis is authoritative on Vercel.
# Legacy /api/salespeople remains separate for compatibility.
# ---------------------------------------------------------------------------

_SHARED_SALES = 'simpliaxis:directory:v1:sales'
_SHARED_COURSES = 'simpliaxis:directory:v1:courses'
_SHARED_INIT = 'simpliaxis:directory:v1:initialized'
_SHARED_REGIONS = {'USA', 'India', 'APAC', 'MEA', 'Europe'}
_SHARED_DEFAULT = {
    'Vidya': 'India', 'Yash': 'India', 'Sunil': 'India',
    'Abhishek': 'India', 'Akhilesh': 'MEA', 'Sampoorna': 'USA',
    'Ahamed': 'USA', 'Vaibhav': 'USA', 'Debendra': 'USA',
}
# Same names as DEFAULT_COURSES in index.html; never shadow a built-in.
_SHARED_BUILTINS = {name.casefold() for name in [
    'PMP','CSM','CSPO','AI-PO','A-CSPO','A-CSM','SSM','Leading SAFe','SAFe POPM',
    'SAFe RTE','SAFe DevOps','SAFe SPC','AI for Scrum Master','ITIL5','PSM-1',
    'PSM-AI','PSPO-1','PSPO-AI','PgMP','CCBA','CBAP','ECBA','ASPC','SAFe APM',
    'CAPM','PMI-ACP','CPMAI','Prince2 F+P','Prince2 F','Prince2 P','SAFe LPM',
    'SASM','CAL1','CAL2','PfMP','PSPO Advance',
    # Protect special lookup / prototype names used by the frontend.
    'constructor','prototype','__proto__','toString','valueOf','hasOwnProperty',
    'isPrototypeOf','propertyIsEnumerable','toLocaleString','__defineGetter__',
    '__defineSetter__','__lookupGetter__','__lookupSetter__',
]}


def _shared_key(name, region):
    return name.casefold() + '|' + region


# One atomic Redis operation per request, including initialization, writes and
# reading the resulting snapshot. Deleting the final row does not reseed defaults.
_SHARED_LUA = r'''
if redis.call('EXISTS', KEYS[3]) == 0 then
    local seeds = cjson.decode(ARGV[1])
    for k,v in pairs(seeds) do redis.call('HSETNX', KEYS[1], k, v) end
    redis.call('SET', KEYS[3], '1')
end
-- Migrate the old combined region without resetting the shared directory.
local oldrows = redis.call('HGETALL', KEYS[1])
for i=1,#oldrows,2 do
    local oldkey = oldrows[i]
    if string.sub(oldkey, -11) == '|India/APAC' then
        local entry = cjson.decode(oldrows[i+1])
        entry.region = 'India'
        local newkey = string.sub(oldkey, 1, #oldkey-11) .. '|India'
        redis.call('HSETNX', KEYS[1], newkey, cjson.encode(entry))
        redis.call('HDEL', KEYS[1], oldkey)
    end
end
-- Split of MEA/Europe: old rows become MEA (change to Europe in the app if needed).
local rows = redis.call('HGETALL', KEYS[1])
for i=1,#rows,2 do
    local oldkey = rows[i]
    if string.sub(oldkey, -11) == '|MEA/Europe' then
        local entry = cjson.decode(rows[i+1])
        entry.region = 'MEA'
        local newkey = string.sub(oldkey, 1, #oldkey-11) .. '|MEA'
        redis.call('HSETNX', KEYS[1], newkey, cjson.encode(entry))
        redis.call('HDEL', KEYS[1], oldkey)
    end
end
local op, kind, key, val, nextkey = ARGV[2], ARGV[3], ARGV[4], ARGV[5], ARGV[6]
local hash = KEYS[1]
if kind == 'courses' then hash = KEYS[2] end
local code = 200
if op == 'POST' then
    if redis.call('HSETNX', hash, key, val) == 0 then code = 409 end
elseif op == 'DELETE' then
    if redis.call('HDEL', hash, key) == 0 then code = 404 end
elseif op == 'PATCH' then
    if redis.call('HEXISTS', hash, key) == 0 then code = 404
    elseif key ~= nextkey and redis.call('HEXISTS', hash, nextkey) == 1 then code = 409
    else redis.call('HDEL', hash, key); redis.call('HSET', hash, nextkey, val) end
elseif op == 'IMPORT' then
    local data = cjson.decode(val)
    for k,v in pairs(data.sales) do redis.call('HSETNX', KEYS[1], k, v) end
    for k,v in pairs(data.courses) do redis.call('HSETNX', KEYS[2], k, v) end
end
return {code, redis.call('HVALS', KEYS[1]), redis.call('HVALS', KEYS[2])}
'''


def _directory(op='GET', kind='', key='', value='', nextkey=''):
    if not (_REDIS_URL and _REDIS_TOKEN):
        raise SalesStoreError('Shared storage is not configured. Connect Upstash Redis in Vercel and redeploy.')
    seeds = {_shared_key(n, r): json.dumps({'name': n, 'region': r}) for n, r in _SHARED_DEFAULT.items()}
    result = _redis('EVAL', _SHARED_LUA, 3, _SHARED_SALES, _SHARED_COURSES, _SHARED_INIT,
                    json.dumps(seeds), op, kind, key, value, nextkey)
    code, sales, courses = result
    entries = sorted((json.loads(x) for x in sales), key=lambda x: (x['name'].casefold(), x['region']))
    custom = sorted((json.loads(x) for x in courses), key=lambda x: x['name'].casefold())
    return int(code), {'entries': entries, 'courses': {x['name']: [x['slug'], x['param']] for x in custom}}


def _directory_response(*args):
    try:
        code, data = _directory(*args)
    except (SalesStoreError, ValueError, TypeError, KeyError) as exc:
        app.logger.warning('Shared directory unavailable: %s', type(exc).__name__)
        reason = str(exc) if isinstance(exc, SalesStoreError) else 'Saved data could not be read.'
        return jsonify(error='Shared storage unavailable: ' + reason), 503
    if code == 409:
        data['error'] = 'This name already exists for the selected region or course. No duplicate was added.'
    elif code == 404:
        data['error'] = 'This entry no longer exists. Refresh the shared list and try again.'
    return jsonify(data), code


def _shared_sales_data(data):
    raw = data.get('name')
    name = re.sub(r'\s+', ' ', raw).strip().lstrip('@').strip() if isinstance(raw, str) else ''
    region = data.get('region')
    if region == 'MEA/Europe':
        region = 'MEA'
    if region == 'India/APAC':
        region = 'India'
    if not name or len(name) > 60 or '|' in name or any(ord(c) < 32 for c in name) or not isinstance(region, str) or region not in _SHARED_REGIONS:
        raise ValueError('Enter a valid name (1–60 characters) and region.')
    email = data.get('email')
    email = email.strip().lower() if isinstance(email, str) else ''
    if email and (len(email) > 120 or not re.fullmatch(r'[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}', email)):
        raise ValueError('Enter a valid sales person email address (or leave it blank).')
    entry = {'name': name, 'region': region}
    if email:
        entry['email'] = email
    return entry


def _shared_course_data(data, deleting=False):
    raw = data.get('name')
    name = raw.strip() if isinstance(raw, str) else ''
    if not name or len(name) > 120 or any(ord(c) < 32 for c in name) or name.casefold() in _SHARED_BUILTINS:
        raise ValueError('Enter a valid custom course name. Built-in course names cannot be changed.')
    if deleting:
        return {'name': name}
    slug, param = data.get('slug'), data.get('param')
    if not isinstance(slug, str) or len(slug) > 200 or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise ValueError('Enter a valid course slug (lowercase letters, numbers and hyphens).')
    if not isinstance(param, str) or len(param) > 100 or not re.fullmatch(r'[a-zA-Z0-9_-]+', param):
        raise ValueError('Enter a valid tracking parameter.')
    return {'name': name, 'slug': slug, 'param': param}


@app.get('/api/storage-status')
def api_storage_status():
    # Never returns the URL or token.
    if not (_REDIS_URL and _REDIS_TOKEN):
        return jsonify(connected=False, reason='No REST URL/token variables found. Connect Upstash Redis to this project, then redeploy.'), 503
    try:
        _directory()
    except (SalesStoreError, ValueError, TypeError, KeyError) as exc:
        return jsonify(connected=False, reason=str(exc)), 503
    return jsonify(connected=True)


@app.get('/api/shared-directory')
def api_shared_directory():
    return _directory_response()


@app.route('/api/sales-entries', methods=['GET', 'POST', 'PATCH', 'DELETE'])
def api_shared_sales_entries():
    if request.method == 'GET':
        return _directory_response()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error='Invalid request.'), 400
    try:
        entry = _shared_sales_data(data)
        key = _shared_key(entry['name'], entry['region'])
        nextkey = ''
        if request.method == 'PATCH':
            entry = _shared_sales_data({'name': entry['name'], 'region': data.get('new_region'), 'email': data.get('email')})
            nextkey = _shared_key(entry['name'], entry['region'])
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return _directory_response(request.method, 'sales', key, json.dumps(entry), nextkey)


@app.route('/api/custom-courses', methods=['GET', 'POST', 'DELETE'])
def api_shared_courses():
    if request.method == 'GET':
        return _directory_response()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error='Invalid request.'), 400
    try:
        course = _shared_course_data(data, request.method == 'DELETE')
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return _directory_response(request.method, 'courses', course['name'].casefold(), json.dumps(course))


@app.post('/api/shared-directory/import')
def api_shared_import():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('entries'), list) or not isinstance(data.get('courses'), list):
        return jsonify(error='Invalid import data.'), 400
    if len(data['entries']) + len(data['courses']) > 500:
        return jsonify(error='Import at most 500 entries at once.'), 400
    sales, courses = {}, {}
    try:
        for raw in data['entries']:
            if not isinstance(raw, dict): raise ValueError('Invalid sales entry.')
            entry = _shared_sales_data(raw)
            sales[_shared_key(entry['name'], entry['region'])] = json.dumps(entry)
        for raw in data['courses']:
            if not isinstance(raw, dict): raise ValueError('Invalid course entry.')
            course = _shared_course_data(raw)
            courses[course['name'].casefold()] = json.dumps(course)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return _directory_response('IMPORT', '', '', json.dumps({'sales': sales, 'courses': courses}))


if __name__ == "__main__":
    # Local testing only. On PythonAnywhere / Vercel the platform imports `app`.
    app.run(host="127.0.0.1", port=5000, debug=True)
