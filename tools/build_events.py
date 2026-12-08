"""Builds events.js for the Sportland office screen.

Input: a JSON file with rows from the Notion "Ürituskalender" query
(fields: Event, s, e, Location, sport). Only name, dates, location and
sport are written out. No costs, sales, partnership, status or links.
Usage: python3 tools/build_events.py rows.json events.js
"""
import json, sys, datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Tallinn")
SPORT = {"Football": "Football", "Gala/Celebrating": "Gala", "XC SKIING": "Skiing", "Skiing": "Skiing",
         "SNOWBOARDING": "Skiing", "Running": "Running", "XC Cycling": "Cycling", "Cycling": "Cycling",
         "Road cycling": "Cycling", "Triathlon": "Triathlon", "Motorsport": "Motorsport", "Moto": "Motorsport",
         "Discgolf": "Discgolf", "SWIMMING": "Swimming", "Tennis": "Tennis", "Chess": "Chess",
         "Athletics": "Athletics", "Sailing": "Sailing"}
MAXLEN = 120


def as_list(v):
    if not v:
        return []
    if isinstance(v, list):
        return v
    try:
        return json.loads(v)
    except ValueError:
        return []


def local_date(v):
    """Notion date or datetime (UTC 'Z') -> YYYY-MM-DD in Tallinn time."""
    if not v:
        return None
    v = v.strip()
    if len(v) == 10:
        datetime.date.fromisoformat(v)
        return v
    dt = datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))
    return dt.astimezone(TZ).date().isoformat()


def loc(lst):
    lst = ["Kõrvemaa" if x.startswith("Sportland Kõrvemaa") else ("Harjumaa" if x == "harjumaa" else x) for x in lst]
    if not lst:
        return ""
    if lst[0] == "Eesti" and len(lst) > 1:
        return "Üle Eesti"
    return ", ".join(lst[:2])


def clean(s):
    s = "".join(c for c in str(s) if c.isprintable()).strip()
    return s[:MAXLEN]


def main(src, out):
    rows = json.load(open(src, encoding="utf-8"))
    ev = []
    for r in rows:
        name = clean(r.get("Event") or "")
        s = local_date(r.get("s"))
        if not name or not s:
            continue
        e = local_date(r.get("e")) or s
        sport = next((SPORT[x] for x in as_list(r.get("sport")) if x in SPORT), "")
        ev.append({"n": name, "s": s, "e": e, "l": clean(loc(as_list(r.get("Location")))), "t": sport,
                   "o": 1 if name.lower().startswith("sportland") else 0})
    ev.sort(key=lambda x: x["s"])
    stamp = datetime.datetime.now(TZ).strftime("%Y-%m-%dT%H:%M")
    # ensure_ascii + escaping "<" keeps the file plain ASCII and safe to load as a script
    data = json.dumps({"updated": stamp, "events": ev}, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    with open(out, "w", encoding="ascii") as f:
        f.write("window.SPORTLAND_EVENTS=" + data + ";\n")
    print(len(ev), "events ->", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
