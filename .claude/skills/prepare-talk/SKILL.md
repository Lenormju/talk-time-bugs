---
name: prepare-talk
description: Préparer le talk « Le temps c'est de l'argent… » pour une occurrence précise (date + événement cible) — audite puis corrige tout ce qui dépend de la date du jour, de l'actualité et de l'événement (sponsors, logo, QR codes, feedback, durée). À utiliser quand l'utilisateur prépare un talk, dit « le talk c'est demain/aujourd'hui », donne un nouvel événement, ou demande « est-ce que tout est prêt ? ».
---

# Préparer une occurrence du talk

Remplace l'ancienne `CHECKLIST_AVANT_UN_TALK.md`. Mode : **auditer puis corriger**. Contenu et messages en **français**.

## 0. Entrées (les demander si absentes, une seule fois)

Utiliser `AskUserQuestion` pour ce qui manque :

- **Date du talk** (par défaut : la date du jour, `date`).
- **Événement** : nom, ville (→ coordonnées GPS pour le soleil), durée du créneau.
- **Sponsors** de l'événement (logos, paliers) et **logo** de l'événement.
- **Feedback** : outil (OpenFeedback, Roti.express, sli.do…) et son URL pour ce talk.
- **URL GitHub** des slides (par défaut `https://github.com/Lenormju/talk-time-bugs`).

Dire ensuite en une phrase ce qui sera fait, et le faire. Si la date n'est pas le jour même, signaler ce qui ne peut être vérifié qu'à la veille (données du soleil, tzdata, cartes DST).

## 1. Modalités de l'événement

| Où | Quoi | Comment |
|---|---|---|
| `slidev/slides.md` (slide 2) | Slide de remerciements aux sponsors (titre, paliers, logos dans `slidev/images/<événement>/`) | Reprendre la structure `.tiers`/`.tier` existante ; adapter titre, paliers et logos. Les anciennes versions sont dans les tags `v…` (ex. `v2.0-bdxio-2026`). |
| `slidev/global-bottom.vue` | Logo de l'événement, `<img src="./images/…">` en bas à droite (affiché sur toutes les slides) | Changer le `src`. |
| `slidev/pages/19-outro.md` « Questions et slides » | Lien feedback + `qr-code-feedback-<événement>.png`, lien GitHub + `qr-code-github-<événement>.png` | Nouveaux QR par événement, au logo de l'événement ; garder le même motif de nom de fichier. Le lien texte et le QR doivent pointer vers la même URL. |
| `slidev/slides.md` headmatter | `duration:` | Aligner sur le créneau. Penser aux slides marquées « skip » : à la durée réelle, décider lesquelles couper. |

**Vérifier les QR par décodage**, pas à l'œil :
```bash
cd slidev && uv run --with opencv-python-headless python -c "
import cv2
for f in ['qr-code-feedback-X','qr-code-github-X']:
    im=cv2.copyMakeBorder(cv2.imread(f'images/{f}.png'),60,60,60,60,cv2.BORDER_CONSTANT,value=(255,255,255))
    print(f, cv2.QRCodeDetector().detectAndDecode(im)[0])"
```
Un QR avec logo au centre peut ne pas se décoder : le dire, et demander un scan au téléphone. Générer un QR n'est pas faisable proprement ici : si absent, le demander à l'utilisateur.

## 2. Contenu qui dépend de la date du jour

| Où | Quoi | Comment |
|---|---|---|
| `slidev/composables/sunData.ts` (période `today`) | Lever/coucher du jour + libellé « Aujourd'hui (date) » ; alimente « Pourquoi s'infliger ça ? », « Avez-vous remarqué ? », `WorkAndSchoolSchedule.vue` | `https://api.sunrise-sunset.org/json?lat=…&lng=…&date=AAAA-MM-JJ&formatted=0&tzid=Europe/Paris`. Convertir en décimal, **+1 h en hiver** (référentiel UTC+2, cf. commentaire du fichier). Si la ville change : mettre à jour aussi les solstices et le commentaire. |
| `slidev/pages/03-days-and-years.md` « Oui, mais ... » | « aujourd'hui le … : lever → coucher » et midi solaire | Mêmes données, heure légale du jour ; midi solaire = (lever+coucher)/2. |
| `slidev/pages/03-days-and-years.md` « Le soleil, c'est compliqué » | `date.today()  # <date>` et le code : doit **échouer le jour même** (`replace(day=today.day + 28)` et `replace(month=today.month + 1)`) | Adapter date, commentaires d'erreur (`ValueError`) ; le quantième+28 doit dépasser le mois, et en décembre `month+1` donne 13. Tester avec `uv run python`. |
| `slidev/pages/04-formats-and-standards.md` quiz Q4 « le mois prochain » | Jours de la semaine : 1er du mois suivant / +4 semaines / +30 jours / même quantième | Recalculer avec `uv run python` (datetime). Surveiller les collisions (ex. 4 déc. 2026, vendredi : +4 semaines = 1er janvier). |
| `slidev/pages/04-formats-and-standards.md` « Solution (formats) : échanger des dates » | Exemples JSON contre-exemple / bon exemple : `date` (`10/11/2026` ↔ `2026-11-10`) et `created_at` (`30/10/26 9h` ↔ `2026-10-30T08:00:00Z`) | Remplacer par des dates **récentes** (proches du jour du talk), les deux colonnes décrivant les **mêmes** instants. Garder l'ambiguïté jour/mois du contre-exemple (jour ≤ 12, ex. `04/12/2026` : 4 décembre ou 12 avril ?) et l'année sur 2 chiffres dans `created_at`. Le `Z` du bon exemple = heure de Paris − 1 h en hiver (− 2 h en été) : recalculer le décalage. |
| `slidev/images/today_calendars.png` (`03-days-and-years.md`, plein écran) | Capture de l'encadré « Today » de https://en.wikipedia.org/wiki/Calendar_date | Capture à refaire par l'utilisateur (non automatisable). Vérifier la date **lue dans l'image** (outil Read), garder le nom de fichier. Une capture `Screenshot from …` laissée à la racine d'`images/` est probablement la nouvelle. |
| `slidev/public/ntp-capture.json` + `FALLBACK` de `slidev/components/NtpDemo.vue` | Capture NTP figée (étiquette « capture ») | Serveur lancé par l'utilisateur (`./ntp.sh`). `curl -s http://127.0.0.1:8123/ntp` : exiger `"source": "ntp"` (pas `http-date`). Enregistrer dans le JSON (retirer `measured_at_ms`, ajouter `captured_at`), reporter dans `FALLBACK` (valeurs arrondies). Contrôler `offset = ((t2−t1)+(t3−t4))/2` et `delay = (t4−t1)−(t3−t2)`. Relire les slides qui commentent le signe de l'offset. |

## 3. Contenu qui dépend de l'actualité

- **tzdata** : `curl -s https://data.iana.org/time-zones/tzdb/NEWS | head`. Si la dernière release a changé depuis la 2026f : corriger « N en 2026 (déjà) » (`pages/05-timezones.md`, « Un sacré bazar ! ») et les notes.
- **`TzdbLayers.vue`** : instantané daté ; si > quelques jours ou nouvelle release, lancer le skill `update-tzdb-slide`.
- **Cartes DST (`pages/02-dst.md`, « Évolutions »)** : `curl -s "https://commons.wikimedia.org/w/api.php?action=query&titles=File:DST_Countries_Map.png&prop=imageinfo&iilimit=3&iiprop=timestamp&format=json"` ; comparer au dernier fichier `slidev/images/AAAAMMJJhhmmss!DST_Countries_Map.png`. Si plus récent : le télécharger (même nommage), comparer, revoir les flèches.
- **« Choix politiques » (`pages/08-politics.md`)** : liste des changements de règles (releases de l'année), statut des DST dans l'UE, nouveaux préavis courts.
- **« Breaking news » (`pages/06-seconds.md`)** : s'éloigne dans le temps ; reformuler si besoin. Vérifier que rien n'a changé sur la fin des secondes intercalaires (UTC continu à partir du 20 mai 2027).
- **`components/CubaTzdbTimeline.vue`** : au passé désormais (« prévu (annulé) »). **`pages/01`/`02`** : histoires récentes (Apple Watch du 25/10/2026, iPhoneSoft du 26/10) : OK tant que « récent » reste vrai.

Rien à faire pour : `LocalTimeOffset`, `RioClock`, `UnixTimestamp`, `JavaMilliTimestamp`, `HttpDate`, `MailDate`, horloge globale (en direct).

## 4. Vérification finale

`npm` n'est pas dans le PATH par défaut : `export PATH=$HOME/.nvm/versions/node/<version>/bin:$PATH` (voir `ls ~/.nvm/versions/node`). Puis, dans `slidev/` :

```bash
npm run build -- --base /talk-time-bugs/
```
Ne jamais déclarer « prêt » sans ce build réussi. Ne pas lancer le dev server sans nécessité.

## 5. Rapport

Terminer par trois listes courtes : **corrigé** (avec fichiers), **à faire par l'utilisateur** (captures, QR, scan téléphone), **non vérifié** (dire pourquoi). Ne rien présenter comme vérifié sans l'avoir exécuté. Commit uniquement si l'utilisateur le demande ; messages de commit en anglais, style `chore:`/`feat:` comme l'historique.

## Après le talk

- Taguer la version (`v<N>-<événement>-<année>`) et ajouter une ligne au tableau du `README.md`.
- Régénérer le PDF/zip dans `archive/public/` à la main (`npm run export`) : la CI ne le fait pas.
