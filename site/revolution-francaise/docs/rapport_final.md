# Rapport final - audit statique de la page « Révolution française »

Date : 2026-12-10
Périmètre : `site/revolution-francaise/`, lecture seule. Seul ce fichier est écrit.
Méthode : lecture des sources, comptages et comparaisons exécutés localement
(Python 3.12 / runtime du harness). Aucun navigateur, aucun test Playwright.

## 1. Synthèse

| Point | Contrôle | Verdict |
|---|---|---|
| a | Chaque `href`/`src` local de `index.html` résout un fichier existant | **FAIL** (1 référence sur 16) |
| b | `#passages-data` identique à `data/passages.json` | **PASS** |
| c | Classes utilisées par `js/infinite-scroll.js` présentes dans le HTML et les CSS | **FAIL** (2 classes sans règle, 1 nom divergent, gabarit absent) |
| d | Tout `var(--x)` est défini dans `tokens.css` | **FAIL** (36 jetons non définis) |
| e | Pas de `transition: all`, pas d'animation de dimensions, pas d'emoji | **PASS** |
| f | `id` uniques dans `index.html` | **PASS** (11 identifiants) |
| g | Balises HTML équilibrées | **PASS** |
| h | Fichiers cités par `README.md` existants | **PASS** (27 chemins) |
| i | Taille de la page et du JSON embarqué | **PASS** (mesuré : 104 589 o, dont 98 713 o de JSON) |

Trois défauts bloquants avant publication : le `srcset` cite une image absente,
le CSS chargé ne couvre pas toutes les classes produites par le JS, et le socle de
jetons n'est pas celui qu'utilisent les feuilles.

## 2. Détail des contrôles

### (a) Références locales - FAIL

16 valeurs de `href`/`src`/`srcset` hors JSON. 15 résolvent. 1 manque.

| Ligne | Attribut | Valeur | État |
|---|---|---|---|
| 8-11 | `href` | `css/tokens.css`, `css/page.css`, `css/responsive.css`, `css/a11y.css` | OK |
| 12 | `src` | `js/infinite-scroll.js` | OK |
| 15 | `href` | `#contenu` | OK (ancre : `id="contenu"` existe, L27) |
| 18 | `href` | `./` | OK (résout `index.html`) |
| 21, 22 | `href` | `#` | Placeholder assumé (nav « Sources », « GitHub ») |
| **56** | **`srcset`** | **`img/illustration-480.png 480w`** | **MANQUE** |
| 56 | `srcset` | `img/illustration-800.png 800w`, `-1200.png 1200w` | OK |
| 58 | `src` | `img/illustration-1200.png` | OK |
| 72, 86, 115 | `href` | `data/passages.json` | OK |

Aucun `url()` dans les cinq feuilles CSS : pas d'image de fond manquante.
`img/README.md` (propriétaire 9) documente uniquement 800, 1200, 1500 et le favicon :
la variante 480 n'a jamais été livrée.

**Correction (`index.html:56`)** :

```html
srcset="img/illustration-800.png 800w, img/illustration-1200.png 1200w, img/illustration-1500.png 1500w"
```

Et si l'on suit `img/README.md` (800 = variante par défaut), `index.html:58` devient
`src="img/illustration-800.png" width="800" height="800"`. Sinon, retirer seulement
le candidat 480w suffit à rétablir le chargement.

### (b) `#passages-data` - PASS

Comparaison octet par octet du contenu de `#passages-data` (L119-1052) et de
`data/passages.json` :

- 98 713 octets de part et d'autre, identiques y compris les fins de ligne CRLF ;
- 47 objets, 47 `id` uniques ;
- égalité JSON profonde : vraie ;
- 5 passages sans date, 42 datés (2009-10-29 → 2026-12-05) ;
- sources : YouTube 30, interview 5, programme 5, site 4, tribune 2, X 1 ;
- 0 passage sans `marqueurs`, 0 `source_url` non https.

La copie est exacte. Aucune action.

### (c) Classes du JS - FAIL

Le JS ne clone aucun gabarit : il construit les cartes avec `createElement`
(`js/infinite-scroll.js:90-146`). Classes produites : `.rev-card`,
`.rev-card__texte`, `.rev-card__meta`, `.rev-card__type`, `.rev-card__date`,
`.rev-card__source`, `.rev-card__marqueurs`, `.rev-chip`.

| Classe | `page/responsive/a11y` | `composants/carte.css` | `composants/carte.html` |
|---|---|---|---|
| `.rev-card` | oui (page.css:165) | oui | oui |
| `.rev-card__texte` | oui (page.css:180) | oui | oui |
| `.rev-card__meta` | oui (page.css:189) | oui | oui |
| `.rev-card__source` | oui (page.css:203) | oui | oui |
| `.rev-card__marqueurs` | oui (page.css:209) | **non** | **non** |
| `.rev-chip` | oui (page.css:219) | oui | oui |
| **`.rev-card__type`** | **non** | oui (L67) | oui |
| **`.rev-card__date`** | **non** | oui (L65) | oui |

Deux causes :

1. `composants/carte.css` n'est **pas** liée par `index.html` (L8-11 : tokens, page,
   responsive, a11y). Les règles `.rev-card__type` (L67-72) et `.rev-card__date`
   (L65) ne s'appliquent donc jamais : le type de source et la date s'affichent
   sans étiquette ni chiffres tabulaires.
2. `composants/carte.html` déclare un `<template id="gabarit-carte">` que le JS
   devrait cloner. Ce gabarit est **absent** de `index.html` (`grep "gabarit"` : 0
   occurrence) et le JS ne le cherche pas. Le composant documente un mécanisme
   qui n'existe pas. Il utilise aussi `.rev-card__chips` et `.rev-card__lien`,
   alors que le JS produit `.rev-card__marqueurs` et `.rev-card__source` (lien).

**Corrections**

1. `css/page.css`, après L201, ajouter les deux règles manquantes (valeurs reprises
   de `carte.css:65-72`, réécrites avec les jetons du socle) :

```css
.rev-card__date { font-variant-numeric: tabular-nums; }

.rev-card__type {
  padding: 0.1em 0.5em;
  border: var(--s-filet, 1px) solid var(--c-filet, rgba(241, 235, 231, 0.14));
  border-radius: var(--r-1, 0.25rem);
  font-size: var(--f-mini, 0.8125rem);
}
```

2. Trancher le contrat de nommage, une fois :
   - soit renommer `rev-card__marqueurs` en `rev-card__chips` (`js:128`,
     `page.css:209`, `carte.html:47`) pour coller au gabarit ;
   - soit garder `marqueurs` et corriger `carte.html`.
3. Ne pas lier `carte.css` telle quelle : elle redéfinit `.rev-card` (padding
   `--s-4`, rayon `--r-2`) et entrerait en conflit avec `page.css`. La bonne
   sortie est de supprimer `carte.css` de la livraison, ou de le réduire aux deux
   règles manquantes. Si le gabarit reste contractuel, copier le `<template>` dans
   `index.html` **et** faire cloner par le JS ; sinon, mettre à jour les commentaires
   de `carte.html` et de `BRIEF-INTEGRATION.md`.

### (d) Jetons CSS - FAIL

184 appels `var()` dans les quatre feuilles chargées. **36 noms ne sont pas définis**
dans `tokens.css` (41 jetons définis). Aucun appel n'est sans valeur de secours :
0 sur 184. Le rendu ne casse donc pas, mais le socle ne pilote plus rien.

Jetons manquants, par famille :

- Couleurs : `--c-halo` (page:20), `--c-surface-haute` (225), `--c-sur-accent` (257),
  `--c-accent-clair` (327), `--c-selection` (332).
- Familles et tailles : `--f-taille-m` (24, 83, 183), `--f-taille-s` (57, 206, 259, 298, 310),
  `--f-taille-xs` (139, 198, 229), `--f-taille-l` (83, 130, 152),
  `--f-taille-xl` (72, 130), `--f-taille-xxl` (72), `--f-taille-titre` (152),
  `--f-graisse-titre` (73, 132, 153), `--f-graisse-forte` (260),
  `--f-interligne` (25), `--f-interligne-lecture` (84, 184),
  `--f-interligne-titre` (74), `--f-interligne-titre-court` (154),
  `--f-interlettre-titre` (75).
- Espacements et largeurs : `--s-filet` (101, 109, 112, 115, 169, 196, 226, 255, 308),
  `--s-filet-fort` (64, 177, 271, 327), `--s-gouttiere` (44, 110, 144, 307),
  `--s-largeur` (44, 110, 319), `--s-largeur-lecture` (144), `--s-mesure` (80),
  `--s-colonne` (41), `--s-portrait` (90), `--s-cible` (252).
- Rayons : `--r-carte` (page:170, responsive:176), `--r-grand` (102),
  `--r-pilule` (65, 227, 256), `--r-petit` (a11y:32).
- Durées et courbes : `--d-court` (page:171, 265, 266 ; a11y:39),
  `--e-sortie` (page:171, 265, 266 ; a11y:39).
- Opacités : `--o-presse` (276), `--o-inactif` (283).

(Les numéros sans fichier renvoient à `css/page.css`.)

Conséquence mesurable : 17 jetons sur 41 sont réellement consommés. Les 24 autres
(`--f-titre-1` à `--f-titre-3`, `--f-corps`, `--f-petit`, `--f-mini`, `--r-1` à `--r-3`,
`--d-1` à `--d-3`, `--e-1`, `--e-2`, `--s-7`, `--s-9`, `--s-11`, `--s-12`,
`--c-surface-2`, `--c-accent-sombre`, `--c-filet-fort`, `--ombre-1` à `--ombre-3`)
ne servent à rien : l'échelle typographique fluide et l'échelle de durées sont
remplacées par des valeurs figées.

Second effet, plus grave : huit jetons qui **existent** ont un secours qui les
contredit, donc le secours ne s'applique jamais et la valeur du socle gagne.
Exemples : `var(--s-6, 3rem)` avec `--s-6: 1.5rem` (page:308, footer : 24 px au lieu
de 48 px), `var(--s-8, 5rem)` avec `2.5rem`, `var(--s-10, 7rem)` avec `4rem`,
`var(--s-4, 1.5rem)` avec `1rem`, `var(--s-5, 2rem)` avec `1.25rem`,
`var(--s-3, 1rem)` avec `0.75rem`, `var(--s-2, 0.75rem)` avec `0.5rem`,
`var(--s-1, 0.4rem)` avec `0.25rem`. Tous les espacements valent environ les deux
tiers de l'intention écrite dans `page.css`.

**Corrections possibles**

- *Recommandée, conforme au BRIEF* : renommer côté feuilles. Correspondances
  directes : `--f-taille-m` → `--f-corps`, `--f-taille-s` → `--f-petit`,
  `--f-taille-xs` → `--f-mini`, `--f-taille-xl` → `--f-titre-1`,
  `--f-taille-l` → `--f-titre-2`, `--f-taille-titre` → `--f-titre-3`,
  `--d-court` → `--d-2`, `--e-sortie` → `--e-1`, `--r-carte`/`--r-grand` → `--r-3`,
  `--r-petit` → `--r-1`. Puis ajouter les 5 couleurs réellement nécessaires
  (`--c-halo`, `--c-surface-haute`, `--c-sur-accent`, `--c-accent-clair`,
  `--c-selection`) et remplacer les jetons de largeur et d'opacité par des constantes
  locales. Enfin, supprimer les 184 valeurs de secours devenues fausses.
- *Minimale, à éviter* : déclarer les 36 noms dans `tokens.css` avec les valeurs de
  secours actuelles. Rapide, mais elle fige les espacements à deux tiers de
  l'intention, duplique les couleurs et laisse 24 jetons morts.

### (e) Animations et emoji - PASS

- `transition: all` : 0 occurrence. La seule correspondance est le commentaire
  `css/tokens.css:15` qui interdit la règle.
- `@keyframes` : 0. Propriété `animation` (hors remises à zéro de durée) : 0.
- Transitions déclarées : `transform` seul (page.css:171 ; a11y.css:39 ;
  carte.css:22, 114), `transform` + `opacity` (page.css:264-266 ; carte.css:34).
  Aucune sur `width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`,
  `block-size`, `inline-size`.
- Le JS n'anime que `opacity` et `transform` (`js:151-156`) et n'écrit aucune autre
  propriété animable.
- `prefers-reduced-motion` : traité dans tokens.css (durées), page.css §10,
  a11y.css §6 et carte.css.
- Emoji : balayage `\p{Extended_Pictographic}` et des plages 2190-2BFF sur
  `index.html`, les 5 CSS, les 2 composants HTML, le JS et `README.md` : 0 résultat.
  Seuls caractères non ASCII décoratifs : `×`, `—`, `«»`, apostrophe typographique.

### (f) Identifiants - PASS

11 identifiants, tous uniques : `contenu`, `rev-titre-theme`, `rev-titre-fil`,
`fil`, `sentinel`, `charger-plus`, `statut`, `rev-titre-methode`,
`rev-titre-limites`, `rev-titre-officialite`, `rev-titre-credits`.
Les cinq identifiants du contrat (`fil`, `sentinel`, `charger-plus`, `statut`,
`passages-data`) sont présents. En revanche le gabarit du contrat,
`<template id="gabarit-carte">`, n'existe pas dans la page : voir (c).

### (g) Équilibre des balises - PASS

Comptage naïf par type, balisage hors JSON et hors commentaires :
`a` 7/7, `section` 6/6, `p` 8/8, `div` 7/7, `h2` 5/5, `dl` 1/1, `dt` 3/3, `dd` 3/3,
`ul` 1/1, `li` 2/2, `nav` 1/1, `header` 1/1, `footer` 1/1, `main` 1/1,
`picture` 1/1, `noscript` 1/1, `script` 1/1, `code` 3/3, `title` 1/1, `head` 1/1,
`body` 1/1, `html` 1/1.
Quatre éléments vides, non fermés et valides en HTML5 : `img` 1, `link` 4,
`meta` 3, `source` 1.

### (h) Fichiers cités par `README.md` - PASS

27 chemins cités, tous présents :

- dans `site/revolution-francaise/` : `index.html`, `README.md`, `css/{tokens,page,responsive,a11y}.css`,
  `js/infinite-scroll.js`, `data/{passages,passages_verifies,sous_themes,frise,stats}.json`,
  `data/citations.jsonl`, `img/` (dossier), `composants/{carte.html,carte.css,meta.html}`,
  `docs/{design,accessibilite,github}.md`, `tests/{page.spec.mjs,valider_page.py}` ;
- à la racine du projet : `scripts/extraire_theme_revolution.py`, `data/kb.jsonl`,
  `LICENSE-DATA`, `LICENSE`, `illustration.png`.

Note : `docs/critique.md`, `docs/sous_themes.md`, `BRIEF.md`, `BRIEF-INTEGRATION.md` et
`img/README.md` existent mais ne sont pas cités par `README.md`. Aucune référence
morte dans l'autre sens.

### (i) Tailles - PASS (mesure)

| Élément | Octets | Part |
|---|---|---|
| `index.html` | 104 589 (1 055 lignes) | 100 % |
| dont `#passages-data` | 98 713 | 94,4 % du HTML (96,4 Kio) |
| `css/` (4 feuilles) | 32 183 | 30,8 % du HTML |
| `js/infinite-scroll.js` | 9 912 | 9,5 % du HTML |
| **HTML + CSS + JS** | **146 684** (143,2 Kio) | - |
| `img/illustration-1200.png` (image du héros) | 1 722 750 (1,64 Mio) | 92,1 % du premier chargement |
| `img/illustration-800.png` | 805 955 | - |
| `img/illustration-1500.png` | 2 864 351 | - |
| `img/favicon-32.png` | 2 816 | - |

Premier chargement complet avec l'image 1200 : 1 869 434 octets, soit 1,78 Mio.
Le JSON est en outre servi une seconde fois par le lien `data/passages.json`
(`index.html:72, 86, 115`) : 98 713 octets dupliqués sur disque et sur le réseau
si l'utilisateur clique.

Lecture : la page est légère côté code (143 Kio) et lourde côté image. Le PNG du
héros pèse 11,7 fois le HTML+CSS+JS. Passer le `src` à la variante 800 (787 Kio)
divise le premier chargement par deux sans perte visible, puisque le héros
s'affiche au plus à 26 rem (480-768 px).

## 3. Constats hors mission

Ces points ne font pas partie des neuf contrôles. Ils sont signalés parce qu'ils
changent le rendu.

1. **27 des 32 classes du HTML n'ont aucune règle CSS.** Seules `.rev-hero`,
   `.rev-hero__titre`, `.rev-stats`, `.rev-footer` et `.rev-skip` sont stylées.
   `page.css` attend une autre nomenclature : `.rev-stat` (HTML : `rev-stats__item`,
   `rev-stats__libelle`, `rev-stats__valeur`), `.rev-feed` (HTML : `rev-fil`),
   `.rev-btn` (HTML : `rev-bouton`), `.rev-footer__contenu` (HTML :
   `rev-footer__grille`), `.rev-hero__portrait` (HTML : `rev-hero__image`),
   `.rev-hero__sous-titre` (HTML : `rev-hero__intro`).

   Conséquences vérifiables :
   - `.rev-nav__liste` n'a pas de `list-style: none` : les deux liens de navigation
     s'affichent avec des puces et le retrait par défaut d'une `ul`.
   - `.rev-stats__item` n'a pas de règle : les trois `div` du `dl` héritent du
     `display: grid` de `.rev-stats`, mais `dd` garde son retrait par défaut de 40 px.
   - `.rev-footer__grille` n'a pas de règle : les quatre blocs du pied de page
     s'empilent au lieu de former une grille.
   - `.rev-bouton` est sans effet ; le bouton n'est stylé que par `#charger-plus`.
   - Le pied de page garde une partie de son style par héritage (`.rev-footer` est
     stylée) et par le sélecteur d'élément `.rev-footer p`.

   C'est le défaut visuel le plus lourd de la page.
2. **`composants/carte.css` n'est pas chargée** et `composants/meta.html` n'est pas
   intégré : `index.html` ne contient aucun `og:title`, `og:image` ni `twitter:card`.
   Le travail des agents 12 et 16 est absent de la page livrée.
3. **Aucun `<link rel="icon">`** alors que `img/favicon-32.png` est livré et documenté.
4. `index.html:21-22` : les deux liens de navigation pointent sur `#`, donc sur le
   haut de la page. À remplacer par de vraies cibles ou à retirer du `nav`.

## 4. Limites de cet audit

- Audit statique : aucun rendu, aucune vérification de contraste calculée sur
  pixels, aucun test Playwright (non installé).
- Les liens externes (47 `source_url`) n'ont pas été re-testés : le BRIEF les donne
  pour HTTP 200.
- Le comptage de balises est naïf, comme demandé : il ne remplace pas un
  validateur HTML. Aucune erreur d'imbrication n'a été détectée à la lecture.
- Les tailles sont celles des fichiers, non des transferts compressés : le taux de
  compression gzip n'a pas pu être mesuré dans cet environnement.
