# Mettre à jour la slide « Qui déploie quelle version de tzdata ? »

Slide : `slidev/pages/05-timezones.md` (section « Qui déploie quelle version de tzdata ? ») → composant `slidev/components/TzdbLayers.vue`.

| Quoi | Où |
|---|---|
| Versions relevées (données) | `slidev/data/tzdb-versions.json` (`versions` : tzdata ; `tested` : version du logiciel réellement lancé par la sonde, affichée dans les libellés ; `libs` : n° de version du paquet de chaque bibliothèque, affiché à côté de son nom ; le script signale les pré-versions plus récentes) |
| Mise en page, libellés, couleurs | `slidev/components/TzdbLayers.vue` |
| Sondes automatiques | `tools/tzdb/probe.py` (`uv run tools/tzdb/probe.py`) |
| Notes de l'orateur (texte à relire) | commentaire HTML sous la slide dans `slidev/pages/05-timezones.md` |

Couleurs : `ok` = dernière release IANA, `late` = la précédente ou mieux, `old` = plus vieux, `none` = `∅` (tzdata absent). `latest` et `late_since` sont recalculés par le script depuis les tags de `eggert/tz`.

## Déroulé

1. **Relever** : `uv run tools/tzdb/probe.py --dry-run`, lire le diff, puis relancer sans `--dry-run`. Une sonde en échec garde l'ancienne valeur et est listée à la fin (image/tag disparu, etc.) : corriger la sonde ou renseigner à la main avec `--set clé=valeur`.
2. **Items manuels** (`--list` pour les voir, cf. dictionnaire `MANUAL` dans `probe.py`) : Windows, Android, copie par défaut de PostgreSQL, et les bibliothèques dont la version n'est pas lisible simplement (Joda-Time, ICU4J, NodaTime). Les chercher un par un, puis `--set`. Si on automatise l'une d'elles, la déplacer de `MANUAL` vers `PROBES`.
3. **Libellés** : les noms portent des versions (`Node 22.23`, `Go 1.27`, `ICU4J 79`, `PHP 8.4`, `Alpine 3.22`, `Debian 12`, `postgres:19`…) et des numéros de KB (`KB5127648`). Les numéros viennent désormais du champ `tested` (relevé par les sondes, `t('clé', n)` dans `TzdbLayers.vue`) : si une nouvelle majeure est sortie, il suffit de changer l'image/tag dans la sonde (et la clé, qui en porte le nom, dans la sonde, le JSON et le composant). Pas relevés (donc restés en dur) : Arch (rolling), Windows, Android, PostgreSQL 18 (copie par défaut), Joda-Time, ICU4J, NodaTime ; les bibliothèques affichent le numéro de paquet de `libs`. Ajouter une ligne = une clé dans le JSON + une entrée dans le composant (le script ne crée pas de clés).
4. **Notes de l'orateur** dans `05-timezones.md` : elles citent des versions, des dates et le test Cuba/Havana (offset d'`America/Havana` au 2026-11-02 12:00Z : -05:00 jusqu'à la 2026e, -04:00 avec la 2026f). Les relire contre le nouveau JSON ; la date de l'instantané y figure aussi. Ne pas inventer de sources : ce qui n'a pas été revérifié doit être dit non vérifié.
5. **Commentaire d'en-tête** de `TzdbLayers.vue` : il ne contient plus de versions ni de date (elles sont dans le JSON).
6. **Vérifier** : `cd slidev && npm run build -- --base /talk-time-bugs/` (npm vient de nvm), puis `npm run dev` et regarder la slide clic par clic jusqu'au clic 10 : couleurs, débordement horizontal des grappes si un libellé s'allonge.
7. **Commit** : un commit `chore: update the tzdata slide to <release> (snapshot <date>)`.

## Pièges connus
- `latest_date` est la date du tag signé (UTC) ; les notes l'affichent en heure de Paris.
- `mysql:9.7` répond `20XXx-rearguard` (ex. `2026f-rearguard` : même release, autre format) : normal.
- `ubuntu:*`/`alpine:*` sans tzdata → `∅` (c'est voulu : c'est le message de la slide).
- Les images sont tirées avec `--pull=newer` : le relevé reflète le jour J, pas un cache.
- Les archives PDF de `archive/public/` ne sont pas régénérées par la CI (voir CLAUDE.md).
