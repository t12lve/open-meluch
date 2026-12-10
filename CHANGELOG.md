# Journal des versions

Toutes les dates sont au format AAAA-MM-JJ. Le projet suit le versionnage
sémantique : une version majeure change le schéma des données.

## 0.1.0 - 2026-12-10

Première version publique du corpus et de la page « Révolution française ».

### Corpus

- 2 235 passages, 481 985 mots, 32 thèmes.
- Période du 2006-01-10 au 2026-12-10.
- 1 846 passages datés, 389 sans date.
- Locuteurs : Jean-Luc Mélenchon (1 842 passages), La France insoumise pour les
  textes de programme (393 passages).
- Sources : YouTube 1 271, programme 364, site 274, X 190, interview 76,
  tribune 31, publication 29.
- Origine : youtu.be 1 271, melenchon.fr 381, x.com 190, laec.fr 170,
  melenchon2027.fr 157, lafranceinsoumise.fr 66.
- Schéma à 11 champs, identifiants sha1 tronqués à 16 caractères, dédupliqués.
- Livraison de `data/kb.jsonl` (2 235 lignes), `data/kb.csv`, `data/stats.json`,
  `data/schema.json`, `data/themes_taxonomie.md`, `data/vision.md` et des
  32 fichiers de `data/themes/`.

### Page « Révolution française »

- Page autonome en HTML, CSS et JavaScript, sans dépendance externe.
- 47 passages, 11 543 mots.
- Répartition : YouTube 30, interview 5, programme 5, site 4, tribune 2, X 1.
- 42 passages datés, 5 sans date. Période du 2009-10-29 au 2026-12-05.
- Les 47 URLs répondent en HTTP 200.
- Fil en chargement progressif (infinite scroll), styles responsive,
  accessibilité, métadonnées pour les moteurs de recherche.
- Données dans `site/revolution-francaise/data/passages.json`.

### Scripts

- `scripts/valider.py` : contrôle des 11 champs, des types, des dates et des
  identifiants.
- `scripts/assembler.py` : fusion des fichiers de `build/parts/`, déduplication,
  tri par date décroissante, écriture de `data/`.
- `scripts/classer_themes.py` : classement lexical et déterministe sur 32 thèmes.
- `scripts/verifier_liens.py` : test HTTP des URLs, avec classement des codes
  ambigus (401, 403, 429, 451, 503) en « à vérifier ».
- `scripts/extraire_theme_revolution.py` : extraction des passages qui citent
  explicitement la Révolution.

### Documentation

- `README.md` : présentation, chiffres, schéma, structure, usage RAG, limites,
  licences.
- `CHANGELOG.md` : ce journal. Les deux fichiers étaient vides avant cette
  version.

### Licences

- Code sous licence MIT (`LICENSE`).
- Données sous licence CC BY 4.0 (`LICENSE-DATA`).
- Les textes cités restent la propriété de leurs auteurs.

### Limites connues à la publication

- 1 271 passages YouTube viennent de transcriptions automatiques non diarisées.
  L'attribution au locuteur peut être imprécise.
- La collecte X couvre le 2026-11-10 au 2026-12-10 seulement. 10 posts longs
  tronqués sont exclus.
- 389 passages sont sans date.
- Le classement par thème est lexical. Le thème `transports-mobilite`
  (224 passages) agrège des textes hors sujet.
- `LICENSE-DATA` porte encore une attribution héritée du dépôt d'origine
  (David Lisnard, github.com/Maximerg). Elle doit être corrigée.
- Les tests Playwright de la page (`site/revolution-francaise/tests/page.spec.mjs`)
  n'ont pas été exécutés : Playwright n'est pas installé.

### Notes

- Le dépôt n'est pas encore publié sur GitHub.
- Le projet est non officiel. Il n'est ni édité ni approuvé par Jean-Luc
  Mélenchon, par La France insoumise ou par un organisme public.
