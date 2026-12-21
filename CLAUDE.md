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

## État au 21/12/2026
- Mise à jour hebdo du 21/12 (48 épreuves + 4 manquants + 5 incertains contrôlés ; FIS, IBU, UCI, organisateurs, tvsports.fr) : Hofstade, Loenhout, Namur → Eurosport 1 confirmé ; Gavere → L'Équipe (clair) + Eurosport 1 ; Ruhpolding sprint H 12:00 → 14:30 (IBU) ; Val di Fiemme sprint H → 12:30/15:00 (FIS) ; horaires Oberstdorf/Val di Fiemme confirmés FIS ; Blink Festival 2027 ajouté (04-07/08). Incertains : Les Rousses 10:25/13:20 (base FIS) contre 10:15/13:15 (PDF du 15/12), Quelneuc élites dimanche 10/01 14:25/15:50 (cyclo-cross.fr, FFC injoignable), Bilzen élites le 10/01 (VRT), diffuseurs après le 27/12 non publiés.
- Précédente (14/12) : Mol (Eurosport 2), Anvers et Coxyde (Eurosport 2) diffuseurs confirmés ; Baal (13:45/15:00) et Gullegem séparés F/H avec horaires des organisateurs ; Biathlon auf Schalke 18:15 ; horaires Tour de Ski Les Rousses, Pokljuka et CdM cyclo-cross (Zonhoven inclus) confirmés ; Burgos Féminas 2027 → 6-10/05 (UCI).
- 286 lignes d'épreuves de fin nov. 2026 à oct. 2027. 54 diffuseurs confirmés, 214 probables (déduits des contrats : Eurosport pour le cyclo-cross, L'Équipe biathlon jusqu'en 2030, France TV–ASO 2026-2030, L'Équipe Diamond League jusqu'en 2028), 18 à confirmer.
- Heures connues pour le biathlon, le ski de fond de Trondheim au Tour de Ski (Trondheim et Davos confirmés FIS ; Les Rousses confirmé par le programme FIS ; courses séparées F/H, sprints = heure des qualifs), les Mondiaux de Falun et les manches de Coupe du monde de cyclo-cross de déc.–janv. (élite femmes 13:40 / élite hommes 15:10, confirmés par l'UCI jusqu'à Zonhoven) et les cross belges de décembre-janvier (Mol, Hofstade, Loenhout, Zolder, Diegem, Baal, Gullegem : horaires des organisateurs), Biathlon auf Schalke → les autres épreuves n'ont que le récap du matin.
- Cyclo-cross : le diffuseur par défaut est Eurosport (= HBO Max) pour tous les circuits (CdM, Superprestige, X²O, HG Cross), fiabilité « probable » tant que le programme TV n'est pas relevé ; cas particuliers : championnats de France (France TV + Eurosport), Mondiaux (France TV / L'Équipe + Eurosport), Coupe de France (France TV), manches avec L'Équipe en clair relevées au programme (ex. Gavere), championnat de Belgique (Sporza).
- Diffuseurs : « Max » retiré partout à la demande de l'utilisateur (Max = Eurosport), on écrit seulement « Eurosport ».
- Manquants (non publiés) : retour du Martin Fourcade Nordic Festival (visé 2027 ou 2028), Golden Trail Series 2027, Mondiaux de cross 2027 (World Athletics : pas d'édition 2027 ; candidatures ouvertes seulement pour 2029). (Issoire : manches 3-4 déjà courues les 21-22/11/2026.)
- Telegram configuré et testé le 29/11/2026 (réception sur Android). Calendrier Google : abonnement fait par l'utilisateur.

## Pistes suivantes
- Automatiser la vérification des diffuseurs (tvsports.fr, tv-programme.com) au lieu de la liste du lundi.
- Ajouter les heures de départ (cyclo-cross, ski de fond, route) quand elles sont publiées.
- Compléter les calendriers manquants ci-dessus.
