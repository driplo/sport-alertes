"""Outils partagés : chargement des épreuves, dates, titres, liens."""
import datetime as dt
import json
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "events.json"
PARIS = ZoneInfo("Europe/Paris")

EMOJI = {
    "Biathlon": "🎯",
    "Ski de fond": "⛷️",
    "Cyclisme": "🚴",
    "Trail": "⛰️",
    "Athlétisme": "🏃",
}
DISC_EMOJI = {"VTT": "🚵", "Cyclo-cross": "🚴", "Route": "🚴", "Cross-country": "🏃"}

# Durée estimée d'une épreuve (minutes), pour l'heure de fin dans le calendrier.
DURATION = {"Biathlon": 60, "Ski de fond": 90}

# Premier motif trouvé dans le texte du diffuseur -> lien vers le direct.
LINKS = [
    ("France TV", "https://www.france.tv/sport/"),
    ("L'Équipe", "https://www.lequipe.fr/tv/"),
    ("UTMB", "https://live.utmb.world"),
    ("WSER", "https://www.wser.org/webcast/"),
    ("Grand Raid", "https://www.grandraid-reunion.com/"),
    ("Golden Trail", "https://www.youtube.com/@goldentrailseries"),
    ("Eurovision", "https://eurovisionsport.com/"),
    ("Eurosport", "https://www.eurosport.fr/"),
    ("Sporza", "https://sporza.be/nl/categorie/wielrennen/veldrijden/"),
]


def load_events():
    return json.loads(DATA.read_text(encoding="utf-8"))


def start_dt(e):
    """Début précis (fuseau Paris) si une heure est connue, sinon None."""
    if not e.get("heure_fr"):
        return None
    h, m = (int(x) for x in e["heure_fr"].split(":"))
    d = dt.date.fromisoformat(e["debut"])
    return dt.datetime(d.year, d.month, d.day, h, m, tzinfo=PARIS)


def end_dt(e):
    s = start_dt(e)
    return s + dt.timedelta(minutes=DURATION.get(e["sport"], 120)) if s else None


def runs_on(e, day):
    return dt.date.fromisoformat(e["debut"]) <= day <= dt.date.fromisoformat(e["fin"])


def emoji(e):
    return DISC_EMOJI.get(e["discipline"], EMOJI.get(e["sport"], "🏅"))


def access_icon(e):
    a = e["acces"]
    if a.startswith("gratuit"):
        return "🆓"
    if a == "payant":
        return "💳"
    return "❔"


def gender_label(e):
    return {"H": "H", "F": "F", "Mixte": "mixte"}.get(e["genre"], "")


def name(e):
    """Nom court de l'épreuve, sans répéter le lieu."""
    ep, lieu = e["epreuve"], e["lieu"]
    g = gender_label(e)
    base = ep if lieu and lieu in ep else f"{ep} · {lieu}"
    if e["discipline"] == "Cyclo-cross" and ep == "Course élite":
        base = f"{e['circuit']} · {lieu}"
    return f"{base} ({g})" if g and f"({g})" not in base else base


def title(e):
    return f"{emoji(e)} {name(e)} — {short_broadcaster(e)} {access_icon(e)}"


def short_broadcaster(e):
    return e["diffuseur_fr"].replace(" (clair)", "")


def links(e):
    """Liens pour regarder : le champ « liens » de l'épreuve s'il existe,
    sinon ceux déduits du nom du diffuseur. Liste de (nom, url, note)."""
    if e.get("liens"):
        return [(l["nom"], l["url"], l.get("note", "")) for l in e["liens"]]
    txt, out = e["diffuseur_fr"], []
    for key, url in LINKS:
        if key in txt and all(u != url for _, u, _ in out):
            out.append((key, url, ""))
    return out


def link(e):
    """Premier lien (compatibilité)."""
    ls = links(e)
    return ls[0][1] if ls else ""


def is_confirmed(e):
    return e["fiabilite_diffuseur"].startswith("confirmé")
