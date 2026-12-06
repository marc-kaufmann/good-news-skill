#!/usr/bin/env python3
"""Sammelt aktuelle Artikel aus den Feeds in config.yaml (nur Standardbibliothek).

Aufruf: python3 -I fetch_feeds.py [Ordner mit config.yaml und seen.json]

Ausgabe (JSON auf stdout):
  items:     Artikel der letzten max_age_days Tage, pro Quelle die top_per_source neuesten,
             ohne Links aus seen.json
  fallback:  Quellen ohne brauchbaren Feed (per WebFetch auf "home" lesen)
  failed:    Quellen, deren Feed zwar konfiguriert war, aber nicht lieferte
"""
import datetime
import email.utils
import html
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent


def read_config(text):
    """Minimaler Leser für die Teile von config.yaml, die dieses Skript braucht."""
    cfg = {"max_age_days": 7, "top_per_source": 5}
    for key in ("max_age_days", "top_per_source"):
        m = re.search(rf"(?m)^{key}:\s*(\d+)", text)
        if m:
            cfg[key] = int(m.group(1))
    sources, cur, in_sources = [], None, False
    for line in text.splitlines():
        if re.match(r"^sources:\s*$", line):
            in_sources = True
            continue
        if in_sources and re.match(r"^\S", line) and not line.startswith("#"):
            break
        if not in_sources:
            continue
        m = re.match(r"^\s*-\s+name:\s*(.+?)\s*$", line)
        if m:
            cur = {"name": m.group(1), "feed": None, "home": None}
            sources.append(cur)
            continue
        m = re.match(r"^\s+(feed|home|lang):\s*(\S+)", line)
        if m and cur is not None:
            val = m.group(2)
            cur[m.group(1)] = None if val in ("null", "~") else val
    cfg["sources"] = sources
    return cfg


def clean(s):
    s = re.sub(r"(?s)<!\[CDATA\[(.*?)\]\]>", r"\1", s)
    s = re.sub(r"<[^>]+>", " ", html.unescape(s))
    return re.sub(r"\s+", " ", s).strip()


def parse_date(s):
    if not s:
        return None
    try:
        dt = email.utils.parsedate_to_datetime(s)
    except Exception:
        try:
            dt = datetime.datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
        except Exception:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt


def tag(block, name):
    m = re.search(rf"(?s)<{name}(?:\s[^>]*)?>(.*?)</{name}>", block)
    return m.group(1) if m else ""


def parse_feed(xml):
    """Regex statt XML-Parser: toleriert kaputte Feeds (z. B. doppelte Attribute)."""
    blocks = re.findall(r"(?s)<item[\s>].*?</item>", xml) or re.findall(r"(?s)<entry[\s>].*?</entry>", xml)
    out = []
    for b in blocks:
        link = clean(tag(b, "link"))
        if not link:
            m = re.search(r'<link[^>]*href="([^"]+)"', b)
            link = html.unescape(m.group(1)) if m else ""
        link = re.sub(r"[?&]utm_[^&\s]*", "", link).rstrip("?&")
        date = tag(b, "pubDate") or tag(b, "published") or tag(b, "updated") or tag(b, "dc:date")
        out.append({
            "title": clean(tag(b, "title")),
            "url": link,
            "dt": parse_date(clean(date)),
            "teaser": clean(tag(b, "description") or tag(b, "summary"))[:300],
        })
    return out


def fetch(src):
    url = src["feed"]
    try:
        r = subprocess.run(["curl", "-sL", "-m", "20", "-A", "Mozilla/5.0", url],
                           capture_output=True, timeout=30)
        text = r.stdout.decode("utf-8", errors="replace")
    except Exception:
        return src, None
    if "<item" not in text and "<entry" not in text:
        return src, None
    items = parse_feed(text)
    return src, items or None


def main():
    cfg = read_config((base / "config.yaml").read_text(encoding="utf-8"))
    try:
        seen = {e["url"].rstrip("/") for e in json.loads((base / "seen.json").read_text())}
    except Exception:
        seen = set()
    now = datetime.datetime.now(datetime.timezone.utc)
    res = {"items": [], "fallback": [], "failed": []}
    with_feed = [s for s in cfg["sources"] if s["feed"]]
    for s in cfg["sources"]:
        if not s["feed"]:
            res["fallback"].append({"name": s["name"], "home": s["home"]})
    with ThreadPoolExecutor(8) as ex:
        for src, items in ex.map(fetch, with_feed):
            if items is None:
                res["failed"].append({"name": src["name"], "home": src["home"]})
                continue
            kept = []
            for it in items:
                if it["url"].rstrip("/") in seen:
                    continue
                if it["dt"] is not None and (now - it["dt"]).days > cfg["max_age_days"]:
                    continue
                kept.append(it)
            kept.sort(key=lambda i: i["dt"] or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc),
                      reverse=True)
            for it in kept[:cfg["top_per_source"]]:
                res["items"].append({"source": src["name"], "title": it["title"], "url": it["url"],
                                     "date": it["dt"].date().isoformat() if it["dt"] else None,
                                     "teaser": it["teaser"]})
    json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
