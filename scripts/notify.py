"""Envoie les alertes Telegram : récap du matin, rappels à 30 et 15 min, contrôle du lundi.

Lancé toutes les 10 minutes par GitHub Actions. Mémorise ce qui a déjà été envoyé
dans state/sent.json pour ne jamais envoyer deux fois la même alerte.

Variables d'environnement :
  TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID  (sans elles : mode test, messages affichés)
  RECAP_HOUR  heure du récap du matin, défaut 7
  UPDATE_HOUR heure du récap de la mise à jour hebdomadaire (lundi), défaut 9
Option : --now 2026-12-04T11:00  pour simuler une heure (fuseau Paris).
"""
import argparse
import datetime as dt
import html
import json
import os
import urllib.parse
import urllib.request

from common import (ROOT, PARIS, load_events, start_dt, runs_on, emoji, name,
                    short_broadcaster, access_icon, links, is_confirmed)

STATE = ROOT / "state" / "sent.json"
UPDATE_FILE = ROOT / "data" / "derniere-maj.json"
HISTORY_URL = "https://github.com/driplo/sport-alertes/commits/main/data/events.json"
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def fr_day(d):
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]}"


def h(s):
    return html.escape(s, quote=False)


def line(e, with_time=True):
    s = start_dt(e)
    t = f"<b>{s:%H:%M}</b> " if (s and with_time) else ""
    tv = f"{h(short_broadcaster(e))} {access_icon(e)}"
    if not is_confirmed(e):
        tv += " <i>(à confirmer)</i>" if e["fiabilite_diffuseur"].startswith("à confirmer") else " <i>(probable)</i>"
    return f"{t}{emoji(e)} {h(name(e))}\n      📺 {tv}"


def recap(events, today):
    todays = [e for e in events if runs_on(e, today)]
    if not todays:
        return None
    timed = sorted((e for e in todays if start_dt(e)), key=start_dt)
    allday = [e for e in todays if not start_dt(e)]
    parts = [f"☀️ <b>Au programme ce {fr_day(today)}</b> — {len(todays)} épreuve(s)"]
    if timed:
        parts.append("\n".join(line(e) for e in timed))
    if allday:
        parts.append("<b>Sans horaire publié</b>\n" + "\n".join(line(e, False) for e in allday))
    return "\n\n".join(parts)


def reminder(e, minutes):
    msg = f"⏰ <b>Dans {minutes} min</b> ({start_dt(e):%H:%M})\n{emoji(e)} {h(name(e))}\n📺 {h(short_broadcaster(e))} {access_icon(e)}"
    for nom, url, note in links(e):
        msg += f"\n▶️ {h(nom)} : {url}" + (f" <i>({h(note)})</i>" if note else "")
    return msg


def weekly_check(events, today):
    end = today + dt.timedelta(days=7)
    todo = [e for e in events
            if e["fiabilite_diffuseur"].startswith("à confirmer")
            and today <= dt.date.fromisoformat(e["debut"]) <= end]
    if not todo:
        return None
    rows = "\n".join(f"• {fr_day(dt.date.fromisoformat(e['debut']))} : {h(name(e))} — {h(short_broadcaster(e))}" for e in todo)
    return (f"🔎 <b>Diffuseurs à vérifier cette semaine</b> ({len(todo)})\n{rows}\n\n"
            "Corrige-les dans data/events.json (champ diffuseur_fr + fiabilite_diffuseur).")


def update_digest(today, path=UPDATE_FILE):
    """Récap de la mise à jour hebdomadaire (écrite par la routine cloud dans data/derniere-maj.json).
    None si le fichier est absent, trop ancien (pas d'hier ni d'aujourd'hui) ou vide."""
    try:
        maj = json.loads(path.read_text(encoding="utf-8"))
        d = dt.date.fromisoformat(maj["date"])
    except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError):
        return None
    if not (today - dt.timedelta(days=1) <= d <= today):
        return None
    parts = [f"🛠️ <b>Mise à jour de la semaine</b> ({fr_day(d)})"]
    for field, label in (("modifications", "✏️ Modifié"), ("ajouts", "➕ Ajouté"), ("incertains", "❓ Laissé en suspens")):
        items = [x for x in maj.get(field, []) if x]
        if items:
            rows = "\n".join(f"• {h(x)}" for x in items[:25])
            if len(items) > 25:
                rows += f"\n• … et {len(items) - 25} autre(s)"
            parts.append(f"<b>{label}</b> ({len(items)})\n{rows}")
    if len(parts) == 1:
        return None
    parts.append(f"🔗 Détail des changements : {HISTORY_URL}")
    return "\n\n".join(parts)


def send(text):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("---- [test, pas d'envoi] ----\n" + text + "\n")
        return True
    for i in range(0, len(text), 4000):
        data = urllib.parse.urlencode({"chat_id": chat, "text": text[i:i + 4000], "parse_mode": "HTML",
                                       "disable_web_page_preview": "true"}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=data)
        with urllib.request.urlopen(req, timeout=20) as r:
            if r.status != 200:
                return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", help="heure simulée, ex. 2026-12-04T11:00")
    ap.add_argument("--state", default=str(STATE))
    args = ap.parse_args()
    if os.environ.get("GITHUB_ACTIONS") and not (os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID")):
        print("::warning::Secrets TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID absents : aucune alerte envoyée.")
        return
    now = dt.datetime.fromisoformat(args.now).replace(tzinfo=PARIS) if args.now else dt.datetime.now(PARIS)
    today = now.date()
    recap_hour = int(os.environ.get("RECAP_HOUR", "7"))

    try:
        sent = set(json.load(open(args.state, encoding="utf-8"))["sent"])
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        sent = set()
    before = set(sent)
    events = load_events()

    def emit(key, text):
        if key not in sent and text and send(text):
            sent.add(key)

    if now.hour >= recap_hour:
        key = f"recap:{today}"
        if key not in sent:
            msg = recap(events, today)
            if msg:
                emit(key, msg)
            else:
                sent.add(key)
        if today.weekday() == 0:
            key = f"check:{today}"
            msg = weekly_check(events, today)
            emit(key, msg) if msg else sent.add(key)

    # Lundi à 9 h : récap de la mise à jour hebdomadaire. Tant que le fichier n'est pas
    # à jour (routine en retard), on ne marque rien : on réessaie au passage suivant.
    if today.weekday() == 0 and now.hour >= int(os.environ.get("UPDATE_HOUR", "9")):
        key = f"maj:{today}"
        if key not in sent:
            msg = update_digest(today)
            if msg:
                emit(key, msg)

    for e in events:
        s = start_dt(e)
        if not s:
            continue
        mins = (s - now).total_seconds() / 60
        k30, k15 = f"{e['id']}:30", f"{e['id']}:15"
        if 15 < mins <= 35:
            emit(k30, reminder(e, round(mins)))
        elif 0 < mins <= 15:
            sent.add(k30)  # trop tard pour le rappel à 30 min
            emit(k15, reminder(e, max(1, round(mins))))

    # On oublie les clés de plus de 7 jours pour garder un petit fichier.
    cutoff = (today - dt.timedelta(days=7)).isoformat()
    ids_old = {e["id"] for e in events if e["fin"] < cutoff}
    sent = {k for k in sent if not (k.split(":")[0] in ids_old or
                                    (k.split(":")[0] in ("recap", "check", "maj") and k.split(":", 1)[1] < cutoff))}

    if sent != before:
        with open(args.state, "w", encoding="utf-8") as f:
            json.dump({"sent": sorted(sent)}, f, ensure_ascii=False, indent=1)
        print(f"État mis à jour ({len(sent)} clés).")
    else:
        print("Rien à envoyer.")


if __name__ == "__main__":
    main()
