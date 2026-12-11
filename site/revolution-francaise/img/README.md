# Dossier img

Variantes de `illustration.png` (1500x1500, RGBA, à la racine du projet). L'original
n'est jamais modifié. Toutes les variantes sont carrées (1:1), en PNG RVB+alpha,
redimensionnées en LANCZOS depuis l'original, puis enregistrées avec
`optimize=True, compress_level=9`.

## Rôle de chaque fichier

| Fichier | Dimensions | Poids | Rôle |
|---|---|---|---|
| `illustration-1500.png` | 1500x1500 | 2290,4 Ko | Écrans haute densité (2x à partir de 750 px affichés, 3x à partir de 500 px). À charger en dernier. |
| `illustration-1200.png` | 1200x1200 | 1287,7 Ko | Héros de bureau (`sizes` 520 px, jusqu'à 2x), et image de partage. |
| `illustration-800.png` | 800x800 | 547,6 Ko | Variante par défaut. Mobile, tablettes, balise `<img>` de secours. |
| `favicon-32.png` | 32x32 | 2,7 Ko | Icône d'onglet et de favori. |

## Avant / après

Mesures refaites sur l'illustration mise à jour du 11/12/2026.

Les variantes étaient déjà des ré-encodages sans perte optimaux :
les regénérer à l'identique (`optimize=True, compress_level=9`) produit
exactement les mêmes octets, gain nul. Le gain ci-dessous vient donc d'une
réduction de précision assumée : canaux RVB quantifiés sur **32 niveaux** (5 bits),
canal alpha laissé intact sur 8 bits.

| Fichier | Dimensions | Sans perte | Quantifié | Gain |
|---|---|---|---|---|
| `illustration-1500.png` | 1500x1500 | 2778,6 Ko | 2290,4 Ko | 488,2 Ko (-17,6 %) |
| `illustration-1200.png` | 1200x1200 | 1672,8 Ko | 1287,7 Ko | 385,1 Ko (-23,0 %) |
| `illustration-800.png` | 800x800 | 782,6 Ko | 547,6 Ko | 235,0 Ko (-30,0 %) |
| **Total des trois variantes** | | **5234,0 Ko** | **4125,7 Ko** | **1108,3 Ko (-21,2 %)** |

Écart mesuré avec l'original redimensionné, canal par canal (0-255) :

| Variante | MAE | Erreur max | PSNR |
|---|---|---|---|
| 1500 | 1,44 | 4 niveaux | 42,0 dB |
| 1200 | 1,24 | 4 niveaux | 42,6 dB |
| 800 | 1,24 | 4 niveaux | 42,6 dB |

## Seuil de qualité retenu

Une variante n'est écrasée que si elle passe **les quatre** conditions :

1. **MAE ≤ 1,5 / 255** (0,6 %) : l'écart moyen reste sous deux pas de
   quantification 8 bits, donc sous le seuil de perception d'un aplat.
2. **PSNR ≥ 40 dB** : seuil usuel de « perte invisible » pour une image
   photographique 8 bits.
3. **Erreur max ≤ 4 niveaux** (1,6 %) : sous le seuil d'environ 2 % où une
   dégradation lente se met à former des contours visibles (bandes).
4. **Gain ≥ 10 %** : en dessous, la perte de précision ne se justifie pas.

Essais balayés (32 niveaux = compromis retenu) : 128 et 96 niveaux **alourdissent**
le fichier ; 64, 48 et 40 niveaux gagnent moins ; 24 niveaux tombent à 39,6 dB et
font apparaître des contours sur les dégradés de peau ; 16 niveaux sont nettement
visibles.

### Conversion palette 256 couleurs : refusée

Le levier classique du PNG (indexation sur 256 couleurs) a été mesuré sur la
variante 800 px, quantificateur octree de Pillow, alpha inclus :

| Essai | Poids | Gain | MAE | PSNR |
|---|---|---|---|---|
| Palette 256 couleurs | 148,0 Ko | -81,2 % | 2,41 | 36,3 dB |

Refus : MAE 2,41 (au-delà du seuil de 1,5) et surtout taches visibles sur les
dégradés de peau et le fond flou. Le contenu est **photographique**, pas illustré :
256 couleurs ne suffisent pas. Le même essai en RVB indexé réinjecté dans un
RGBA (alpha conservé) est plus lourd que la version retenue.

## Recommandation d'usage

| Contexte | Fichier | Raison |
|---|---|---|
| Héros de bureau, écran 1x | `illustration-1200.png` | Le héros fait 520 px : 1200 couvre 2x. |
| Héros de bureau, écran 2x | `illustration-1200.png` | 1200 ≥ 520 x 2. La 1500 ne sert que si le héros dépasse 600 px ou pour du 3x. |
| Mobile et tablette | `illustration-800.png` | 800 px couvre 90 vw jusqu'à ~890 px de large, en 2x sur un écran de 400 px. |
| `og:image` / partage social | `illustration-1200.png` | Les plateformes recommandent au moins 1200 px de large ; la 1500 double le poids sans bénéfice visible. |
| `<img>` de secours, `favicon` | `illustration-800.png`, `favicon-32.png` | Défauts sûrs, poids faible. |

Deux règles :

- Ne pas précharger (`preload`) la 1500 : elle pénalise le premier rendu.
- Réserver la place du héros avec `width`/`height` : le cadre est carré, l'absence
  de dimensions provoque un décalage de mise en page (CLS).

## Exemple de héros

```html
<link rel="icon" type="image/png" href="img/favicon-32.png">

<picture>
  <source
    type="image/png"
    srcset="img/illustration-800.png 800w,
            img/illustration-1200.png 1200w,
            img/illustration-1500.png 1500w"
    sizes="(max-width: 720px) 90vw,
           (max-width: 1100px) 55vw,
           520px">
  <img src="img/illustration-800.png"
       width="800" height="800"
       alt="Portrait illustré pour le thème « Révolution française »"
       decoding="async" fetchpriority="high">
</picture>
```

`sizes` décrit la largeur d'affichage réelle du héros. Le navigateur choisit la
variante la plus petite qui couvre cette largeur multipliée par la densité de
l'écran. Ajuster `sizes` si la mise en page du héros change. Une variante 480w
n'existe pas : ne pas la citer dans `srcset`.

## Limites du PNG

- **Le PNG est sans perte par construction.** Sur ces images, un simple
  ré-encodage ne gagne rien : les variantes précédentes étaient déjà optimales.
  Tout gain restant exige de réduire la précision des pixels.
- **Le plafond est atteint.** À 32 niveaux par canal, on est à l'optimum mesuré :
  un niveau de moins fait apparaître des contours. Il ne reste donc pas de marge
  en PNG sans dégrader visiblement.
- **Un format moderne diviserait le poids par 10.** Mesuré sur cette machine, à
  partir de la variante 1200 px : WebP qualité 82 = 128 Ko, AVIF qualité 60 =
  92 Ko, contre 1288 Ko en PNG. Ce dossier reste en PNG pour rester lisible
  partout, sans dépendance ; si le projet accepte un second format, c'est là que
  se trouve le vrai gain.
- **La transparence coûte cher.** 22 % de l'image est transparente (bande droite)
  et 1,1 % est en dégradé alpha. Recadrer sur le contenu opaque (1370x1500)
  supprimerait 8,7 % des pixels, mais casserait le carré 1:1 attendu par la page.
- **Le poids de la 1500 reste élevé** (2,29 Mo). Elle ne doit être servie qu'aux
  écrans qui en ont besoin ; c'est le rôle de `sizes` et de `srcset`.

## Reproduction

```python
from PIL import Image

src = Image.open("illustration.png").convert("RGBA")
lut = [max(0, min(255, round(round(i / (255 / 31)) * (255 / 31)))) for i in range(256)]

for size in (1500, 1200, 800):
    ref = src.resize((size, size), Image.LANCZOS)
    r, g, b, a = ref.split()                       # alpha jamais quantifié
    out = Image.merge("RGBA", (r.point(lut), g.point(lut), b.point(lut), a))
    out.save(f"illustration-{size}.png", "PNG", optimize=True, compress_level=9)
```
