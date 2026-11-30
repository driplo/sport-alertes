"""Génère les flux calendrier (.ics) dans docs/ : un global + un par sport."""
import datetime as dt
import hashlib
import json
import re
import shutil
import unicodedata

from common import ROOT, DATA, PARIS, load_events, start_dt, end_dt, title, link, links, short_broadcaster

DOCS = ROOT / "docs"

VTIMEZONE = """BEGIN:VTIMEZONE
TZID:Europe/Paris
BEGIN:DAYLIGHT
TZOFFSETFROM:+0100
TZOFFSETTO:+0200
TZNAME:CEST
DTSTART:19700329T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:+0200
TZOFFSETTO:+0100
TZNAME:CET
DTSTART:19701025T030000
RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU
END:STANDARD
END:VTIMEZONE"""


def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    """Coupe les lignes à 75 octets (RFC 5545) sans casser un caractère UTF-8."""
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        limit = 75 if not out else 74
        if len(cur) + len(b) > limit:
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def vevent(e, stamp):
    lines = ["BEGIN:VEVENT", f"UID:{e['id']}@sport-alertes", f"DTSTAMP:{stamp}"]
    s = start_dt(e)
    if s:
        lines.append(f"DTSTART;TZID=Europe/Paris:{s:%Y%m%dT%H%M%S}")
        lines.append(f"DTEND;TZID=Europe/Paris:{end_dt(e):%Y%m%dT%H%M%S}")
    else:
        d0 = dt.date.fromisoformat(e["debut"])
        d1 = dt.date.fromisoformat(e["fin"]) + dt.timedelta(days=1)
        lines.append(f"DTSTART;VALUE=DATE:{d0:%Y%m%d}")
        lines.append(f"DTEND;VALUE=DATE:{d1:%Y%m%d}")
        lines.append("TRANSP:TRANSPARENT")
    desc = [
        f"{e['sport']} · {e['discipline']} · {e['circuit']}",
        f"Épreuve : {e['epreuve']}",
        f"Diffusion : {short_broadcaster(e)} ({e['acces']})",
        f"Fiabilité : {e['fiabilite_diffuseur']}",
    ]
    if not s:
        desc.append("Horaire : non publié")
    for nom, url, note in links(e):
        desc.append(f"Regarder : {nom} {url}" + (f" ({note})" if note else ""))
    desc.append(f"Source : {e['source']}")
    lines += [
        f"SUMMARY:{esc(title(e))}",
        f"LOCATION:{esc(', '.join(x for x in (e['lieu'], e['pays']) if x))}",
        f"DESCRIPTION:{esc(chr(10).join(desc))}",
        f"CATEGORIES:{esc(e['sport'])}",
    ]
    if link(e):
        lines.append(f"URL:{link(e)}")
    if s:
        for minutes in (30, 15):
            lines += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc(title(e))}",
                      f"TRIGGER:-PT{minutes}M", "END:VALARM"]
    lines.append("END:VEVENT")
    return lines


def calendar(events, cal_name):
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//sport-alertes//FR", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", f"X-WR-CALNAME:{esc(cal_name)}", "X-WR-TIMEZONE:Europe/Paris",
             "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
    lines += VTIMEZONE.splitlines()
    for e in events:
        lines += vevent(e, stamp)
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


def update_meta():
    """docs/meta.json : date de la dernière modification réelle des épreuves.
    L'horodatage ne change que si le contenu de data/events.json change (pas à chaque reconstruction nocturne)."""
    digest = hashlib.sha256(DATA.read_bytes()).hexdigest()
    path = DOCS / "meta.json"
    try:
        old = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        old = {}
    if old.get("sha256") == digest and old.get("maj"):
        return
    maj = dt.datetime.now(PARIS).isoformat(timespec="minutes")
    path.write_text(json.dumps({"maj": maj, "sha256": digest}, indent=1) + "\n", encoding="utf-8")


def main():
    events = load_events()
    DOCS.mkdir(exist_ok=True)
    (DOCS / "calendar.ics").write_text(calendar(events, "Fond d'Écran"), encoding="utf-8", newline="")
    feeds = {"calendar.ics": len(events)}
    for sport in sorted({e["sport"] for e in events}):
        sub = [e for e in events if e["sport"] == sport]
        fn = f"calendar-{slug(sport)}.ics"
        (DOCS / fn).write_text(calendar(sub, f"Fond d'Écran · {sport}"), encoding="utf-8", newline="")
        feeds[fn] = len(sub)
    shutil.copyfile(DATA, DOCS / "events.json")
    page = (ROOT / "web" / "page.html").read_text(encoding="utf-8")
    (DOCS / "index.html").write_text(
        '<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">\n'
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<meta name="theme-color" content="#C2410C">\n'
        '<style>body{margin:0}[hidden]{display:none!important}</style>\n</head>\n<body>\n'
        + page + "\n</body>\n</html>\n", encoding="utf-8")
    (DOCS / "feeds.json").write_text(json.dumps(feeds, ensure_ascii=False, indent=1), encoding="utf-8")
    update_meta()
    for fn, n in feeds.items():
        print(f"{fn}: {n} épreuves")


if __name__ == "__main__":
    main()
