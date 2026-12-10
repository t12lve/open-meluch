# Sous-thèmes - page « Révolution française »

## Objet

Classer les 47 passages de `data/passages.json` en sous-thèmes historiques.
Le résultat est dans `data/sous_themes.json`.
Chaque passage reçoit 1 à 3 sous-thèmes.

## Données utilisées

Deux champs seulement : `claim` et `marqueurs`.
Le `claim` est mis en minuscules et sans accents pour la comparaison.
Les `marqueurs` sont comparés sans casse.
Aucun texte n'est ajouté ni réécrit.

## Les sous-thèmes

| Sous-thème | Définition |
| --- | --- |
| `figures` | Figures nommées de la Révolution : Robespierre, Danton, Marat, Saint-Just. |
| `terreur-et-salut-public-1793-1794` | Période 1793-1794 : Terreur, salut public, tribunal révolutionnaire, Convention, abolition de l'esclavage. |
| `fondation-1789-1792` | Fondation de la Révolution : 1789, Bastille, Déclaration des droits, marche des femmes, nuit du 4 août, fin des privilèges, 1792. |
| `historiographie-memoire` | Interprétation de la Révolution, mémoire, patrimoine, commémoration, héritage, jugements et réappropriation de l'histoire. |
| `revolution-comme-modele-politique` | Principes de la Révolution appliqués au présent : souveraineté, droits, citoyenneté, laïcité, République, nation, propriété, démocratie, constitution, jacobinisme, 6e République. |
| `ancien-regime-feodalite` | Ancien Régime, féodalité, monarchie absolue, privilèges, persécutions religieuses d'Ancien Régime. |
| `divers` | Aucune autre règle ne correspond. |

## Méthode

Un sous-thème est retenu quand au moins une règle le déclenche :

- un `marqueur` du sous-thème est présent dans la liste `marqueurs` ;
- ou un motif de la liste `claim` est trouvé dans le `claim`.

Les sous-thèmes sont ensuite pris dans l'ordre de priorité suivant :

1. `figures`
2. `terreur-et-salut-public-1793-1794`
3. `fondation-1789-1792`
4. `historiographie-memoire`
5. `revolution-comme-modele-politique`
6. `ancien-regime-feodalite`

Un passage garde les trois premiers.
S'il n'en déclenche aucun, il reçoit `divers`.

## Règles par sous-thème

### `figures`

Figures nommées de la Révolution : Robespierre, Danton, Marat, Saint-Just.

- Marqueurs : `Robespierre`, `Danton`, `Marat`, `Saint-Just`
- Motifs dans `claim` : `\brobespierre\b`, `\bdanton\b`, `\bmarat\b`, `\bsaint-just\b`

### `terreur-et-salut-public-1793-1794`

Période 1793-1794 : Terreur, salut public, tribunal révolutionnaire, Convention, abolition de l'esclavage.

- Marqueurs : `1793`, `1794`
- Motifs dans `claim` : `\bterreur\b`, `tribunal revolutionnaire`, `loi des suspects`, `massacres de septembre`, `guillotin`, `salut public`, `convention nationale`, `abolition de l'esclavage`

### `fondation-1789-1792`

Fondation de la Révolution : 1789, Bastille, Déclaration des droits, marche des femmes, nuit du 4 août, fin des privilèges, 1792.

- Marqueurs : `1789`, `14 juillet`, `1792`
- Motifs dans `claim` : `\b1789\b`, `14 juillet`, `nuit du 4 aout`, `marche des femmes`, `declaration des droits`, `sections revolutionnaires`, `\b1792\b`, `privileges feodaux`, `fin des privileges`

### `historiographie-memoire`

Interprétation de la Révolution, mémoire, patrimoine, commémoration, héritage, jugements et réappropriation de l'histoire.

- Marqueurs : aucun
- Motifs dans `claim` : `historiographie`, `memoire`, `patrimoine`, `commemor`, `heritage`, `heritiers? de`, `onde de choc`, `\bjuger\b`, `\bjugement`, `interpret`, `reapproprier`, `reviser notre histoire`, `histoire de france`, `histoire nationale`, `histoire longue`, `histoire de la revolution`, `canon marxiste`, `revolution bourgeoise`, `\bmythe\b`, `contresens`, `\bportrait\b`, `on fete`, `cette histoire`, `dynamique de l'histoire`

### `revolution-comme-modele-politique`

Principes de la Révolution appliqués au présent : souveraineté, droits, citoyenneté, laïcité, République, nation, propriété, démocratie, constitution, jacobinisme, 6e République.

- Marqueurs : aucun
- Motifs dans `claim` : `revolution citoyenne`, `souverainete`, `droits de l'homme`, `droits humains`, `citoyen`, `laicite`, `\brepublique\b`, `\bnation\b`, `propriete`, `democratie`, `constitution`, `liberte, egalite, fraternite`, `jacobin`, `6e republique`, `sixieme republique`, `droit du sol`, `bonheur commun`, `insurrection populaire`

### `ancien-regime-feodalite`

Ancien Régime, féodalité, monarchie absolue, privilèges, persécutions religieuses d'Ancien Régime.

- Marqueurs : `Ancien Régime`
- Motifs dans `claim` : `ancien regime`, `feodal|feodaux`, `monarchie absolue`, `privileges`, `edit de nantes`, `\blouis xiv\b`, `\blouis ix\b`, `saint-louis`, `\bmonarchies?\b`

## Choix

- `Bastille` n'est pas un mot-clé. Dans le corpus, le marqueur désigne une place de meeting (`821d0c0e922e8c2c`), pas l'événement.
- Le marqueur `jacobins` peut désigner le magazine Jacobin, le club ou une identité politique. Le motif `jacobin` déclenche `revolution-comme-modele-politique`.
- `1793` et `1794` déclenchent `terreur-et-salut-public-1793-1794`, même si le passage cite un autre acte de la Convention (déclaration de 1793, abolition de 1794, droit d'asile).
- `figures` reprend la liste proposée : Robespierre, Danton, Marat, Saint-Just. Jean-Baptiste Belley (`d371ed3c0a091989`) n'est pas dans cette liste.
- Le plafond de 3 sous-thèmes cache des facettes des passages denses. Par exemple, `f185eee5f6d19ded` parle aussi d'Ancien Régime et d'historiographie.

## Totaux

| Sous-thème | Passages |
| --- | --- |
| `figures` | 9 |
| `terreur-et-salut-public-1793-1794` | 6 |
| `fondation-1789-1792` | 21 |
| `historiographie-memoire` | 16 |
| `revolution-comme-modele-politique` | 35 |
| `ancien-regime-feodalite` | 12 |
| `divers` | 1 |

## Vérification

- 47 identifiants en entrée, 47 en sortie, même ensemble.
- Chaque passage a 1 à 3 sous-thèmes.
- Aucun sous-thème inconnu, aucun doublon dans une liste.
- Les totaux se recalculent depuis les listes.
