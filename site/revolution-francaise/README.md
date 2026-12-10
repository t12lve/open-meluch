# Révolution française

Page de lecture autonome (HTML, CSS, JavaScript, sans dépendance externe) du thème
« Révolution française » du corpus OPEN MÉLUCHE : 47 passages où Jean-Luc Mélenchon
cite explicitement la Révolution (1789-1794, Bastille, Robespierre, jacobins,
sans-culottes, Ancien Régime, Convention nationale...), chacun daté et relié à sa source.

## À quoi sert la page

- Lire d'un seul fil continu tout ce que le corpus public dit de la Révolution.
  Le fil affiche les passages du plus récent au plus ancien et en charge de
  nouveaux par lots quand on descend (infinite scroll).
- Rechercher et vérifier : chaque passage montre sa date, son type de source,
  son titre et le lien vers la source d'origine.
- Enseigner et alimenter un système RAG : le texte est verbatim et les données
  sont structurées en JSON.

C'est un outil de lecture et de vérification, pas un panorama historique
exhaustif ni un texte de campagne.

## Ouvrir la page

Sans serveur : double-cliquer sur `index.html`.

Avec un serveur local, depuis ce dossier :

```sh
python -m http.server 8000
```

puis ouvrir http://localhost:8000 dans un navigateur.

## Structure des fichiers

```
site/revolution-francaise/
  index.html                 page (squelette, contenu principal)
  README.md                  ce document
  css/
    tokens.css               couleurs, typographies, espacements
    page.css                 styles de la page
    responsive.css           adaptations aux tailles d'écran
    a11y.css                 styles d'accessibilité
  js/
    infinite-scroll.js       chargement des passages par lots
  data/
    passages.json            les 47 passages (source de vérité)
    passages_verifies.json   passages recontrôlés
    sous_themes.json         regroupement par sous-thème
    frise.json               repères chronologiques
    stats.json               chiffres calculés depuis passages.json
    citations.jsonl          citations marquantes
  img/                       variantes redimensionnées de l'illustration
  composants/
    carte.html, carte.css    modèle de carte de passage
    meta.html                métadonnées pour les moteurs de recherche
  docs/
    design.md                direction artistique
    accessibilite.md         choix d'accessibilité
    github.md                préparation du dépôt Git
  tests/
    page.spec.mjs            test de la page (Playwright)
    valider_page.py          contrôle des données
```

## D'où viennent les passages

Les passages sont extraits par `scripts/extraire_theme_revolution.py` depuis
`data/kb.jsonl` (racine du projet).

- Critère de sélection : au moins un marqueur historique explicite dans le texte,
  par exemple une année de 1789 à 1794, Bastille, Robespierre, Danton, jacobins,
  sans-culottes, Ancien Régime, Convention nationale ou tiers état.
- Les mentions modernes de l'Assemblée nationale ou d'une assemblée constituante
  ne comptent pas : elles ne désignent pas la Révolution.
- Période des passages datés : du 2009-10-29 au 2026-12-05.
- Répartition des sources : YouTube 30, interview 5, programme 5, site 4,
  tribune 2, X 1.

Chaque passage reprend le schéma de la base : `id, claim, quote, speaker,
source_type, source_title, source_url, date, date_precision, theme,
verification`, plus le champ `marqueurs` (mots-clés historiques trouvés).
Le champ `quote` est souvent `null` : le texte affiché est alors `claim`.

## Limites

- Les passages YouTube viennent de transcriptions automatiques, non diarisées :
  la ponctuation et l'attribution au locuteur peuvent être imprécises.
- Un marqueur peut apparaître de façon incidente. Le passage parle alors de la
  Révolution en passant, sans que ce soit son sujet principal.
- 47 passages, c'est ce que contient le corpus public à la date d'extraction.
  Ce n'est ni un panorama historique complet ni toutes les mentions possibles.
- Cinq passages n'ont pas de date précise.

## Régénérer les données

Depuis la racine du projet :

```sh
python scripts/extraire_theme_revolution.py
```

Le script relit `data/kb.jsonl`, réécrit `site/revolution-francaise/data/passages.json`
et affiche le nombre de passages, les marqueurs, les sources et la période.
Les autres fichiers de `data/` (statistiques, frise, sous-thèmes) se recalculent
depuis `passages.json`.

## Crédits et licences

- Illustration : fournie par le projet OPEN MÉLUCHE (`illustration.png`, racine).
- Données : licence Creative Commons Attribution 4.0 (CC BY 4.0), voir `LICENSE-DATA`.
- Code : licence MIT, voir `LICENSE`.
- Les textes cités restent la propriété de leurs auteurs; la source d'origine
  est indiquée pour chaque entrée.

Ce projet est non officiel. Cette page n'est pas éditée par Jean-Luc Mélenchon,
par son parti ou par un organisme public.
