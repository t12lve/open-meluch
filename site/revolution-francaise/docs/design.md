# Direction artistique - Page « Révolution française »

Ce document fixe l'intention visuelle de la page. Il ne contient pas de code.
Les agents HTML, styles, composants et tests le lisent avant de produire leur lot.
La direction imposée par le BRIEF fait foi en cas de doute.

## 1. Lecture de l'image et de la palette

`illustration.png` est un portrait illustré carré de 1500 × 1500 pixels, à la racine du projet.
L'image ne se modifie pas. L'agent image produit des variantes redimensionnées dans `img/`.

L'analyse de la palette donne trois familles :

- des noirs d'encre très chauds : #020405, #06090B, #161312, #292927 ;
- des tons de peau et de papier : #CBAF9C, #BE9B88, #AB9482, #997A67 ;
- des bruns profonds et des blancs cassés : #735949, #573D33, #DBCCC1, #FFFFFF.

Lecture :

- L'image est presque monochrome chaude. Elle ne contient pas de rouge saturé.
- Le fond sombre s'accorde avec le fond encre de la page, #12100E. Il n'y a pas de rupture entre l'image et la page.
- Les valeurs claires portent le visage et les matières. Le texte #F1EBE7 prend le relais autour de l'image.
- L'accent rouge #B03A2E ne vient pas de l'image. C'est une couleur d'édition, réservée aux marques, aux filets et aux états actifs. Cette séparation empêche le rouge de devenir une décoration.

L'image s'affiche entière. On ne la recadre pas sur le visage, on ne la teinte pas et on ne l'utilise jamais comme fond de texte.
On la traite comme une planche d'archive : cadre fin, légende courte, marge généreuse.

Palette de la page :

- fond : #12100E ;
- surface : #1B1815 ;
- texte : #F1EBE7 ;
- texte secondaire : #B5A79B ;
- accent : #B03A2E ;
- filet : rgba(241,235,231,.14).

La surface #1B1815 sert à la barre haute et au colophon. Elle ne sert pas de fond à chaque carte : une seule surface à la fois.
Contraste : le texte secondaire atteint environ 8:1 sur le fond. Le rouge atteint environ 3:1. Le rouge ne porte donc jamais de texte courant. Il marque un filet, un état, un mot très grand, ou rien.

## 2. Concept

**« Un fil d'archives vivant. »**

- *Archives* : chaque passage est daté, relié à une source et affiché verbatim. Le design montre la provenance à côté du texte, pas dans une note cachée.
- *Vivant* : le fil se déroule en continu, dans l'ordre chronologique. On lit un registre qui se déploie, pas une campagne qui assène.

La page est un instrument de lecture et de vérification. Chaque choix visuel sert soit la lecture, soit la preuve.
Si un élément ne sert ni l'une ni l'autre, il disparaît.
Le ton est éditorial et calme. Il n'y a ni urgence, ni appel à l'action, ni promesse.

## 3. Grille et composition

### Conteneur

- Une seule colonne centrale. Largeur cible : 720 à 760 pixels, soit 66 à 72 caractères.
- Marge latérale minimale : 24 pixels sur mobile, puis elle grandit avec l'écran.
- Sur grand écran, une gouttière de 140 à 180 pixels à gauche reçoit la date et la source, en regard de la citation.
- Sous 900 pixels, la gouttière disparaît. Les métadonnées passent au-dessus de la citation, dans l'ordre de lecture.
- Le bloc d'ouverture peut déborder à droite pour l'image. Le texte reste aligné sur la colonne.

### Colonne de lecture

- Une seule colonne de texte long. Jamais deux colonnes pour le corps.
- La citation est le contenu principal. Les métadonnées sont secondaires et plus petites.
- Aucun panneau latéral permanent, aucun sommaire flottant, aucun chat.

### Rythme vertical

- Unité de base : 8 points. Tous les espacements sont des multiples de 8.
- Interligne de citation : 28 à 30 points.
- Espace entre deux passages : 56 points environ.
- Espace à l'intérieur d'une carte : 16 points entre les blocs courts, 24 avant la citation.
- Les filets horizontaux séparent les entrées. Les boîtes ne séparent rien.

### Structure de la page

1. Barre haute fine : nom de la page, lien vers le fil, rien d'autre.
2. Ouverture : titre, ligne de contexte, image, chiffres.
3. Fil : 47 passages, chargés par lots.
4. Sentinelle discrète, puis fin du fil.
5. Colophon : sources, mention du corpus, licence.
6. Pied de page sobre.

Aucun débordement horizontal, aucune zone de défilement imbriquée, aucun carrousel.

## 4. Hiérarchie et échelle typographique

Deux familles seulement. Aucune police téléchargée.

- **Serif d'État** : Iowan Old Style, Palatino Linotype, Georgia, serif.
  Elle porte les titres et les citations. C'est la voix du texte déclaré, imprimé, conservé. La citation étant verbatim, le serif signale un texte à lire, pas une interface à balayer.
- **Sans de service** : Segoe UI, system-ui.
  Elle porte les dates, les sources, les marqueurs, les chiffres, la navigation et les statuts. Elle est neutre et lisible en petit corps. C'est la voix du service, pas celle de l'auteur.

### Échelle

Taille de base : 17 pixels sur mobile, 18 sur grand écran. Jamais moins de 13 pixels pour un texte utile.

| Rôle | Famille | Taille relative | Interligne |
| --- | --- | --- | --- |
| Titre de page | serif | 2,4 × base | 1,1 |
| Titre de section | serif | 1,5 × base | 1,2 |
| Citation | serif | 1,05 à 1,15 × base | 1,65 |
| Date et source | sans | 0,8 × base | 1,4 |
| Marqueur | sans | 0,75 × base | 1,3 |
| Chiffre du bandeau | serif | 1,4 × base | 1,1 |
| Libellé du chiffre | sans | 0,75 × base | 1,3 |
| Statut | sans | 0,8 × base | 1,4 |

### Règles

- Une seule graisse serif : regular. Deux graisses sans au maximum : regular et semibold.
- L'italique sert aux titres d'œuvres citées. Jamais à un paragraphe entier.
- Les étiquettes s'écrivent en casse de phrase, comme une phrase. Jamais en capitales espacées.
- La citation s'affiche verbatim, sans guillemets ajoutés. Le bloc et la source suffisent à l'identifier.
- Espacement français : espace fine avant deux-points, point-virgule, point d'interrogation et d'exclamation ; guillemets français pour les titres.
- Chiffres tabulaires pour les dates et les compteurs.
- Longueur de ligne : 60 à 72 caractères.
- Pas de titres centrés. Tout commence au même bord.

## 5. Trois moments forts

### Le héros

Le héros est un frontispice, pas une bannière.

- Un filet rouge court, puis le titre « Révolution française » en serif.
- Une ligne de contexte : « 47 passages du corpus public d'Open Méluche, de 2009 à 2026. »
- L'image, en planche carrée de 280 à 360 pixels sur grand écran, pleine largeur mais plafonnée sur mobile, avec une légende d'une ligne.
- Une ligne de chiffres calculés depuis les données : 47 passages, 11 543 mots, 6 types de sources. Les chiffres viennent de `stats.json`, jamais du dessin.
- Un repère de lecture : « Le fil commence en dessous. »

Aucun bouton d'appel à l'action. Aucune flèche qui rebondit. Le héros n'occupe pas tout l'écran : la première carte pointe sous la ligne de flottaison.

### La première carte

La première carte n'a aucun privilège visuel. Elle commence le fil et prouve le gabarit.

Anatomie, dans cet ordre :

1. Filet horizontal fin.
2. Date, en sans, chiffres tabulaires, avec la précision de date.
3. Source : type de source, puis titre, puis lien.
4. Citation en serif, verbatim.
5. Marqueurs historiques, en petits blocs sans, casse de phrase.
6. Vérification, en texte secondaire, avec son lien.

- Le premier passage du fichier cite 1793 et la Déclaration des droits. La page n'invente rien : elle affiche ce passage comme les autres.
- La citation longue (jusqu'à 391 mots) reste lisible dans le fil. Si un repli est nécessaire, le bouton dit combien de mots restent. Jamais de troncature muette.
- Aucun avatar, aucune photo d'auteur, aucune rangée de boutons de partage. Une ancre discrète suffit.
- Une carte n'est pas une carte : c'est une entrée de registre. Filet, texte, espace. Pas de boîte.

### La fin du fil

La fin est un vrai état, pas un spinner sans fin.

- Après le 47e passage : un filet, puis « Fin du fil » en serif.
- Une ligne factuelle : « 47 passages, 11 543 mots, du 29 octobre 2009 au 5 décembre 2026. » Ces valeurs sont calculées.
- Une phrase de provenance : « Tout texte affiché vient de `data/passages.json`, verbatim. »
- La liste des domaines de source, avec leurs liens.
- Un renvoi au README pour la méthode et à la licence du corpus.
- Le colophon reprend la capture de surface #1B1815. Il est calme et ne vend rien.

État d'erreur : un message clair, une action « Réessayer », et la mention de la source locale. Pas de squelette qui scintille indéfiniment.
État vide : une phrase qui dit qu'aucun passage n'est disponible, et pourquoi.

## 6. Mouvement et micro-interactions

Principe : le mouvement confirme une action. Il ne se produit jamais.

- Seuls `transform` et `opacity` s'animent. Jamais la couleur, la taille, l'espacement, le filtre ou la hauteur.
- Durées : 120 à 240 millisecondes. Sortie rapide, entrée douce.
- Entrée d'une carte : opacité de 0 à 1, translation verticale de 8 pixels vers 0, une seule fois. Décalage de 30 millisecondes au maximum entre deux cartes d'un même lot, plafonné à 150 millisecondes.
- Survol d'un lien : opacité à 0,8 et translation de 1 pixel. Le changement de couleur est instantané, jamais animé.
- Focus clavier : anneau visible, décalé, jamais supprimé.
- Sentinelle : un texte « Chargement des passages suivants » et une règle d'opacité lente. Rien de clignotant.
- La préférence `prefers-reduced-motion` supprime toutes les translations et tous les décalages. L'opacité passe directement à l'état final. Le contenu reste complet.

Interdits :

- parallaxe, scroll-jacking, défilement horizontal animé ;
- texte qui s'écrit lettre par lettre ;
- compteurs qui s'incrémentent ;
- rebonds à ressort, agrandissement au survol supérieur à 2 % ;
- animation de l'illustration, boucle décorative, durée de plus de 300 millisecondes.

## 7. Do et Don't

### Do

- Laisser le texte dominer. L'espace vide est un matériau, pas un défaut.
- Garder un seul accent rouge visible à la fois.
- Aligner les dates, les chiffres et les filets sur la même colonne.
- Afficher la provenance à côté de chaque passage.
- Préférer un filet à une boîte, et une phrase à une icône.
- Écrire les étiquettes en casse de phrase.
- Vérifier chaque état : chargement, suite chargée, fin, erreur, vide.
- Tester à 320, 768 et 1440 pixels, au zoom 200 %, au clavier et avec réduction des animations.
- Vérifier les contrastes avant de valider une couleur.
- Utiliser les données du corpus pour tous les chiffres.

### Don't

- Pas de texte posé sur l'image.
- Pas de rouge en fond plein, ni en petit texte.
- Pas d'animation qui boucle sans fin.
- Pas de troncature muette.
- Pas d'ombre portée sur chaque carte.
- Pas de titre centré.
- Pas de typographie décorative gratuite.

## 8. Ce qui ne doit jamais apparaître

Ces signaux trahissent une page générée sans direction. Aucun d'eux n'entre dans ce projet.

Signatures visuelles :

- dégradés violet-bleu, ou tout dégradé décoratif ;
- eyebrows en capitales espacées au-dessus des titres ;
- emojis utilisés comme icônes ;
- glow, néon, halos, ombres colorées ;
- cartes dans des cartes ;
- verre dépoli, flou d'arrière-plan, effet glassmorphism ;
- texte en dégradé ;
- blobs et sphères 3D flottantes ;
- coins arrondis partout en pilule ;
- bordure animée en dégradé ;
- illustration lisse « générée par IA », avec membres en trop ou mains fausses ;
- marquee, carrousel, parallaxe, scroll-jacking ;
- squelettes de chargement qui scintillent indéfiniment ;
- pop-up newsletter, modale cookie, bannière collante ;
- lecture audio ou vidéo automatique ;
- faux terminal, faux tableau de bord, fausse frise de processus ;
- statistiques inventées ou compteurs animés qui mentent ;
- badges « Propulsé par l'IA » ;
- lorem ipsum.

Atteintes au contenu :

- citation reformulée, complétée ou tronquée sans mention ;
- source masquée derrière une infobulle seulement ;
- date inventée ou précision de date effacée ;
- marqueur historique ajouté à la main ;
- chiffre écrit en dur alors qu'il se calcule ;
- passage présenté comme un texte de campagne.

## 9. Critère final

La page est réussie si un lecteur peut, sans effort, comprendre ce qu'il lit en dix secondes, lire 10 passages de suite sans fatigue, retrouver la source et la date de chaque passage, distinguer ce qui est cité de ce qui est interface, et vérifier les chiffres dans les fichiers de données. Si un effet ne sert aucun de ces cinq points, il est supprimé.
