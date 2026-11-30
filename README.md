# Fond d'Écran

*Le programme télé des sports d'endurance : le « fond » du ski de fond et des courses de fond, sur ton écran.*

Calendrier des épreuves de biathlon, ski de fond, cyclisme (route, cyclo-cross, VTT), trail et athlétisme,
avec le diffuseur en France, et des alertes Telegram sur téléphone, Mac et PC.

- **Agenda** : flux `.ics` auxquels tu t'abonnes dans Google Agenda (un global + un par sport).
- **Alertes** : bot Telegram — récap à 7 h, rappels 30 min et 15 min avant chaque épreuve qui a une heure,
  et chaque lundi la liste des diffuseurs encore « à confirmer » pour la semaine.
- **Page web** : `docs/index.html`, programme filtrable par sport, publié par GitHub Pages.

Tout tourne gratuitement sur GitHub Actions ; ton ordinateur n'a pas besoin d'être allumé.

## Contenu

| Dossier | Rôle |
|---|---|
| `data/events.json` | **La source** : les épreuves. C'est le seul fichier à modifier. `events.csv` est la même liste pour Excel (non relu par les scripts). |
| `scripts/build_ics.py` | Génère `docs/` : les `.ics`, la page et une copie des données. |
| `scripts/notify.py` | Envoie les alertes Telegram. Sans jeton, affiche les messages (mode test). |
| `state/sent.json` | Mémoire des alertes déjà envoyées (mis à jour automatiquement). |
| `web/page.html` | Source de la page web. |
| `.github/workflows/` | `alertes.yml` tourne en continu (boucle de 5 h 30 qui vérifie toutes les 2 min et se relance seule), `calendrier.yml` à chaque modification des données et chaque nuit. |

## Mise en route (une seule fois, ~15 min)

### 1. Créer le bot Telegram
1. Dans Telegram, ouvre **@BotFather**, envoie `/newbot`, choisis un nom. Il te donne un **jeton** : garde-le pour toi.
2. Ouvre une conversation avec ton nouveau bot et envoie-lui « bonjour ».
3. Dans un navigateur, ouvre `https://api.telegram.org/bot<TON_JETON>/getUpdates` et repère `"chat":{"id": 123456789…` : c'est ton **chat id**.

### 2. Mettre le projet sur GitHub
1. Crée un dépôt **public** nommé `sport-alertes` (public = GitHub Pages gratuit ; le dépôt ne contient rien de personnel).
2. Envoie ce dossier dedans :
   ```bash
   git init && git add . && git commit -m "Fond d'Écran" && git branch -M main
   git remote add origin https://github.com/driplo/sport-alertes.git && git push -u origin main
   ```
3. **Settings → Secrets and variables → Actions → New repository secret** : ajoute `TELEGRAM_BOT_TOKEN` (le jeton) et `TELEGRAM_CHAT_ID` (le chat id). Le jeton ne va jamais dans le code.
4. **Settings → Pages** : *Deploy from a branch*, branche `main`, dossier `/docs`.
5. Onglet **Actions** : lance une fois *Alertes Telegram* à la main (*Run workflow*) pour vérifier.

### 3. S'abonner au calendrier
- Google Agenda sur le web → « Autres agendas » **+** → « À partir de l'URL » →
  `https://driplo.github.io/sport-alertes/calendar.ics`
  (ou un flux par sport : `calendar-biathlon.ics`, `calendar-ski-de-fond.ics`, `calendar-cyclisme.ics`, `calendar-trail.ics`, `calendar-athletisme.ics`).
- Il apparaît ensuite sur Android, et sur Mac/PC si ton compte Google est ajouté à Calendrier ou Outlook.
- Google rafraîchit les flux abonnés toutes les 12 à 24 h : les alertes fiables, ce sont celles de Telegram.
- Installe Telegram sur le téléphone, le Mac et le PC pour recevoir les alertes partout.

## Au quotidien

- **Corriger un diffuseur** : dans `data/events.json`, change `diffuseur_fr` et passe `fiabilite_diffuseur` à `"confirmé"`.
  Le calendrier se régénère tout seul après le commit (on peut éditer directement sur github.com).
- **Ajouter une heure** : renseigne `heure_fr` (`"14:15"`, heure de Paris). L'épreuve reçoit alors ses rappels 30/15 min.
- **Tester en local** :
  ```bash
  python3 scripts/build_ics.py
  python3 scripts/notify.py --now 2026-12-04T10:55 --state /tmp/test.json
  ```

## Limites connues

- Seules les épreuves avec une heure (biathlon, Mondiaux de Falun) ont des rappels 30/15 min ;
  les autres apparaissent dans le récap du matin.
- 26 diffuseurs sont « à confirmer » et la plupart des autres sont « probables » (déduits des contrats de droits).
- Pas encore publiés au 29/11/2026 : Golden Trail Series 2027, date de la Vuelta Femenina, finale de la Diamond League,
  Mondiaux de cross 2027.
- GitHub peut retarder une tâche planifiée de quelques minutes ; les fenêtres de rappel en tiennent compte.
