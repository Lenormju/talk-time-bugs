---
name: update-tzdb-slide
description: Mettre à jour la slide « Qui déploie quelle version de tzdata ? » (TzdbLayers.vue) avec les versions de tzdata actuelles — à utiliser quand l'utilisateur demande de rafraîchir/mettre à jour cette slide ou ses chiffres.
---

La procédure complète est dans `tools/tzdb/README.md` : la lire d'abord, puis la suivre.

Résumé :
1. `uv run tools/tzdb/probe.py --dry-run` → présenter le diff à l'utilisateur ; relancer sans `--dry-run`.
2. Traiter les items manuels listés en fin de sortie (`--set clé=valeur`), en disant clairement ce qui n'a pas pu être vérifié.
3. Mettre à jour les libellés si une version majeure a changé (composant + sonde), puis relire les notes de l'orateur de `slidev/pages/05-timezones.md`.
4. Vérifier avec `npm run build -- --base /talk-time-bugs/` (PATH nvm) ; ne jamais déclarer fini sans.
5. Contenu en français. Commit seulement si l'utilisateur le demande.
