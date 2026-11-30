# Fond d'Écran (ex-Grille Endurance) — contexte pour Claude

Calendrier des épreuves d'endurance diffusées en France + alertes Telegram. Répondre en français.

## Réglages voulus par l'utilisateur
- Sports : biathlon, ski de fond (+ courses mythiques : Marcialonga, König-Ludwig-Lauf, Transjurassienne, Jizerská 50, Vasaloppet, Engadin, Birkebeiner ; + événements show : Biathlon auf Schalke, Blink Festival, Martin Fourcade Nordic Festival s'il revient), cyclisme (route, cyclo-cross **tous circuits** : Coupe du monde, Superprestige, X²O, HG Cross ex-Exact Cross, championnats, Coupe de France ; VTT **cross-country uniquement** : XCO/XCC, pas de descente ni d'enduro), trail (grosses épreuves), athlétisme (Diamond League, championnats).
- Toutes les épreuves (gratuites et payantes), hommes et femmes.
- Appareils : Android, MacBook Pro, PC Windows → vue dans Google Agenda (flux .ics), alertes via bot Telegram.
- Alertes : récap à 7 h, rappels 30 min et 15 min avant, récap de la mise à jour hebdomadaire le lundi à 9 h.
- L'utilisateur valide chaque étape : proposer avant de faire des changements importants.

## Fonctionnement
- `data/events.json` est la **seule source** (champs français : sport, discipline, circuit, debut, fin, heure_fr en heure de Paris, lieu, pays, genre, epreuve, diffuseur_fr, acces, fiabilite_diffuseur ∈ confirmé / probable… / à confirmer, source, liens = liste facultative de {nom, url, pays ISO2, type tv/stream/suivi, note} vérifiés pour les diffusions étrangères ou en stream ; sans liens, les liens sont déduits du nom du diffuseur via LINKS dans scripts/common.py et web/page.html). `events.csv` = export pour tableur (séparateur ;, CRLF, liens « nom <url> | … »), non lu par les scripts : le régénérer à chaque modification du JSON.
- `scripts/build_ics.py` → `docs/` (calendar.ics + un flux par sport, index.html enveloppant `web/page.html`, copie de events.json). Python stdlib uniquement.
- `scripts/notify.py` → Telegram ; état anti-doublon dans `state/sent.json`. Test local : `python3 scripts/notify.py --now 2026-12-04T10:55 --state /tmp/t.json`.
- Workflows : `alertes.yml` (boucle de 5 h 30 qui vérifie toutes les 2 min puis se relance elle-même par workflow_dispatch, car GitHub lance très mal les tâches planifiées rapprochées ; cron horaire en simple filet de sécurité ; test : `gh workflow run alertes.yml -f minutes=3`, secrets `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` ; sans secrets → avertissement, rien marqué envoyé), `calendrier.yml` (sur modif des données/scripts + chaque nuit, commit de `docs/`). Les deux committent : toujours `git pull --rebase` avant de pousser.
- Site : https://driplo.github.io/sport-alertes/ (GitHub Pages, branche main, dossier /docs).

## Routine cloud hebdomadaire
- « Fond d'Écran – mise à jour hebdo des épreuves » (https://claude.ai/code/routines/trig_01C62zDr2WG5HjTrmM31LQWL) : chaque lundi 04:00 UTC (5 h l'hiver, 6 h l'été à Paris), environnement cloud « Fond d'Écran » (accès réseau complet), Opus 5.5, consigne avec liste de contrôle par épreuve (/tmp/controle.md). Revérifie J à J+21 (horaires, diffuseurs, liens), ajoute les dates des « Manquants » publiées, régénère docs/ et le CSV, met à jour la section État, et **pousse directement sur main** (choix de l'utilisateur). Elle écrit aussi `data/derniere-maj.json` ({date, modifications, ajouts, incertains}) ; `notify.py` l'envoie une fois sur Telegram le lundi à 9 h (UPDATE_HOUR) si le fichier date d'hier ou d'aujourd'hui. Pour la modifier : demander à Claude (outil RemoteTrigger) ; pour la supprimer : claude.ai/code/routines.

## État au 30/11/2026
- Mise à jour hebdo du 30/11 (2 passages : le 1er sans lecture de pages, le 2e complet avec WebFetch) : Hochfilzen et Trondheim diffuseurs confirmés (tvsports.fr) ; Davos corrigé selon la FIS (event 63004 : sprints F/H à la même heure, mass start H 11:00 / F 14:00) ; Ruddervoorde et Euro de cross Belgrade séparés F/H avec heures officielles ; Anvers/Coxyde heures confirmées (site Coupe du monde ; Glasgow et manches de janvier encore d'après cyclocross24) ; Vuelta 2027 finit le 26/09. Ajout Vuelta Femenina 3-10/10/2027. Incertains : horaires Glasgow (site officiel ambigu vs Sporza/Velora 13:00/14:30), heures de Mol (Sporza seul 13:45/15:00), Burgos Féminas (6-9 ou 10/05 ?), TV du Grand-Bornand pas encore publiée.
- 276 lignes d'épreuves de fin nov. 2026 à oct. 2027. 21 diffuseurs confirmés, 229 probables (déduits des contrats : L'Équipe biathlon jusqu'en 2030, France TV–ASO 2026-2030, L'Équipe Diamond League jusqu'en 2028), 26 à confirmer (surtout cyclo-cross).
- Heures connues pour le biathlon, le ski de fond de Trondheim au Tour de Ski (Trondheim et Davos confirmés FIS ; Tour de Ski d'après etusuora, à revérifier ; courses séparées F/H, sprints = heure des qualifs), les Mondiaux de Falun et les 10 manches de Coupe du monde de cyclo-cross de déc.–janv. (séparées en élite femmes 13:40 / élite hommes 15:10, relevées sur cyclocross24 le 30/11, à revérifier) → les autres épreuves n'ont que le récap du matin.
- Diffuseurs : « Max » retiré partout à la demande de l'utilisateur (Max = Eurosport), on écrit seulement « Eurosport ».
- Manquants (non publiés) : Blink Festival 2027 (Sandnes, d'habitude début août), retour du Martin Fourcade Nordic Festival (visé 2027 ou 2028), Golden Trail Series 2027, Mondiaux de cross 2027 (pas d'édition 2027 confirmée). (Issoire : manches 3-4 déjà courues les 21-22/11/2026.)
- Secrets Telegram : en cours d'ajout par l'utilisateur ; ensuite lancer `alertes.yml` à la main pour vérifier la réception.

## Pistes suivantes
- Automatiser la vérification des diffuseurs (tvsports.fr, tv-programme.com) au lieu de la liste du lundi.
- Ajouter les heures de départ (cyclo-cross, ski de fond, route) quand elles sont publiées.
- Compléter les calendriers manquants ci-dessus.
