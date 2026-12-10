# Critique adversariale - page « Révolution française »

Relecture **avant intégration** de la page décrite dans `BRIEF.md`.
Aucun fichier du projet n'est modifié : ce document est le seul livrable.

Sources lues :

- `BRIEF.md` (spécification de la page)
- `data/passages.json` (47 passages, fichier complet)
- `illustration.png` et `img/` (en-têtes et poids mesurés)
- `img/README.md` (rôles des variantes)

Tous les chiffres cités ci-dessous ont été mesurés sur ces fichiers le 2026-12-10.
Les tests supposent que la commande est lancée depuis `site/revolution-francaise/`.

Priorités : **P0** = à corriger avant publication (mensonge possible au lecteur),
**P1** = majeur (expérience ou preuve dégradée), **P2** = mineur.

---

## 1. Données

### R01 · Citation fantôme : `quote` est nul dans les 47 passages · P1

**Risque.** Le schéma annoncé dans le BRIEF contient un champ `quote`. Une carte
écrite d'après ce schéma peut afficher `null`, une citation vide ou masquer le
texte principal.

**Pourquoi ici.** `"quote": null` dans les 47 objets, sans exception. Le texte
réel est dans `claim`. Un gabarit `${p.quote}` produit la chaîne « null » à
l'écran.

**Test.**
```powershell
python -c "import json;d=json.load(open('data/passages.json',encoding='utf-8'));print(sum(1 for p in d if p.get('quote') is None))"
```
Attendu : `47`. Puis ouvrir la page et inspecter une carte YouTube, une carte
programme et la carte X. Échec si « null », « undefined » ou une zone de citation
vide apparaît, ou si `claim` n'est pas lisible en entier.

### R02 · Cinq passages sans date cassent le tri et la période affichée · P1

**Risque.** Affichage de « Invalid Date », de 1970, ou tri instable. La période
annoncée « 2009-10-29 → 2026-12-05 » omet 5 passages non datés.

**Pourquoi ici.** Les 5 passages de type `programme` (positions 42 à 46 du
fichier) ont `date: null` et `date_precision: null`. `new Date(null)` donne le
1er janvier 1970 ; `new Date(undefined)` donne « Invalid Date ».

**Test.**
```powershell
python -c "import json;d=json.load(open('data/passages.json',encoding='utf-8'));print([(p['id'][:8],p['source_title'][:40]) for p in d if not p['date']])"
```
Attendu : 5 entrées, toutes `programme`. Sur la page, retrouver ces 5 cartes :
la date doit être « date non précisée » (ou un équivalent propre), jamais 1970,
jamais une date inventée. Vérifier leur position dans le fil trié : elles ne
doivent pas apparaître en tête ni à la fin comme si elles étaient de 1970.

### R03 · `speaker` a deux valeurs : le hero attribue à Mélenchon des textes collectifs · P1

**Risque.** La page se présente comme « ce que Mélenchon dit de la Révolution »
alors que 5 passages sont des textes de programme.

**Pourquoi ici.**
```powershell
python -c "import json,collections;d=json.load(open('data/passages.json',encoding='utf-8'));print(collections.Counter(p['speaker'] for p in d))"
```
Attendu : `Jean-Luc Mélenchon` 42, `La France insoumise (programme)` 5.
Si le hero dit « Mélenchon » au singulier, 5 cartes sont fausses.

**Test.** Lire le titre et le sous-titre du hero. Échec s'ils attribuent les 47
passages à Mélenchon seul. Chaque carte doit afficher son `speaker`.

### R04 · Métadonnées hétérogènes : casse de `source_type` et titre X tronqué · P2

**Risque.** Une puce stylée par classe dérivée de `source_type` casse pour
« YouTube » (majuscule) ; le titre de la source X s'affiche coupé en plein mot.

**Pourquoi ici.**
```powershell
python -c "import json;d=json.load(open('data/passages.json',encoding='utf-8'));print(sorted({p['source_type'] for p in d}))"
```
Attendu : `['X', 'YouTube', 'interview', 'programme', 'site', 'tribune']` : six
valeurs, casse mixte. Le `source_title` de la carte X fait 120 caractères et
finit par « …du portrait du p ».

**Test.** Inspecter les six types de puces : elles doivent avoir le même style.
Sur la carte X, vérifier que le titre n'est pas affiché brut ; un libellé court
(« Publication sur X, 2 décembre 2026 ») ou le texte complet est attendu.

### R05 · `source_url` dupliquée : un regroupement par URL perd des passages · P2

**Risque.** Si les cartes sont dédupliquées ou regroupées par source, 5 passages
disparaissent derrière un seul lien.

**Pourquoi ici.**
```powershell
python -c "import json,collections;d=json.load(open('data/passages.json',encoding='utf-8'));[print(n,u[:95]) for u,n in collections.Counter(p['source_url'] for p in d).items() if n>1]"
```
Attendu : une URL de la Revue des deux mondes ×5, une autre ×4.

**Test.** Sur la page, compter les cartes de l'interview du 4 novembre 2022 :
attendu 5. Échec si une seule carte les résume, ou si un lien mène à la mauvaise
source.

### R06 · `marqueurs` = simple sous-chaîne : faux positifs historiques · P0

**Risque.** Une puce « Montagnards », « Bastille » ou « 14 juillet » laisse croire
que le passage parle de la Révolution alors qu'il parle d'autre chose.

**Pourquoi ici.** Les 13 marqueurs sont extraits par correspondance de mots :
`1789` 17 fois, `Ancien Régime` 12, `Robespierre` 8, `Révolution française` 7,
`jacobins` 5, puis `1793` 2, `1794` 2, `Danton` 2, `1792`, `14 juillet`,
`Bastille`, `montagnards`, `sans-culottes` 1 chacun. Cas vérifiés :

- `montagnards` : « la mentalité du montagnard » désigne les habitants des
  montagnes corses ou berbères, pas les Montagnards de la Convention
  (id `6fa75cab…`).
- `Bastille` : « place de la Bastille », rassemblement de 2012 (`821d0c0e…`).
- `14 juillet` : mention incidente de la fête nationale dans un discours de Noël
  (`62500110…`).
- `jacobins` : auto-description ou « jacobinisme allemand » (`9c24cb1b…`,
  `a700065b…`, `6fa75cab…`).

**Test.**
```powershell
python -c "import json,collections;d=json.load(open('data/passages.json',encoding='utf-8'));print(sorted(collections.Counter(m for p in d for m in p['marqueurs']).items(),key=lambda x:-x[1]))"
```
Puis, sur la page, cliquer chaque marqueur et lire le contexte du premier résultat.
Échec si un filtre « Montagnards » présente le passage corse comme un passage sur
la Révolution sans nuance.

---

## 2. Exactitude

### R07 · La page peut se lire comme une leçon d'histoire · P0

**Risque.** Marqueurs, sous-thèmes, frise, citations marquantes et ton éditorial
transforment une collection de propos politiques en cours d'histoire. Les propos
de Mélenchon deviennent alors des faits.

**Pourquoi ici.** Le corpus est celui d'un seul locuteur, avec des attributions
historiques discutables (voir R09) et des transcriptions automatiques (R10). Le
BRIEF précise « outil de lecture et de vérification, pas un texte de campagne ».
Rien n'impose encore une mise en garde visible.

**Test.** Lire le hero, le footer et le `<title>`. Attendu : une phrase explicite
du type « corpus de citations, pas un manuel d'histoire ». Ouvrir ensuite une
carte `Robespierre` : aucun encart de « contexte » ne doit affirmer un fait qui ne
vient pas du JSON ou d'une source citée. Échec si la page énonce un fait
historique de son cru.

### R08 · Citation hors contexte : 12 passages commencent en pleine phrase · P0

**Risque.** Un extrait coupé, présenté sous un thème, change de sens. Le lecteur
croit que le propos porte sur la Révolution alors qu'il répond à l'actualité.

**Pourquoi ici.** 12 passages commencent par une minuscule ou un connecteur
(« Et », « Mais », « Donc », « Là »…), indice d'un extrait coupé : par exemple
« l'histoire et la culture des gens… »,
« pas le choc la violence… ». Cas typique : le passage `b1ca2c84…` cite 1793 au
détour d'un meeting du 5 décembre 2026 sur la condamnation de Rima Hassan
(« …lutter pour empêcher un génocide »). Ce n'est pas un propos sur la Terreur.

**Test.** Compter les passages coupés :
```powershell
python -c "import json,re;d=json.load(open('data/passages.json',encoding='utf-8'));print(sum(1 for p in d if re.match(r'^[a-zà-ü]',p['claim']) or re.match(r'^(Et|Mais|Donc|Alors|Après|Voilà|Là|Bref|Pardon)\b',p['claim'])))"
```
Attendu : 12. Ouvrir la carte `b1ca2c84…` : le titre du meeting et la date doivent
être visibles dans la carte. Échec si l'extrait est coiffé d'un titre thématique
(« Robespierre », « la Terreur ») ou complété par une phrase inventée. Le texte
doit rester verbatim, sans points de suspension ajoutés.

### R09 · Attributions historiques de Mélenchon prises pour des faits · P1

**Risque.** Une interface qui « explique » ou met en avant un propos peut propager
des affirmations discutées comme des vérités.

**Pourquoi ici.** Exemples dans le corpus : « la maxime de Robespierre, liberté,
égalité, fraternité » (`5c86df60…`), « la citoyenneté … donnée à tous par la
Grande Révolution et Maximilien Robespierre … première fois inventé la laïcité »
(`318fd981…`), « ce tribunal n'est pas une invention de Robespierre, c'est de
Danton » (`f8a90db3…`). Ce sont des propos du locuteur, pas des faits établis.

**Test.** Ouvrir ces 3 cartes. Attendu : la déclaration est attribuée (nom,
date), et aucun badge ou encart ne la présente comme un fait (pas de « le saviez-vous »,
pas de correction non sourcée). Échec si l'UI ajoute une explication historique
qui ne vient pas d'une source citée.

### R10 · Transcriptions automatiques affichées comme citations exactes · P1

**Risque.** Des erreurs de reconnaissance vocale sont présentées entre guillemets
comme les mots de Mélenchon.

**Pourquoi ici.** Artefacts vérifiés : « Mélenchant » (`ada1d615…`),
« prononqué » (`ada1d615…`), « à boyer » (`ada1d615…`), « manive des femmes »
(`3957d085…`), « tzarisme » (`3957d085…`), « descalogue » (`b1ca2c84…`),
« La % d'impôts » (`62500110…`). 30 passages viennent d'une transcription
automatique (25 « dépôt officiel » + 5 autres).

**Test.**
```powershell
python -c "import json;d=json.load(open('data/passages.json',encoding='utf-8'));print([(p['id'][:8],m) for p in d for m in ['Mélenchant','manive','prononqué','tzarisme','descalogue'] if m in p['claim']])"
```
Attendu : les 5 paires ci-dessus. Sur la page, ces cartes doivent porter une
mention discrète « transcription automatique » et un lien vers la source au bon
horodatage. Échec si le texte est présenté comme une citation exacte sans mention.

### R11 · Chiffres et libellés de la page en désaccord avec le JSON · P1

**Risque.** Statistiques fausses, période trompeuse, compteur incohérent.

**Pourquoi ici.** Les libellés du BRIEF (YouTube 30, interview 5, programme 5,
site 4, tribune 2, X 1 ; 2009-2026) sont recopiables à la main et dérivent
facilement du fichier. Les 5 passages sans date rendent la période ambiguë.

**Test.** Recalculer chaque nombre affiché :
```powershell
python -c "import json,collections;d=json.load(open('data/passages.json',encoding='utf-8'));print(len(d));print(collections.Counter(p['source_type'] for p in d));print(min(p['date'] for p in d if p['date']),max(p['date'] for p in d if p['date']))"
```
Attendu : 47 ; `YouTube: 30, interview: 5, programme: 5, site: 4, tribune: 2, X: 1` ;
`2009-10-29 2026-12-05`. Échec si un chiffre diffère, ou si la période est affichée
sans mention des 5 passages non datés. Contrôle possible de la date X : son
identifiant encode l'horodatage (`(2128098021543932244 >> 22) + 1288834974657`
donne 2026-12-02T12:04Z), la date affichée doit correspondre.

---

## 3. Design

### R12 · Cartes très longues : lisibilité et débordement · P1

**Risque.** Texte coupé sans moyen de le lire, scroll horizontal, carte illisible,
« lire plus » qui casse l'accès au texte complet.

**Pourquoi ici.** Le passage le plus long fait 2 503 caractères, la médiane 1 228,
le minimum 431 ; le corpus total 68 927 caractères. À 320 px de large, une carte
longue dépasse plusieurs écrans.

**Test.** Ouvrir la carte de l'id `2eb00fd04ab62c00` (2 503 caractères) :

1. largeur 320 px : aucun débordement horizontal, le texte complet est atteignable ;
2. zoom navigateur 200 % : la mise en page tient (WCAG 1.4.4) ;
3. si un « lire plus » existe : le déplier ne doit pas réinitialiser le scroll ni
   perdre le focus.

Échec si une partie du texte n'est jamais affichable.

### R13 · 47 passages suffisent-ils pour un infinite scroll ? · P1

**Risque.** Faux infinite scroll (tout chargé d'un coup), démonstration limitée à
1 ou 2 lots, ou sentinelle qui boucle après la fin.

**Pourquoi ici.** 47 passages seulement. Avec 1 228 caractères médians par carte,
le fil fait largement plusieurs écrans, donc le volume justifie le chargement par
lots **à condition** que le lot soit petit. Avec un lot de 10 : 5 chargements
(4 si le premier lot est en HTML). Avec un lot de 24 : 2 chargements. Avec un lot
de 50 : aucun, c'est un scroll ordinaire.

**Test.**

1. Ouvrir la page, onglet Réseau filtré sur Fetch/XHR, compter les cartes et les
   requêtes au premier écran.
2. Descendre jusqu'en bas. Noter le nombre de lots. Attendu : au moins 3 lots si
   le lot fait 10 à 15.
3. À la fin : message de fin visible, sentinelle retirée, aucune requête
   supplémentaire, compteur = 47 exactement.
4. Recharger et refaire : même ordre, aucun doublon (les 47 `id` sont uniques,
   vérifié).
5. Tester aussi un lot de 8 et un lot de 47 pour comparer.

Échec si les 47 cartes arrivent ensemble, si un doublon apparaît, ou si le
chargement continue après la fin.

### R14 · États vide, erreur et fin absents · P1

**Risque.** Page blanche silencieuse si le chargement échoue, ou si le fichier est
ouvert en local.

**Pourquoi ici.** `fetch('data/passages.json')` échoue en `file://` sous Chrome
et Edge (CORS). Le chargement est central dans la page.

**Test.**

1. DevTools → Réseau → bloquer `data/passages.json` → recharger. Attendu :
   message d'erreur lisible et bouton « Réessayer ».
2. Double-cliquer sur `index.html` (mode `file://`) sans serveur. Attendu : la
   page fonctionne si le JSON est embarqué dans `#passages-data`, sinon un
   message explique qu'il faut un serveur local.
3. Faire défiler jusqu'après la fin. Attendu : un état de fin, pas un loader
   qui tourne.

Échec si la page reste vide sans explication.

### R15 · Repérage : pas d'ancre par passage, ordre invisible · P2

**Risque.** Impossible de citer ou partager un passage précis ; le lecteur ne
sait pas où il en est dans le fil.

**Pourquoi ici.** Infinite scroll sans pagination, 47 cartes très longues, dates
sur 2009-2026.

**Test.** Copier l'URL d'une carte après clic : doit contenir `#p-<id>` ;
l'ouvrir dans un onglet neuf : la carte doit être en haut de l'écran. Vérifier un
repère visible (année, compteur « 12 / 47 »). Échec si tous les liens ramènent au
haut de page ou si l'ordre des dates n'est pas lisible.

---

## 4. Accessibilité

### R16 · Page inutilisable sans JavaScript · P0

**Risque.** Le fil, les 47 textes et les liens n'existent qu'après exécution du JS.

**Pourquoi ici.** Infinite scroll par JavaScript, données servies par JSON : le
HTML initial peut être presque vide.

**Test.** DevTools → Settings → Debugger → « Disable JavaScript » → recharger.
Attendu : au minimum le premier lot lisible, ou un message clair avec un lien
vers `data/passages.json`. Échec si `#fil` est vide et que rien d'autre
n'explique pourquoi. Tester aussi `view-source` (R25).

### R17 · Chargement impossible au clavier, focus perdu · P0

**Risque.** Sans bouton, seul le scroll charge la suite : un utilisateur au
clavier ne peut pas accéder aux passages 11 à 47.

**Pourquoi ici.** Le BRIEF réserve `#charger-plus`, mais un infinite scroll pur
peut l'omettre ou le masquer.

**Test.** Débrancher la souris. Tab jusqu'au fil, activer « Charger plus » avec
Entrée. Attendu : le lot se charge, le focus reste sur le bouton (ou va au premier
nouvel élément, annoncé), et le bouton reste atteignable. Échec si le chargement
exige un geste de scroll, ou si le focus saute en haut de page après ajout.

### R18 · Zone `aria-live` absente ou bavarde · P1

**Risque.** Le lecteur d'écran n'annonce rien, ou lit les 10 cartes d'un coup.

**Pourquoi ici.** `#statut` est réservée par le BRIEF mais son contenu n'est pas
spécifié.

**Test.** Avec NVDA (ou l'arbre d'accessibilité), charger un lot. Attendu :
une annonce courte, une fois (« 10 passages de plus, 20 sur 47 »). Après la fin :
« fin du fil ». Échec si silence, ou si tout le texte des cartes est lu.

### R19 · Accent rouge insuffisant pour du texte · P1

**Risque.** Texte en `#B03A2E` sur fond sombre illisible pour beaucoup.
**Pourquoi ici.** Contrastes calculés (WCAG) : accent sur fond `#12100E` = 3,16:1 ;
accent sur surface `#1B1815` = 2,94:1. Le minimum AA est 4,5:1 pour le texte
normal, 3:1 pour le grand texte. L'accent passe pour un grand titre, pas pour une
puce ou une date en petit. À titre de comparaison : texte principal 16,07:1,
secondaire 8,1:1.

**Test.** Recenser chaque usage de l'accent (liens, puces, dates, filets) et
mesurer avec un contrôleur de contraste. Échec si l'accent porte du texte de
moins de 24 px (ou 18,7 px gras). Vérifier aussi le focus : Tab sur chaque élément
interactif, contour visible et contrasté.

### R20 · Structure sémantique, alternatives et mouvement réduit · P2

**Risque.** Navigation par titres confuse, 47 liens identiques « voir la source »,
image sans alternative, animations ignorées.

**Pourquoi ici.** 47 cartes répétitives, une illustration, des animations de cartes.

**Test.**

1. Plan des titres : un seul `h1`, pas de saut de niveau.
2. Liste des liens au lecteur d'écran : chaque lien source doit avoir un libellé
   distinct (titre ou date), pas 47 fois « voir la source ».
3. `alt` de l'illustration : vide si décorative, utile sinon.
4. Forcer `prefers-reduced-motion: reduce` : aucune animation de carte, pas de
   défilement fluide.
5. `<html lang="fr">` présent.

---

## 5. Performance

### R21 · Illustration PNG de 2,8 Mo en héros · P1

**Risque.** Le plus gros téléchargement de la page est une image, avant tout le
texte. LCP dégradé et data gaspillée sur mobile.

**Pourquoi ici.** Poids mesurés : `illustration.png` 2 838 279 octets (1500×1500) ;
`img/illustration-1500.png` 2 864 351 ; `illustration-1200.png` 1 722 750 ;
`illustration-800.png` 805 955 ; `favicon-32.png` 2 816.

**Test.** DevTools → Réseau → Img, rechargement à froid :

- mobile : `illustration-800.png` doit être servie ;
- bureau DPR 2 : `illustration-1200.png` au plus ;
- jamais `illustration.png` ni `illustration-1500.png` sur un écran courant ;
- `srcset`, `sizes`, `width`/`height` présents, pas de `preload` de la 1500.

Mesurer le LCP en « Slow 4G » : échec si l'image domine et dépasse 2,5 s. Un
avatar de héros de 800 px n'a pas besoin de 806 Ko.

### R22 · Poids du JSON embarqué : 96,4 Kio, potentiellement deux fois · P1

**Risque.** Le même contenu part deux fois (inline dans `#passages-data` et
`fetch` de `passages.json`), ou bloque le parse au chargement.

**Pourquoi ici.** `passages.json` pèse 98 713 octets (96,4 Kio). Le BRIEF prévoit
un `<script type="application/json">` **et** le fichier `data/passages.json`.

**Test.**

1. `Invoke-WebRequest index.html | Select-Object -ExpandProperty RawContentLength`
   et comparer au poids du JSON.
2. Onglet Réseau : vérifier qu'il n'y a **qu'un** transfert des données (inline
   seul sans fetch, ou fetch seul).
3. Vérifier que le JSON inline se parse : aucun `</script` dans les textes
   (vérifié aujourd'hui : 0 occurrence), sinon la balise se ferme au milieu.
4. Mode `file://` : le fetch doit être inutile (voir R14).

Échec si ~192 Kio de données sont transférées, ou si la page casse en local.

### R23 · Rendu par lots coûteux · P2

**Risque.** Chaque lot recrée toutes les cartes ou recharge toutes les images.
**Pourquoi ici.** 47 cartes de texte long ; un `innerHTML +=` naïf détruit et
recrée les nœuds existants.

**Test.** Panneau Performance, enregistrer deux chargements de lot. Attendu :
seuls les nouveaux nœuds sont ajoutés (pas de recréation des anciens), coût de
mise en page modeste sur un mobile simulé. Échec si les images déjà chargées
repartent en requête, ou si chaque lot coûte des centaines de ms de layout.

### R24 · Compression et cache absents · P2

**Risque.** JSON et HTML servis bruts, sans cache : chaque visite retélécharge tout.
**Pourquoi ici.** Aucun serveur n'est défini à ce stade ; l'hébergement final est
inconnu.

**Test.** Une fois l'URL connue : `curl -I` sur `index.html` et
`data/passages.json`. Attendu : `Content-Encoding: gzip` ou `br`, et un
`Cache-Control` raisonnable. Si la page reste en `file://`, noter que la question
ne s'applique pas mais que le fetch est bloqué (R14).

---

## 6. SEO

### R25 · Contenu invisible pour un robot qui n'exécute pas JS · P1

**Risque.** Les 47 passages ne sont pas indexables ; la page paraît vide.
**Pourquoi ici.** Le fil est monté par JavaScript depuis un JSON. Un `<script
type="application/json">` n'est pas du contenu indexé comme du texte.
**Test.** `view-source` ou `curl` de la page, puis chercher une phrase exacte
d'un passage (par exemple « la moitié du peuple français ne parle pas le
français »). Attendu : au moins le premier lot est présent dans le HTML. Échec si
0 occurrence. Tester aussi avec JS désactivé (R16) : c'est ce que voit un robot
non exécutant.

### R26 · Métadonnées, image Open Graph lourde, pas d'URL par passage · P2

**Risque.** Aperçu social sans image ou lent, page unique non citable.
**Pourquoi ici.** `composants/meta.html` est prévu mais l'image OG naturelle est le
PNG de 2,8 Mo ; aucune ancre par passage n'est spécifiée.
**Test.** `view-source`, section `<head>` : `title` unique, `description` 120-160
caractères, `canonical` absolue, `og:title`, `og:description`, `og:image`
absolue et légère, `twitter:card`. Tester l'aperçu avec un débogueur OG. Vérifier
qu'une carte a une URL propre (`#p-<id>`) et que le lien partagé l'ouvre.

---

## 7. Éthique et RGPD

### R27 · Données personnelles et traceurs · P1

**Risque.** Un iframe YouTube ou un script de mesure dépose des cookies sans consentement. Un `localStorage` conserve la position de lecture.
**Pourquoi ici.** 30 liens YouTube et 1 lien X : la tentation d'embarquer une vidéo est forte. Aucun formulaire n'est prévu.
**Test.** À l'ouverture, onglet Réseau : aucun domaine tiers (youtube, x.com, google-analytics…). Chercher dans HTML/CSS/JS : `iframe`, `localStorage`, `document.cookie`, `navigator.sendBeacon`.
```powershell
Select-String -Path index.html,css\*.css,js\*.js -Pattern 'iframe|localStorage|document.cookie|sendBeacon'
```
Attendu : aucun iframe, aucun cookie avant action. Échec si un appel tiers part au chargement. Si un iframe est ajouté, il faut un consentement préalable : le signaler, pas le cacher.

### R28 · Sources X et YouTube qui bloquent · P1

**Risque.** La preuve est inaccessible : le lecteur ne peut pas vérifier le passage. x.com exige une connexion ; YouTube peut demander un consentement ou bloquer selon le pays.
**Pourquoi ici.** 30 liens `youtu.be` avec horodatage et 1 lien `x.com` (texte récupéré via un miroir Nitter, selon le champ `verification`).
**Test.** En navigation privée, déconnecté, ouvrir les 31 liens un par un ; noter ceux qui exigent une connexion, un consentement ou sont géo-bloqués. Attendu : chaque carte fournit auteur, titre, date et horodatage pour identifier la source même si le lien est bloqué. Ne pas inventer de miroir : si un miroir est proposé, le tester aussi.

### R29 · Personnes citées et cadrage politique · P2

**Risque.** Une personne est décrite hors de la citation ; la page ressemble à une page de campagne déguisée en outil.
**Pourquoi ici.** Le corpus est mono-locuteur, 3 liens pointent vers `melenchon2027.fr`, et un passage nomme Rima Hassan en parlant de sa condamnation (`b1ca2c84…`).
**Test.** Ouvrir la carte concernée : la phrase doit être attribuée à Mélenchon avec sa date, et la page ne doit pas énoncer la condamnation comme un fait propre. Lire hero et footer : pas de « nous », pas d'appel à voter, pas de bouton de campagne ; les liens `melenchon2027.fr` doivent être présentés comme des sources. Échec si le ton est militant ou si une personne vivante est décrite hors citation.

---

## Limites de cette relecture

- La page n'est pas encore intégrée : les tests d'interface décrivent le
  comportement attendu des fichiers à venir.
- Les liens sources n'ont pas été ouverts (vérification en ligne non faite ici) :
  R28 est un test à exécuter, pas un résultat.
- Les autres fichiers de données (`passages_verifies.json`, `sous_themes.json`,
  `frise.json`, `stats.json`, `citations.jsonl`) n'existent pas encore. Dès qu'ils
  arrivent, vérifier que chaque texte affiché est une sous-chaîne exacte de
  `passages.json` : aucun sous-thème ni citation ne doit être reformulé.
- Aucun fichier du projet n'a été modifié par cette relecture.
