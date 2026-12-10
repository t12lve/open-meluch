# OPEN MÉLUCHE

Base de connaissances publique, **non officielle**, des positions de Jean-Luc
Mélenchon et du programme de La France insoumise.

Chaque passage est attribué à un locuteur, daté quand la source le permet, et
relié à une URL vérifiable. Le corpus sert la recherche, le fact-checking,
l'enseignement et l'ingestion dans un système RAG. Ce n'est pas un texte de
campagne, ni pour ni contre.

## Contenu du corpus

Chiffres calculés au 2026-12-10, dans `data/stats.json`.

| Mesure | Valeur |
|---|---|
| Passages | 2 235 |
| Mots | 481 985 |
| Thèmes | 32 |
| Passages datés | 1 846 |
| Passages sans date | 389 |
| Période couverte | du 2006-01-10 au 2026-12-10 |

Locuteurs : Jean-Luc Mélenchon (1 842 passages), La France insoumise pour les
textes de programme (393 passages).

### Familles de sources

| Famille | Passages |
|---|---|
| YouTube | 1 271 |
| programme | 364 |
| site | 274 |
| X | 190 |
| interview | 76 |
| tribune | 31 |
| publication | 29 |

### Domaines d'origine

| Domaine | Passages |
|---|---|
| youtu.be | 1 271 |
| melenchon.fr | 381 |
| x.com | 190 |
| laec.fr | 170 |
| melenchon2027.fr | 157 |
| lafranceinsoumise.fr | 66 |

## Schéma d'un passage

Chaque entrée de `data/kb.jsonl` porte 11 champs. Le schéma formel est dans
`data/schema.json`.

| Champ | Rôle |
|---|---|
| `id` | identifiant stable : sha1 tronqué à 16 caractères de `source_url + claim` |
| `claim` | le passage, dans son texte |
| `quote` | citation verbatim quand la source en distingue une, sinon `null` |
| `speaker` | Jean-Luc Mélenchon, ou La France insoumise pour le programme |
| `source_type` | famille de source : programme, site, X, YouTube, tribune, interview, publication |
| `source_title` | titre de la source |
| `source_url` | lien vers l'original |
| `date` | date de publication `AAAA-MM-JJ`, ou `null` |
| `date_precision` | `day`, `year` ou `null` |
| `theme` | 1 à 3 thèmes parmi les 32 |
| `verification` | méthode d'attribution et de vérification, déclarée par l'entrée |

Le découpage visait 40 à 400 mots et coupe aux paragraphes ou aux segments de
transcription. 49 passages font moins de 40 mots. Le texte est celui de la
source. Il n'est ni réécrit, ni résumé, ni traduit.

## Structure du dépôt

```
open-meluch/
  BRIEF.md                     cahier des charges du corpus
  README.md                    ce document
  CHANGELOG.md                 journal des versions
  data/
    kb.jsonl                   corpus complet, un objet JSON par ligne (2 235 lignes)
    kb.csv                     même corpus en CSV
    stats.json                 chiffres calculés depuis le corpus
    schema.json                schéma JSON d'une entrée
    themes_taxonomie.md        définition des 32 thèmes et règles de priorité
    lexique_exemples.jsonl     exemples de classement, fictifs
    vision.md                  note de lecture thématique
    themes/                    un fichier JSONL par thème (32 fichiers)
  raw/
    discours/                  transcriptions de meetings
    lfi/                       textes de programme et de livres
    presse/                    entretiens et tribunes parus dans la presse
    programme/                 chapitres de « L'Avenir en commun »
    site/                      pages de melenchon.fr
    videos/                    transcriptions de vidéos YouTube
    x/                         posts de @JLMelenchon et réponses brutes
  scripts/
    valider.py                 contrôle des 11 champs et des identifiants
    assembler.py               fusion, déduplication, tri, écriture de data/
    classer_themes.py          classement lexical par thème
    verifier_liens.py          test HTTP des URLs
    extraire_theme_revolution.py  extraction du thème « Révolution française »
  build/
    parts/                     fichiers JSONL produits par les collectes
    merged/                    corpus fusionné et brut de la note de vision
    fixtures/                  jeux de test des scripts
  site/
    revolution-francaise/      page de lecture du thème « Révolution française »
  illustration.png             portrait illustré, 1500 × 1500
  LICENSE                      licence MIT du code
  LICENSE-DATA                 licence CC BY 4.0 des données
```

## Page « Révolution française »

`site/revolution-francaise/` est une page autonome en HTML, CSS et JavaScript,
sans dépendance externe. Elle présente 47 passages où Jean-Luc Mélenchon cite
explicitement la Révolution : 1789-1794, Bastille, Robespierre, jacobins,
sans-culottes, Ancien Régime, Convention nationale. Ces passages totalisent
11 543 mots. 42 sont datés, 5 ne le sont pas. La période va du 2009-10-29 au
2026-12-05. Les 47 URLs répondent en HTTP 200.

La page charge les passages par lots quand on descend dans le fil. Les données
sont dans `data/passages.json`, qui est la source de vérité de la page. Elle se
régénère avec `scripts/extraire_theme_revolution.py`.

Pour l'ouvrir sans serveur, double-cliquer sur `index.html`. Avec un serveur
local, depuis le dossier de la page :

```sh
python -m http.server 8000
```

## Usage RAG

Lire le corpus, filtrer par thème, citer la source :

```python
import json

passages = [json.loads(l) for l in open("data/kb.jsonl", encoding="utf-8")]
guerre = [p for p in passages if "guerre-paix" in p["theme"]]  # 372 passages

for p in guerre[:3]:
    print(p["date"], p["source_url"])
    print(p["quote"] or p["claim"])
```

Trois règles d'usage :

1. Dans l'export actuel, `quote` est `null` pour les 2 235 entrées. Le texte
   affiché est donc `claim`.
2. Pour une citation exacte, revenez à `source_url`. Une transcription
   automatique n'est pas un texte authentifié.
3. Citez l'URL d'origine, pas ce dépôt seul.

## Limites

- **Transcriptions YouTube** : 1 271 passages sur 2 235 viennent de
  transcriptions automatiques **non diarisées**. Les voix des journalistes et
  des autres invités peuvent être mélangées à celle de Jean-Luc Mélenchon. Des
  mots et des chiffres peuvent être faux. Le champ `verification` de chaque
  entrée le déclare.
- **Couverture X partielle** : les 190 passages X viennent d'une liste d'IDs
  issue d'un baromètre public. La collecte couvre le 2026-11-10 au 2026-12-10.
  Les posts plus anciens ne sont pas inclus. 10 posts longs, tronqués aussi sur
  le miroir consulté, sont exclus.
- **Dates** : 389 passages sont sans date. Ce sont surtout des pages de
  programme. Une date absente n'est jamais devinée.
- **Classement par thème** : le classement est lexical et déterministe, donc
  imparfait. Le thème `transports-mobilite` (224 passages) agrège des textes
  hors sujet. La note `data/vision.md` ne couvre pas les 32 thèmes.
- **Portée** : le corpus contient ce que les collectes ont trouvé. Il ne
  contient pas toute la parole publique de Jean-Luc Mélenchon.

## Régénérer le corpus

Depuis la racine du projet :

```sh
python scripts/valider.py build/parts --min-mots 30 --max-mots 500
python scripts/assembler.py --parts build/parts --vers . --force
python scripts/classer_themes.py --entree data/kb.jsonl --vers data/kb_themes.jsonl
python scripts/extraire_theme_revolution.py
```

Les fichiers de `build/parts/` arrivent classés `divers`. Le classement par
thème vient après l'assemblage ; `classer_themes.py` écrit le fichier indiqué
par `--vers`. `assembler.py` refuse d'écraser `data/` sans `--force`.
`verifier_liens.py` teste les URLs et écrit un CSV des codes HTTP.

## Licences

- **Code** : licence MIT, voir `LICENSE`.
- **Données** : licence Creative Commons Attribution 4.0 International
  (CC BY 4.0), voir `LICENSE-DATA`.
- Les textes cités restent la propriété de leurs auteurs. La source d'origine
  est indiquée pour chaque entrée.

Le fichier `LICENSE-DATA` porte encore une attribution héritée du dépôt
d'origine (« Base de connaissances David Lisnard (non officielle),
github.com/Maximerg »). Elle ne correspond pas à ce corpus et doit être
corrigée.

## Non-officialité et retrait

OPEN MÉLUCHE est un projet indépendant. Il n'est ni édité, ni approuvé, ni
parrainé par Jean-Luc Mélenchon, par La France insoumise ou par un organisme
public. Aucun lien d'affiliation.

Pour demander le retrait d'un passage, contactez le mainteneur du dépôt.
Indiquez l'URL et le motif. Le passage est retiré après vérification. La
suppression s'applique au corpus et à la page qui le publie.

## Voir aussi

- `BRIEF.md` : cahier des charges du corpus et règles de collecte.
- `site/revolution-francaise/BRIEF.md` : cahier des charges de la page.
- `data/vision.md` : note de lecture thématique, avec sa méthode et ses
  limites.
