# Accessibilité - page « Révolution française »

Page : `site/revolution-francaise/index.html`
Audit : 10 décembre 2026, sur la page **prévue** décrite dans `BRIEF.md`.
Correctifs CSS : `css/a11y.css`.

L'audit part de la structure prévue : un fil de 47 passages chargé par lots
(infinite scroll), une sentinelle `#sentinel`, une zone `#statut` (`aria-live`),
un bouton `#charger-plus`, des cartes de citation avec leurs sources externes.
La page n'est pas encore assemblée. Les points HTML sont à revérifier quand
`index.html` existe.

Bilan : **18 points** relevés, dont **3 bloquants**, **11 majeurs** et
**4 mineurs**. Les contrastes de texte principaux sont bons. Le rouge est le
point faible de la palette.

## 1. Méthode des contrastes

Les ratios suivent la formule WCAG 2.2. Chaque canal sRGB est linéarisé, puis
la luminance relative vaut `L = 0,2126 R + 0,7152 G + 0,0722 B`.
Le ratio vaut `(L clair + 0,05) / (L sombre + 0,05)`.

Seuils appliqués :

- texte courant (moins de 24 px) : **4,5:1** en AA, **7:1** en AAA (critère 1.4.3) ;
- grand texte (24 px et plus, ou 18,66 px gras et plus) : **3:1** en AA, **4,5:1** en AAA (critère 1.4.3) ;
- composants d'interface et objets graphiques : **3:1** (critère 1.4.11) ;
- indicateur de focus : **3:1** contre les couleurs voisines (critères 1.4.11 et 2.4.13).

## 2. Contrastes de la palette

### 2.1 Combinaisons prévues par le brief

| Usage prévu | Couleurs | Ratio | Seuil | Verdict |
|---|---|---|---|---|
| Texte principal sur fond | #F1EBE7 / #12100E | 16,07:1 | 4,5:1 (AA), 7:1 (AAA) | Dépasse AAA |
| Texte principal sur surface | #F1EBE7 / #1B1815 | 14,96:1 | 4,5:1 | Dépasse AAA |
| Texte secondaire sur fond | #B5A79B / #12100E | 8,10:1 | 4,5:1 | AAA |
| Texte secondaire sur surface | #B5A79B / #1B1815 | 7,55:1 | 4,5:1 | AAA |
| Texte clair sur aplat rouge (bouton plein) | #F1EBE7 / #B03A2E | 5,09:1 | 4,5:1 | AA |
| Rouge sur fond | #B03A2E / #12100E | 3,16:1 | 4,5:1 texte, 3:1 interface | Interface et grand texte seulement |
| Rouge sur surface | #B03A2E / #1B1815 | 2,94:1 | 3:1 (interface) | **Échoue de peu** |
| Fond sur aplat rouge | #12100E / #B03A2E | 3,16:1 | 4,5:1 | Grand texte seulement |
| Filet 14 % sur fond | #312F2C / #12100E | 1,42:1 | Aucun (décor) | Décoratif seulement |
| Filet 14 % sur surface | #393632 / #1B1815 | 1,47:1 | Aucun (décor) | Décoratif seulement |

Le filet `rgba(241,235,231,.14)` est composé ici sur le fond, ce qui donne
`#312F2C`. Il ne sert que de séparateur décoratif. Il ne doit jamais être la
seule frontière d'un contrôle.

### 2.2 Variantes proposées

| Usage | Couleur | Sur | Ratio | Verdict |
|---|---|---|---|---|
| Texte accentué | #E06A5A | fond #12100E | 5,77:1 | AA |
| Texte accentué | #E06A5A | surface #1B1815 | 5,37:1 | AA |
| Focus | #F1EBE7 | fond #12100E | 16,07:1 | AAA |
| Focus | #F1EBE7 | surface #1B1815 | 14,96:1 | AAA |
| Focus | #F1EBE7 | rouge #B03A2E | 5,09:1 | AA |

Règle : garder `#B03A2E` pour les aplats, les traits épais et le grand texte.
Utiliser `#E06A5A` pour le texte rouge de petite taille. Utiliser `#F1EBE7`
pour le contour de focus, car il reste lisible sur les trois fonds.

## 3. Structure et sémantique

### 3.1 Langue

- Poser `<html lang="fr">`. Sans cet attribut, le lecteur d'écran lit le texte
  français avec la voix anglaise.
- Poser `lang` sur une citation en langue étrangère (critère 3.1.2).
- Afficher les dates en français et les relier à `<time datetime="AAAA-MM-JJ">`.
  Quand `date_precision` n'est pas exacte, garder un texte simple
  (« vers 2017 », « avant 2016 ») au lieu d'un `datetime` complet faux.

### 3.2 Titres

Hiérarchie attendue :

```
h1  Révolution française (une seule fois, dans le hero)
h2  Le fil / Chiffres clés / Sous-thèmes (sections)
h3  Titre de chaque carte de passage
h4  Sous-titre à l'intérieur d'une carte, seulement si utile
```

- Ne pas sauter de niveau (pas de h2 vers h4).
- Ne pas utiliser un titre pour styler. Les étiquettes et les chips restent
  des `<p>` ou des listes.
- Le titre d'une carte doit être explicite : source datée ou idée du passage,
  jamais « Voir plus ».
- Le `<title>` de la page est unique et descriptif.

### 3.3 Repères et contenu

- `<header>`, `<main>` unique, `<footer>`. Si la page a plusieurs `<nav>`,
  leur donner un `aria-label` distinct.
- Chaque passage est un `<article>` avec un titre `h3`.
- La citation est un `<blockquote>` et la source un `<cite>` suivi du lien.
- L'illustration a un `alt` descriptif, ou `alt=""` si elle est purement
  décorative (critère 1.1.1).
- Les marqueurs historiques sont une liste non ordonnée, pas une suite de
  `<div>`.

### 3.4 Lien d'évitement

Premier élément focusable de la page :

```html
<a class="rev-skip" href="#contenu">Aller au contenu</a>
...
<main id="contenu" tabindex="-1">
```

- Le lien est caché au repos et visible au focus. `a11y.css` fournit ce style.
- La cible existe et reçoit le focus (`tabindex="-1"`).
- Ne pas mettre `display: none` sur le lien.

### 3.5 Liens externes

- Le texte du lien décrit la destination. Éviter « ici », « lire la suite »,
  ou une URL brute.
- Un lien ouvert dans un nouvel onglet prévient l'utilisateur :
  `<a href="…" target="_blank" rel="noopener">Titre de la source<span class="rev-sr-only"> (nouvel onglet)</span></a>`.
  Une mention visible convient aussi.
- Ne pas signaler un lien par la couleur seule (critère 1.4.1). Souligner les
  liens dans le corps du texte.
- L'icône externe, si elle existe, est décorative (`aria-hidden="true"`) ou
  porte le même texte de remplacement.

## 4. Focus et clavier

- Ne jamais écrire `outline: none` sans contour de remplacement.
- Contour recommandé : `outline: 3px solid #F1EBE7; outline-offset: 2px`
  sur `:focus-visible`. `a11y.css` l'applique.
- L'ordre de focus suit l'ordre du DOM. Pas de `tabindex` positif.
- Tous les contrôles sont utilisables au clavier : bouton, chips si elles
  filtrent, liens, repliables.
- Le contenu chargé reste atteignable par Tab, après le dernier élément déjà
  présent, jamais avant.
- Vérifier que le focus n'est pas caché par un élément fixe (critère 2.4.11).

## 5. Chargement infini et zone aria-live

Modèle recommandé :

```html
<p id="statut" role="status" aria-live="polite" aria-atomic="true"></p>
<div id="fil"></div>
<div id="sentinel" aria-hidden="true"></div>
<button id="charger-plus" type="button" aria-controls="fil">Charger 10 passages de plus</button>
```

Règles :

- `#statut` annonce chaque lot une seule fois : « 10 passages ajoutés. 20 sur 47. »
  Puis à la fin : « Fin du fil. 47 passages sur 47. »
- Garder `aria-live="polite"`. Un `role="alert"` interrompt la lecture en cours.
- Ne pas englober le fil entier dans la zone live. Seul le message est annoncé.
- **Aucun vol de focus** : ne pas appeler `focus()` sur une carte nouvelle.
  Insérer les cartes à la suite, sans déplacer le focus ni la position de
  défilement.
- `#sentinel` est vide, sans `tabindex`, et `aria-hidden="true"`. Sa
  visibilité déclenche le chargement, pas le focus.
- Ne pas faire défiler la page automatiquement.
- Verrouiller le chargement pendant une requête. Deux observateurs ne doivent
  pas produire deux lots.
- En cas d'échec, annoncer poliment : « Le chargement a échoué. Réessayez. »
  Garder le bouton actif.
- Si JavaScript est indisponible, afficher un message `<noscript>` utile.

### 5.1 Bouton charger-plus

- Libellé explicite, par exemple « Charger 10 passages de plus ». Le chiffre
  vient des données, pas d'une supposition.
- `aria-controls="fil"` relie le bouton au fil.
- Pendant le chargement : changer le texte (« Chargement… ») et annoncer
  l'état. Ne pas laisser un bouton muet ou désactivé sans explication.
- Le bouton ne disparaît pas après usage. Il reste le moyen de charger sans
  défilement automatique.
- Garder le focus sur le bouton après le lot, ou ne pas toucher au focus.

### 5.2 Contrôle du défilement infini

Le chargement automatique doit pouvoir s'arrêter (critère 2.2.2) :
bouton ou case « Charger automatiquement » cochée par défaut, et bouton
manuel toujours disponible. Le défilement ne doit pas piéger l'utilisateur
en bas de page.

## 6. Zoom, adaptation et mouvement

### 6.1 Zoom 200 % et reflow

- Tester le zoom navigateur à 200 % et le zoom texte seul.
- Aucun contenu ne disparaît (critère 1.4.4). Éviter les hauteurs fixes et
  `overflow: hidden` sur les textes.
- À 320 px de large (équivalent 400 % sur 1280 px), la page tient sans
  défilement horizontal (critère 1.4.10). Les cartes passent en une colonne.
- `overflow-x: clip` seulement sur un conteneur décoratif. Sur `body` ou
  `main`, il peut couper du texte zoomé sans barre de défilement : c'est un
  échec silencieux.
- Utiliser des unités relatives (`rem`, `ch`, `%`) pour les tailles de texte.
- Les longues URL de source passent à la ligne : `overflow-wrap: anywhere`.

### 6.2 Taille des cibles

- Minimum 24 × 24 px pour chaque contrôle (critère 2.5.8, AA).
- 44 × 44 px recommandé (critère 2.5.5, AAA).
- Les liens dans une phrase sont exemptés. Les chips, boutons, liens de source
  et liens de pied de page ne le sont pas.
- `a11y.css` impose `min-width` et `min-height` de 24 px aux contrôles connus.

### 6.3 Mouvement réduit

- Respecter `prefers-reduced-motion: reduce` : couper transitions, animations
  et défilement fluide.
- Le contenu doit rester visible quand l'animation est coupée. Ne pas coder
  `opacity: 0` comme état initial si seule l'animation le rend visible.
  C'est corrigé par le media query de `a11y.css` pour les durées, pas pour
  une opacité initiale écrite en dur : la page doit prévoir ce cas.
- Aucun parallaxe, aucun défilement automatique, aucune animation en boucle.

## 7. Tableau des problèmes

Gravité : **Bloquant** = empêche une partie des utilisateurs d'utiliser la page ;
**Majeur** = non-conformité AA ou gêne forte ; **Mineur** = AAA, confort ou dette
de qualité.

| Problème | Gravité | Correction | Critère WCAG |
|---|---|---|---|
| Le rouge #B03A2E sert de texte fin sur le fond (3,16:1) et sur la surface (2,94:1). | Majeur | Réserver #B03A2E aux aplats, traits et grands textes. Passer le texte accentué à #E06A5A (5,77:1 et 5,37:1). | 1.4.3 (AA) |
| Le rouge sur la surface #1B1815 n'atteint pas 3:1 (2,94:1). | Majeur | Ajouter un contour clair quand le rouge est le seul repère d'un composant posé sur une carte, ou éclaircir la teinte. | 1.4.11 (AA) |
| Le filet rgba(241,235,231,.14) donne 1,42:1. | Mineur | Le garder décoratif. Ne jamais l'utiliser comme seule frontière d'un champ, d'un bouton ou d'une carte interactive. | 1.4.11 (AA) |
| Les liens externes s'ouvrent dans un nouvel onglet sans avertissement. | Majeur | Ajouter « (nouvel onglet) » en visible ou avec .rev-sr-only, et rel="noopener". | 3.2.5 (AAA), 2.4.4 (A) |
| Le chargement infini n'annonce rien aux lecteurs d'écran. | Bloquant | #statut en role="status", aria-live="polite", aria-atomic="true". Annoncer chaque lot et la fin. | 4.1.3 (AA), 2.2.2 (A) |
| Risque de vol de focus quand les cartes arrivent. | Bloquant | Ne jamais appeler focus() sur le nouveau contenu. Insérer les cartes à la suite. Garder le défilement. | 2.4.3 (A), 1.3.2 (A) |
| Le chargement automatique ne peut pas être arrêté. | Majeur | Laisser #charger-plus disponible et ajouter un arrêt du chargement automatique. | 2.2.2 (A) |
| Le bouton #charger-plus a un libellé vague, change sans annonce ou disparaît. | Majeur | Libellé explicite et chiffré, aria-controls="fil", état de chargement annoncé, bouton conservé. | 2.4.4 (A), 4.1.2 (A) |
| Aucun lien d'évitement. | Majeur | Premier élément focusable : « Aller au contenu » vers <main id="contenu" tabindex="-1">. | 2.4.1 (A) |
| Sauts de niveaux de titres, ou cartes sans titre. | Majeur | Un seul h1, h2 par section, h3 par carte, sans saut de niveau. | 1.3.1 (A), 2.4.6 (AA) |
| Contour de focus supprimé ou invisible sur le rouge. | Bloquant | :focus-visible avec contour 3 px #F1EBE7 et décalage 2 px. | 2.4.7 (AA), 1.4.11 (AA) |
| overflow-x: clip sur le contenu principal masque du texte à 200 %. | Majeur | Réserver clip aux décors. Tester à 200 % et à 320 px. | 1.4.4 (AA), 1.4.10 (AA) |
| Chips et liens de source plus petits que 24 × 24 px. | Majeur | min-width et min-height de 24 px, espacement suffisant, 44 px si possible. | 2.5.8 (AA), 2.5.5 (AAA) |
| lang="fr" absent, ou citation étrangère non balisée. | Majeur | <html lang="fr"> et lang sur les citations étrangères. | 3.1.1 (A), 3.1.2 (AA) |
| Animations et défilement fluide sans prefers-reduced-motion. | Mineur | Media query qui coupe animations et défilement fluide. | 2.3.3 (AAA), 2.2.2 (A) |
| Illustration sans alternative textuelle. | Majeur | alt descriptif, ou alt="" si elle est décorative. | 1.1.1 (A) |
| La zone #statut est en role="alert" ou répète chaque message. | Mineur | aria-live="polite", un message court par lot, pas de doublon. | 4.1.3 (AA) |
| La citation et sa source ne sont pas reliées sémantiquement. | Mineur | <blockquote> pour la citation, <cite> et lien pour la source. | 1.3.1 (A) |

## 8. Vérifications manuelles

À faire quand la page est assemblée :

- [ ] Tab depuis le début : le lien d'évitement apparaît en premier et amène au contenu.
- [ ] Contour de focus visible sur le fond, sur la surface et sur le bouton rouge.
- [ ] Descendre jusqu'au chargement : aucun saut de focus, aucun saut de défilement.
- [ ] Lecteur d'écran (NVDA ou VoiceOver) : chaque lot est annoncé une fois, puis la fin.
- [ ] Bouton charger-plus : utilisable seul, libellé clair, état de chargement annoncé.
- [ ] Liens externes : intitulé compréhensible, nouvel onglet signalé.
- [ ] Zoom 200 % : tout le texte reste lisible, rien n'est coupé.
- [ ] Fenêtre de 320 px : pas de défilement horizontal.
- [ ] Émulation prefers-reduced-motion : plus d'animation, contenu visible.
- [ ] Contrôles : taille d'au moins 24 × 24 px.
- [ ] Contraste des textes rouges de petite taille.

Outils automatiques (axe, Lighthouse, validateur W3C) : utiles en complément.
Ils ne remplacent pas le test clavier et le test lecteur d'écran.

## 9. Portée de a11y.css

`css/a11y.css` contient seulement des correctifs :

| Règle | Correction |
|---|---|
| .rev-sr-only | Masquage visuel, contenu lu par les technologies d'assistance. |
| .rev-skip | Lien d'évitement caché, visible au focus. |
| :focus-visible | Contour 3 px #F1EBE7, décalage 2 px, repli pour les anciens navigateurs. |
| Cibles 24 px | #charger-plus, .rev-chip, summary, liens de sommaire et de pied de page. |
| .rev-sommaire, details | Sommaire et blocs repliables lisibles et focusables. |
| prefers-reduced-motion | Coupe animations, transitions et défilement fluide. |

`a11y.css` ne corrige pas : les contrastes de texte, la structure HTML,
l'ordre du DOM, les messages `aria-live` et les attributs `lang`. Ces points
se règlent dans `index.html`, `css/tokens.css` et `js/infinite-scroll.js`.

## 10. Limites

- La page n'est pas encore construite : l'audit s'appuie sur le brief et les
  conventions, pas sur le rendu final.
- Les ratios viennent des couleurs hexadécimales du brief. Si `tokens.css`
  change une couleur, il faut recalculer.
- Aucun test lecteur d'écran n'a été exécuté dans cette passe.