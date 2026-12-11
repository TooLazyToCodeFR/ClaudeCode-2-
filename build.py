#!/usr/bin/env python3
"""Daily News Briefing — fetches outlet RSS feeds and builds a themed static site.

Run:  python3 build.py          (writes ./site/index.html, one page with every section)
No third-party packages needed. Feeds that fail fall back to the last good copy
stored in ./data/cache.json, so a flaky outlet never blanks a page.
"""
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from themes import render_site

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
DATA = ROOT / "data"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X) DailyNewsBriefing/1.0"
MAX_AGE_HOURS = 72
PER_OUTLET = 7

TRUMP_RE = re.compile(
    r"\btrump|white house|administration|\bvance\b|executive order|tariff|cabinet|"
    r"hegseth|rubio|bessent|leavitt|\bnoem\b|\bbondi\b|\bpatel\b|\bice\b|deport|"
    r"\bdoge\b|pentagon|oval office|press secretary|attorney general|national guard|"
    r"federal (?:judge|court|workers|agencies|government)|shutdown|pardon",
    re.I,
)

SECTIONS = [
    {
        "key": "f1", "file": "f1.html", "name": "Formula 1", "short": "F1",
        "stop": {"f1", "formula", "race", "races", "racing", "team", "teams", "driver", "drivers",
                 "season", "gp", "grand", "prix", "car", "cars", "championship", "title", "2025", "2026", "2027"},
        "outlets": [
            ("Formula1.com", "https://www.formula1.com/en/latest/all.xml", "https://www.formula1.com/en/latest"),
            ("BBC Sport", "https://feeds.bbci.co.uk/sport/formula1/rss.xml", "https://www.bbc.com/sport/formula1"),
            ("Autosport", "https://www.autosport.com/rss/f1/news/", "https://www.autosport.com/f1/"),
            ("Motorsport.com", "https://www.motorsport.com/rss/f1/news/", "https://www.motorsport.com/f1/news/"),
            ("The Race", "https://www.the-race.com/feed/", "https://www.the-race.com/formula-1/"),
            ("PlanetF1", "https://www.planetf1.com/feed", "https://www.planetf1.com/"),
        ],
    },
    {
        "key": "soccer", "file": "soccer.html", "name": "Soccer", "short": "Soccer",
        "stop": {"football", "soccer", "league", "club", "clubs", "match", "game", "games", "player",
                 "players", "manager", "goal", "goals", "win", "wins", "fans", "team", "side", "season",
                 "january", "transfer", "transfers", "sign", "signing", "gossip", "rumor", "rumour", "rumors", "rumours"},
        "outlets": [
            ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/rss.xml", "https://www.bbc.com/sport/football"),
            ("ESPN FC", "https://www.espn.com/espn/rss/soccer/news", "https://www.espn.com/soccer/"),
            ("The Guardian", "https://www.theguardian.com/football/rss", "https://www.theguardian.com/football"),
            ("Sky Sports", "https://www.skysports.com/rss/12040", "https://www.skysports.com/football"),
            ("Football365", "https://www.football365.com/feed", "https://www.football365.com/"),
        ],
    },
    {
        "key": "trump", "file": "trump.html", "name": "Trump Administration", "short": "Trump Admin",
        "stop": {"trump", "trumps", "president", "administration", "white", "house", "u.s", "us",
                 "america", "american", "americans", "government", "federal", "officials", "official"},
        "outlets": [
            ("The Hill", "https://thehill.com/homenews/administration/feed/", "https://thehill.com/homenews/administration/", False),
            ("Politico", "https://rss.politico.com/politics-news.xml", "https://www.politico.com/politics"),
            ("New York Times", "https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml", "https://www.nytimes.com/section/politics"),
            ("Washington Post", "https://feeds.washingtonpost.com/rss/politics", "https://www.washingtonpost.com/politics/"),
            ("Fox News", "https://moxie.foxnews.com/google-publisher/politics.xml", "https://www.foxnews.com/politics"),
            ("NPR", "https://feeds.npr.org/1014/rss.xml", "https://www.npr.org/sections/politics/"),
            ("CBS News", "https://www.cbsnews.com/latest/rss/politics", "https://www.cbsnews.com/politics/"),
            ("The Guardian US", "https://www.theguardian.com/us-news/us-politics/rss", "https://www.theguardian.com/us-news/us-politics"),
            ("BBC News", "https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml", "https://www.bbc.com/news/world/us_and_canada"),
        ],
        "filter": TRUMP_RE,
    },
    {
        "key": "tech", "file": "tech.html", "name": "Technology", "short": "Tech",
        "stop": {"tech", "technology", "ai", "app", "apps", "company", "companies", "new", "launch",
                 "launches", "users", "update", "deal", "deals", "best", "review"},
        "outlets": [
            ("The Verge", "https://www.theverge.com/rss/index.xml", "https://www.theverge.com/"),
            ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index", "https://arstechnica.com/"),
            ("TechCrunch", "https://techcrunch.com/feed/", "https://techcrunch.com/"),
            ("Wired", "https://www.wired.com/feed/rss", "https://www.wired.com/"),
            ("Engadget", "https://www.engadget.com/rss.xml", "https://www.engadget.com/"),
            ("BBC Tech", "https://feeds.bbci.co.uk/news/technology/rss.xml", "https://www.bbc.com/news/technology"),
            ("MIT Tech Review", "https://www.technologyreview.com/feed/", "https://www.technologyreview.com/"),
        ],
    },
]

STOP = set("""
a about above after again against all also am an and any are as at be because been before being
below between both but by can could did do does doing down during each few for from further had
has have having he her here hers him his how i if in into is it its itself just me more most my
no nor not now of off on once only or other our out over own same she should so some such than
that the their theirs them then there these they this those through to too under until up very
was we were what when where which while who whom why will with would you your yours
says said say saying new news latest live update updates report reports reveals revealed explains
week weeks day days year years time first last next one two three back amid ahead get gets got
make makes made take takes like could may might still set sets plan plans want wants call calls
watch look looks inside how why what after over vs v big top best way ways says thing things
know need going go goes come comes give gives full free here's it's he's she's they're don't
can't won't isn't biggest major key really just seen see sees around without against despite
another named mean means meaning amid among across within whose
monday tuesday wednesday thursday friday saturday sunday today tonight yesterday tomorrow
""".split())


# ---------------------------------------------------------------- fetching ----

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def local(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def clean_text(raw):
    if not raw:
        return ""
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = html.unescape(html.unescape(t))
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(?i)\s*(continue reading\.*|read more\.*|read full article.*|\[…\]|\[\.\.\.\])\s*$", "", t)
    t = re.sub(r"(?i)\s*the post .{0,200}? appeared first on .{0,80}?\.?$", "", t)
    t = re.sub(r"(?i)^(listen|watch)\s*:\s*", "", t)
    return t.strip(" -–—|")


def trim_summary(t, limit=300):
    if len(t) <= limit:
        return t
    cut = t[:limit]
    m = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    if m > limit * 0.45:
        return cut[: m + 1]
    return cut[: cut.rfind(" ")].rstrip(",;:") + "…"


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        d = None
    if d is None:
        try:
            iso = re.sub(r"\.\d+", "", s).replace("Z", "+00:00")
            d = datetime.fromisoformat(iso)
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)


def find_image(el, raw_desc):
    for c in el.iter():
        tag = local(c.tag)
        if tag in ("content", "thumbnail") and c.get("url"):
            if tag == "thumbnail" or (c.get("medium") == "image") or re.search(r"\.(jpe?g|png|webp)", c.get("url"), re.I) or "image" in (c.get("type") or ""):
                return c.get("url")
        if tag == "enclosure" and "image" in (c.get("type") or "") and c.get("url"):
            return c.get("url")
    m = re.search(r'<img[^>]+src="([^"]+)"', raw_desc or "")
    return html.unescape(m.group(1)) if m else ""


def parse_feed(data):
    root = ET.fromstring(data)
    entries = [e for e in root.iter() if local(e.tag) in ("item", "entry")]
    items = []
    for e in entries:
        title = link = desc = date = content = ""
        for c in e:
            tag = local(c.tag)
            if tag == "title":
                title = c.text or ""
            elif tag == "link":
                if c.get("href") and c.get("rel", "alternate") == "alternate":
                    link = link or c.get("href")
                elif c.text:
                    link = link or c.text.strip()
            elif tag in ("description", "summary"):
                desc = c.text or desc
            elif tag == "encoded" or (tag == "content" and c.text):
                content = c.text or ""
            elif tag in ("pubDate", "published", "updated", "date") and not date:
                date = c.text or ""
        raw = desc or content
        summary = trim_summary(clean_text(raw))
        if not summary and content:
            summary = trim_summary(clean_text(content))
        title = clean_text(title)
        if not title or not link.startswith("http"):
            continue
        if summary.lower().startswith(title.lower()[:40]) and len(summary) <= len(title) + 5:
            summary = ""
        d = parse_date(date)
        items.append({
            "title": title,
            "link": link,
            "summary": summary,
            "date": d.isoformat() if d else "",
            "image": re.sub(r"/ace/standard/\d+/", "/ace/standard/800/", find_image(e, desc + content)),
        })
    return items


def load_outlet(section, outlet, cache):
    name, feed, home = outlet[0], outlet[1], outlet[2]
    use_filter = outlet[3] if len(outlet) > 3 else True
    key = f"{section['key']}::{name}"
    status = "live"
    try:
        items = parse_feed(fetch(feed))
        cache[key] = items
    except Exception as e:  # fall back to last good copy
        print(f"  ! {name}: {type(e).__name__} {e}", file=sys.stderr)
        items = cache.get(key, [])
        status = "cached" if items else "down"

    now = datetime.now(timezone.utc)
    fresh = []
    for it in items:
        if it["date"]:
            if now - datetime.fromisoformat(it["date"]) > timedelta(hours=MAX_AGE_HOURS):
                continue
        if section.get("filter") is not None and use_filter:
            if not section["filter"].search(it["title"] + " " + it["summary"]):
                continue
        fresh.append(it)
    fresh.sort(key=lambda i: i["date"] or "", reverse=True)
    seen, out = set(), []
    for it in fresh:
        k = it["title"].lower()
        if k not in seen:
            seen.add(k)
            out.append(it)
    return {"name": name, "home": home, "status": status, "items": out[:PER_OUTLET]}


OG_RE = re.compile(
    r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)(?::src)?["\'][^>]*content=["\']([^"\']+)'
    r'|<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)["\']', re.I)


def page_image(url):
    """The photo an article page shares on social media (its og:image)."""
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36",
        "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=10) as r:
        head = r.read(400_000).decode("utf-8", "ignore")
    m = OG_RE.search(head)
    img = html.unescape(m.group(1) or m.group(2)) if m else ""
    if re.search(r"default|logo|placeholder|fallback", img, re.I):
        return ""
    return img if img.startswith("http") else ""


def fill_images(outlets, cache):
    """Look up a photo for every shown story whose feed didn't include one."""
    known = cache.get("_og", {})
    todo = [it for o in outlets for it in o["items"] if not it["image"]]
    missing = [it["link"] for it in todo if it["link"] not in known]

    def get(link):
        try:
            return link, page_image(link)
        except Exception:
            return link, ""
    with ThreadPoolExecutor(12) as ex:
        for link, img in ex.map(get, missing):
            known[link] = img
    for it in todo:
        it["image"] = known.get(it["link"], "")
    shown = {it["link"] for o in outlets for it in o["items"]}
    cache["_og"] = {k: v for k, v in known.items() if k in shown}
    print(f"  photos: looked up {len(missing)}, {sum(1 for it in todo if it['image'])}/{len(todo)} found")


# ---------------------------------------------------------------- analysis ----

WORD_RE = re.compile(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'’.\-]*[A-Za-zÀ-ÿ]|[A-Z]{2,}")


FOCUS_SKIP = {"us", "uk", "show", "download", "episode", "podcast", "newsletter", "donald", "news", "sport", "sports"}


def norm(w):
    w2 = re.sub(r"['’]s$", "", w).strip(".-'’")
    if re.fullmatch(r"(?:[A-Za-z]\.){2,}[A-Za-z]?\.?", w2):  # F.B.I. -> FBI
        w2 = w2.replace(".", "").upper()
    low = w2.lower()
    if low.endswith("ies") and len(low) > 5:
        low = low[:-3] + "y"
    elif low.endswith(("sses", "shes", "ches")):
        low = low[:-2]
    elif low.endswith("s") and len(low) > 4 and not low.endswith(("ss", "us", "is")):
        low = low[:-1]
    return w2, low


def tokens(text, stop):
    """Return (unigrams, bigrams) of meaningful words; bigrams join neighbours like 'abu dhabi'."""
    uni, bi, prev = [], [], None
    for m in WORD_RE.finditer(text):
        w2, low = norm(m.group())
        keep = not ((len(low) < 3 and not w2.isupper()) or low in STOP or low in stop
                    or low.isdigit() or w2.lower() in STOP)
        if keep:
            uni.append(low)
            if prev is not None and prev[1] == m.start() - 1:
                bi.append(prev[0] + " " + low)
            prev = (low, m.end())
        else:
            prev = None
    return uni, bi


def title_case(t):
    words = [w for w in re.findall(r"[A-Za-z][\w'’]*", t) if len(w) > 3]
    return bool(words) and sum(w[0].isupper() for w in words) / len(words) > 0.6


def learn_case(texts, case_map, proper):
    """Learn display spelling + whether a word is a name, from sentence-case text only."""
    for t in texts:
        for sent in re.split(r"(?<=[.!?:])\s+|\s[-–—|]\s", t):
            for k, m in enumerate(WORD_RE.finditer(sent)):
                w2, low = norm(m.group())
                if w2[:1].isupper():
                    case_map[low][w2] += 1
                    if k > 0:
                        proper[low] += 1
                elif k > 0:
                    proper[low] -= 2


def analyse(section, outlets):
    from collections import defaultdict
    import math
    case_map, proper = defaultdict(Counter), Counter()
    stop = section["stop"]
    texts = []
    for o in outlets:
        for it in o["items"]:
            texts.append(it["summary"])
            if not title_case(it["title"]):
                texts.append(it["title"])
    learn_case(texts, case_map, proper)

    pool = []
    for oi, o in enumerate(outlets):
        for it in o["items"]:
            tu, tb = tokens(it["title"], stop)
            su, sb = tokens(it["summary"][:240], stop)
            pool.append({"o": oi, "it": it, "tt": set(tu), "tb": set(tb),
                         "all": set(tu) | set(su), "ab": set(tb) | set(sb)})
    n = len(pool)
    df = Counter(t for p in pool for t in p["all"])
    # names count more than ordinary words; words in a third of all stories count less
    weight = lambda t: (1.0 if proper[t] > 0 else 0.6) * (0.5 if df[t] / max(n, 1) > 0.3 else 1.0)

    def shared(a_uni, b_uni, a_bi, b_bi):
        common = a_uni & b_uni
        score = sum(weight(t) for t in common)
        done = set()
        for bg in a_bi & b_bi:  # a shared two-word name ('Abu Dhabi') counts once, not twice
            x, y = bg.split(" ", 1)
            if x in common and y in common and proper[x] > 0 and proper[y] > 0 and not ({x, y} & done):
                score -= min(weight(x), weight(y))
                done.update((x, y))
        return score

    def link(a, b):
        if a["o"] == b["o"]:
            return 0
        s_t = shared(a["tt"], b["tt"], a["tb"], b["tb"])
        s_a = shared(a["all"], b["all"], a["ab"], b["ab"])
        if s_t >= 2 or (s_t >= 1 and s_a >= 3.5) or s_a >= 5:
            return s_t * 2 + s_a
        return 0

    scores = [[link(pool[i], pool[j]) if i != j else 0 for j in range(n)] for i in range(n)]
    used, threads = set(), []
    while len(threads) < 6:
        best, best_members, best_score = None, None, 0
        for i in range(n):
            if i in used:
                continue
            per_outlet = {}
            for j in range(n):
                if j in used or not scores[i][j]:
                    continue
                o = pool[j]["o"]
                if o not in per_outlet or scores[i][j] > scores[i][per_outlet[o]]:
                    per_outlet[o] = j
            members = [i] + list(per_outlet.values())
            sc = sum(scores[i][m] for m in members)
            if len(members) >= 2 and (best is None or (len(members), sc) > (len(best_members), best_score)):
                best, best_members, best_score = i, members, sc
        if best is None:
            break
        used.update(best_members)
        c, cb = Counter(), Counter()
        for m in best_members:
            c.update(pool[m]["tt"])
            cb.update(pool[m]["tb"])
        label = phrase_list(c, cb, case_map, proper, min_count=2, limit=3) or phrase_list(c, cb, case_map, proper, 1, 2)
        members = sorted(best_members, key=lambda m: pool[m]["o"])
        words = {w.lower() for l in label for w in l.split()}
        if any(len(words & t["_w"]) >= 2 for t in threads):
            continue  # a second, smaller cluster of a story we already show
        threads.append({
            "_w": words,
            "label": label,
            "coverage": [{"outlet": outlets[pool[m]["o"]]["name"], **pool[m]["it"]} for m in members],
        })

    for oi, o in enumerate(outlets):
        c, cb = Counter(), Counter()
        for p in pool:
            if p["o"] == oi:
                c.update(p["tt"] | {t for t in p["all"] if proper[t] > 0})
                cb.update(p["tb"] | p["ab"])
        own = {w.lower().strip(".") for w in re.split(r"[\s.]+", o["name"])}
        for t in list(c):
            if t in own or t in FOCUS_SKIP or (len(t) <= 3 and not (case_map[t] and case_map[t].most_common(1)[0][0].isupper())):
                del c[t]
        for bg in list(cb):
            if set(bg.split(" ")) & own:
                del cb[bg]
        o["focus"] = phrase_list(c, cb, case_map, proper, min_count=2, limit=3, names_only=True)
    return threads


def phrase_list(c, cb, case_map, proper, min_count, limit, names_only=False):
    """Pick the most repeated words, merging two-word names ('Aston Martin') into one phrase."""
    out, taken = [], set()
    cands = [(k, bg, True) for bg, k in cb.items() if k >= min_count] + [(k, t, False) for t, k in c.items() if k >= min_count]
    cands.sort(key=lambda x: (-(x[0] + (0.5 if all(proper[p] > 0 for p in x[1].split(" ")) else 0)), not x[2]))
    for k, tok, is_bi in cands:
        parts = tok.split(" ")
        if any(p in taken for p in parts):
            continue
        if names_only and not all(proper[p] > 0 for p in parts):
            continue
        if is_bi and not all(proper[p] > 0 for p in parts):
            continue
        out.append(" ".join(pretty(p, case_map) for p in parts))
        taken.update(parts)
        if len(out) >= limit:
            break
    return out


def pretty(tok, case_map):
    if tok in case_map and case_map[tok]:
        return case_map[tok].most_common(1)[0][0]
    return tok.capitalize()



# ------------------------------------------------------------------- main -----

def main():
    SITE.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    cache_file = DATA / "cache.json"
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    now = datetime.now().astimezone()
    built = []
    jobs = [(s, o) for s in SECTIONS for o in s["outlets"]]
    with ThreadPoolExecutor(12) as ex:
        results = list(ex.map(lambda so: load_outlet(so[0], so[1], cache), jobs))
    fill_images(results, cache)
    idx = 0
    for s in SECTIONS:
        outlets = results[idx: idx + len(s["outlets"])]
        idx += len(s["outlets"])
        threads = analyse(s, outlets)
        page = {"section": s, "outlets": outlets, "threads": threads, "built": now}
        built.append(page)
        total = sum(len(o["items"]) for o in outlets)
        print(f"{s['name']:<22} {total:3} stories, {len(threads)} shared threads")
    (SITE / "index.html").write_text(render_site(built, SECTIONS, now), encoding="utf-8")
    for s in SECTIONS:  # everything lives in index.html now
        (SITE / s["file"]).unlink(missing_ok=True)
    cache_file.write_text(json.dumps(cache))
    print(f"Built {SITE}/index.html at {now:%Y-%m-%d %H:%M}")


if __name__ == "__main__":
    main()
