# Posts X de Jean-Luc Mélenchon (@JLMelenchon)

Collecte du 10 décembre 2026. Agent : sous-collecte X.

## Fichiers

- `jlmelenchon_profile_page.html` : page https://x.com/JLMelenchon telle que servie par curl (HTML initial, contient 5 posts en JSON embarqué).
- `jlmelenchon_embedded.jsonl` : les 5 posts extraits de cette page.
- `syndication/<id>.json` : réponse brute de l'API de syndication de Twitter pour chaque post (217 fichiers).
- `jlmelenchon_syndication_raw.jsonl` : synthèse des réponses de syndication (id, url, date, texte éventuellement tronqué).
- `jlmelenchon_posts_full.jsonl` : texte consolidé (complet quand disponible), avec `text_source`.

## Méthode

1. Liste des IDs : baromètre public https://atelier-insoumis.fr/barometre/jean-luc-melenchon/ (pages 2026-11 et 2026-12), plus les 5 posts de la page de profil. 217 IDs uniques.
2. Texte et date : API de syndication de Twitter (`https://cdn.syndication.twimg.com/tweet-result?id=<id>&lang=fr&token=<token>`), token calculé depuis l'ID. Les 217 posts répondent (compte @JLMelenchon, langue fr).
3. Posts longs (141) : la syndication tronque à ~280 caractères. Texte complet récupéré sur les miroirs Nitter (www.teapaw.org), puis recoupement du début du texte avec la réponse de syndication. 131 posts complétés ainsi ; 10 sont restés tronqués (miroir tronqué aussi) et sont exclus du fichier de passages.

## Limites

- La liste d'IDs vient d'une source secondaire (baromètre) ; chaque post est vérifié ensuite sur les données de la plateforme.
- Période couverte : 2026-11-10 à 2026-12-10 (les posts plus anciens ne sont pas dans le baromètre consulté).
- Les erreurs d'encodage console (cp1252) n'affectent pas les fichiers : tout est en UTF-8.
- Nitter instances testées : la plupart mortes ou bloquées (403/410/429) ; xcancel.com renvoie 451. teapaw.org répond.
- x.com direct : la page de profil et les pages de statut répondent (200), mais le texte des posts longs y est tronqué en session déconnectée. Pas de connexion ni de credentials utilisés.
