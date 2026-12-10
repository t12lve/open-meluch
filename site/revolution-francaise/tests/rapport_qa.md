# Rapport QA - page « Révolution française »

Date : 10 décembre 2026, 23 h 09 (heure locale).
Périmètre : `site/revolution-francaise/`. Auteur : agent QA (tests seulement).

## 1. Résultat

Le test `tests/page.spec.mjs` passe : 11 vérifications, 0 échec, code de sortie 0.

| Vérification | Résultat |
| --- | --- |
| index.html servi (HTTP 200) | ok |
| premier lot de cartes au chargement | ok, 8 cartes |
| défilement jusqu'à `#sentinel` | ok, 8 → 16 cartes |
| lien http sur chaque carte | ok |
| `data-id` sur chaque carte | ok |
| `data-id` uniques | ok |
| texte de carte non vide | ok |
| image du héros chargée | ok, 384 px, `illustration-800.png` |
| pas de débordement horizontal à 1280 px | ok, 0 px |
| pas de débordement horizontal à 390 px | ok, 0 px |
| aucune erreur console ni `pageerror` | ok |

Version testée (SHA-256, 12 premiers caractères). Les fichiers sont restés stables pendant le passage.

- `index.html` C07A7880E9A2
- `css/page.css` 5D650839E5C5
- `css/responsive.css` 3DD8E1507D30
- `css/a11y.css` E84D6F6E3EB1
- `css/tokens.css` 8B969F752690
- `js/infinite-scroll.js` 139976045D91

Contrôles complémentaires, hors test officiel :

- fil complet : 47 cartes, 47 `data-id` uniques, statut « fin du fil ».
- 5 cartes sans date, ce qui correspond aux 5 passages sans date du corpus.
- bloc `#passages-data` identique à `data/passages.json` (47 objets, comparaison profonde).
- aucune requête HTTP en erreur, aucun 404.
- focus clavier visible : contour 3 px, couleur `rgb(217, 138, 122)`, décalage 2 px.
- `prefers-reduced-motion: reduce` : les cartes restent visibles, opacité 1.
- pas de débordement horizontal à 390, 768 et 1280 px.

## 2. Environnement et installation

- Node v26.13.0, npm 11.20.0, Python 3.12.10, Windows / PowerShell.
- Réseau disponible : l'installation a réussi.
- `npm i -D playwright` : 2 paquets, 3 s. Version installée : 1.66.0.
- `npx playwright install chromium` : Chrome for Testing 160.0.8195.19 (314 Mio) et Chrome Headless Shell (126 Mio).

Fichiers npm créés dans `site/revolution-francaise/` (hors de ma zone de texte, autorisés par la mission) :

- `package.json` (créé par npm, puis complété : nom, `private`, script `test`)
- `package-lock.json`
- `node_modules/` (Playwright)
- Les navigateurs sont hors projet : `C:\Users\t12lve\AppData\Local\ms-playwright\chromium-1259\`.

Exécution : `cd site/revolution-francaise && npm test`.

## 3. Bugs du test corrigés

Le test ne modifie pas la page. Quatre défauts du test ont été corrigés.

### T1 - Mauvais attribut pour l'identifiant de carte (gravité haute)

Le test lisait `carte.id`. Le contrat de nommage impose `data-id`. Les 16 cartes échouaient à la vérification « chaque carte a un id ».
Correctif : `carte.dataset.id`. La vérification d'unicité est devenue réelle ; avant, elle passait à vide.

### T2 - Message d'erreur console sans URL (gravité moyenne)

Le test signalait « Failed to load resource » sans l'URL fautive. Le diagnostic était impossible.
Correctif : l'URL de `message.location()` est ajoutée au message.

### T3 - Captures prises avec un décalage horizontal (gravité moyenne)

`scrollIntoView()` déplaçait la page latéralement quand un bloc dépassait la largeur du viewport. Les captures montraient du texte coupé à gauche, ce qui donnait un faux bug de mise en page.
Correctif : remise à zéro de `scrollX` et de `scrollY` avant chaque capture.

### T4 - Mauvaise racine d'exécution (gravité moyenne)

L'en-tête indiquait `node tests/page.spec.mjs` depuis la racine du projet. Lancé de là, le test ne trouve pas Playwright, affiche un message et sort avec le code 0 : il ne teste rien et paraît vert.
Correctif : l'en-tête indique le dossier du site, et `npm test` est défini à cet endroit.

### Vérifications ajoutées

- Image du héros réellement chargée : `naturalWidth > 0`. Une variante absente du `srcset` casse l'image sans erreur visible.
- Aucun débordement horizontal à 1280 px et à 390 px, avec la liste des blocs fautifs.

## 4. Bugs de page observés

### P1 - `srcset` citait une variante absente : image du héros cassée (gravité haute, résolu)

Constat à 23 h 04 : le `srcset` citait `img/illustration-480.png`, absent du dossier. Chromium choisissait cette variante, recevait un 404, et l'image du héros avait `naturalWidth = 0` : elle ne s'affichait pas. Une erreur console s'ajoutait.
Correctif appliqué par un autre agent pendant la QA (23 h 02 - 23 h 05) : le `srcset` cite maintenant 800, 1200 et 1500 w, les trois fichiers présents.
Le test garde la non-régression.

### P2 - Débordement horizontal de la page (gravité haute, résolu)

Constat à 23 h 06 : excédent de 96 px à 1280 px et de 39 px à 390 px.
Cause : `.rev-feed` portait `inline-size: 100%` et `padding-inline: 48px` (19,5 px en mobile) avec `box-sizing: content-box`. Aucun `*, *::before, *::after { box-sizing: border-box }` n'existait dans les quatre feuilles.
Effet : contenu coupé à droite, et `scrollIntoView()` décalait la page vers la gauche (voir T3).
Correctif appliqué par un autre agent à 23 h 07 : `css/page.css` ligne 16 contient désormais le reset `box-sizing`. Le test garde la non-régression.

### P3 - En-tête et blocs de pied de page sans style (gravité moyenne, ouvert)

24 classes `rev-` du HTML ou du JS n'ont aucune règle CSS :

`.rev-header`, `.rev-marque`, `.rev-nav`, `.rev-nav__liste`, `.rev-nav__item`, `.rev-nav__lien`,
`.rev-main`, `.rev-hero__texte`, `.rev-hero__img`,
`.rev-footer__grille`, `.rev-footer__bloc`, `.rev-footer__titre`, `.rev-footer__donnees`, `.rev-footer__lien`,
`.rev-card__date`, `.rev-card__type`, `.rev-card__lien`, `.rev-card__icone`,
`.rev-fil`, `.rev-sentinel`, `.rev-statut`, `.rev-noscript`, `.rev-page`, `.rev-hero__portrait`.

Effets visibles (voir `tests/shots/capture-entete.png`, `page-desktop.png`, `page-mobile.png`) :

- la navigation affiche des puces de liste (`list-style-type: disc`, retrait 40 px) ;
- les deux liens sont empilés au lieu d'être alignés ;
- la marque « OPEN MÉLUCHE » touche le bord haut-gauche (0, 0), alors que le contenu commence à 88 px ;
- aucune séparation entre l'en-tête et le héros ;
- les blocs du pied de page n'ont ni colonnes ni hiérarchie de titres.

Correctif proposé, à appliquer par le propriétaire de `css/page.css` ou de `css/responsive.css` :

```css
.rev-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--s-4, 1rem);
  padding: var(--s-4, 1rem) clamp(1.25rem, 5vw, 3rem);
  border-block-end: 1px solid rgba(241, 235, 231, .14);
}
.rev-nav__liste { display: flex; gap: var(--s-4, 1rem); margin: 0; padding: 0; list-style: none; }
.rev-marque, .rev-nav__lien { text-decoration: none; }
```

### P4 - Sélecteurs CSS sans cible (gravité faible, ouvert)

Cinq sélecteurs ne correspondent à aucun élément : `.rev-hero__etiquette`, `.rev-hero__intro`, `.rev-footer__contenu`, `.rev-sr-only`, `.rev-sommaire`.
Cause probable : renommage du HTML non répercuté dans les feuilles.
Effet : la mise en forme prévue pour l'introduction du héros et pour le conteneur du pied de page ne s'applique jamais.
Correctif : aligner les noms sur le HTML actuel, ou supprimer les règles mortes.

### Observation sur la concurrence

La page a changé six fois pendant la QA (`index.html` 23 h 02 et 23 h 05, `tokens.css` 23 h 04, `responsive.css` 23 h 05 et 23 h 09, `page.css` 23 h 07). Les constats ci-dessus sont horodatés. Un passage après gel de l'intégration est nécessaire.

## 5. Captures produites

Dans `tests/shots/` :

- `page-desktop.png` : page à 1280 × 800, produite par le test.
- `page-mobile.png` : page à 390 × 844, produite par le test.
- `capture-entete.png` : en-tête à 3× (preuve P3).
- `capture-carte.png` : une carte à 2× (texte, méta, jeton, lien).
- `capture-pied-de-page.png` : fin du fil et pied de page à 1280 px.

## 6. Limites

- Un seul moteur : Chromium. Firefox et WebKit ne sont pas testés.
- Le contraste n'est pas mesuré automatiquement. `css/tokens.css` documente les rapports calculés (accent sur fond : 2,94:1, décoratif seulement).
- Les 47 URL de source ne sont pas ouvertes (aucun test réseau sortant).
- Le test officiel s'arrête au deuxième lot. L'épuisement complet du fil a été vérifié à part, pas dans le test.
- `tests/valider_page.py` n'a pas été lancé : il appartient à un autre agent.
- La page évolue encore. Les résultats valent pour les empreintes du § 1.

## 7. Recommandations

1. Lancer `npm test` après chaque modification de `index.html`, de `css/` ou de `js/`.
2. Ajouter au test trois contrôles utiles :
   - épuisement du fil jusqu'aux 47 cartes, puis vérification de `#statut` = « fin du fil » ;
   - égalité profonde entre `#passages-data` et `data/passages.json` ;
   - existence des fichiers cités par chaque `srcset`.
3. Ajouter un contrôle `prefers-reduced-motion` : aucune carte ne doit rester à l'opacité 0.
4. Corriger P3 avant la livraison : l'en-tête est la première chose visible et il est aujourd'hui non stylé.
5. Ne pas lancer la QA pendant une écriture concurrente : figer `index.html` et `css/` d'abord, puis relancer le test.

## 8. Fichiers écrits

- `tests/page.spec.mjs` : test corrigé et complété.
- `tests/rapport_qa.md` : ce rapport.
- `tests/shots/` : cinq captures.
- `package.json`, `package-lock.json`, `node_modules/` : installation npm (voir § 2).

Aucun fichier de `index.html`, `css/`, `js/`, `data/` ou `docs/` n'a été modifié.