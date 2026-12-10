# Préparation du dépôt GitHub

Document de préparation pour l'agent 20 (git-github-prep). Le dépôt n'est pas créé ici.
L'orchestrateur exécute les commandes et pousse le contenu sur GitHub.

Mesures prises le 10 décembre 2026, à un instant donné : d'autres agents écrivent encore
dans le projet, donc les chiffres peuvent varier légèrement.

| Dossier | Taille | Fichiers |
| --- | ---: | ---: |
| raw/ | 66,6 Mo | 498 |
| build/ | 18,3 Mo | 31 |
| data/ | 16,6 Mo | 39 |
| site/ | 5,2 Mo | 7 |
| scripts/ | 0,1 Mo | 6 |
| **Total** | **109,6 Mo** | **588** |

État git : aucun dépôt (`git status` répond *not a git repository*).
Plus gros fichier : `raw/site/_content_cache.json`, 25,7 Mo. Aucun fichier ne dépasse 50 Mo.
Limites GitHub : avertissement au-delà de 50 Mo par fichier, refus au-delà de 100 Mo.

## 1. Hygiène

### Commandes de contrôle (PowerShell, depuis la racine du projet)

```powershell
# Taille totale et par dossier
$all = (Get-ChildItem -Recurse -File | Measure-Object Length -Sum)
'TOTAL {0:N1} Mo, {1} fichiers' -f ($all.Sum/1MB), $all.Count
Get-ChildItem -Directory | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -File | Measure-Object Length -Sum)
  '{0,-8} {1,8:N1} Mo  {2} fichiers' -f $_.Name, ($s.Sum/1MB), $s.Count
}

# Fichiers de plus de 50 Mo
Get-ChildItem -Recurse -File | Where-Object Length -gt 50MB |
  Sort-Object Length -Descending |
  ForEach-Object { '{0:N1} Mo  {1}' -f ($_.Length/1MB), $_.FullName }

# Caches Python
Get-ChildItem -Recurse -Force -Directory -Filter __pycache__
Get-ChildItem -Recurse -Force -File -Filter *.pyc

# Secrets : .env, clés, jetons
Get-ChildItem -Recurse -Force -File |
  Where-Object { $_.Name -match '(?i)^(\.env|.*\.env|.*\.token|.*\.key|.*\.pem|tokens\.json|credentials.*|secrets.*)$' -or $_.Extension -in @('.key','.pem','.p12','.pfx') } |
  ForEach-Object { $_.FullName }

# Après le premier commit : fichiers réellement suivis par git
git ls-files | Select-String -Pattern '(?i)(\.env|token|secret|credential|\.key$|\.pem$|id_rsa)'
```

Résultat actuel : un seul dossier suspect, `scripts/__pycache__` (déjà couvert par le
`.gitignore` existant). Aucun fichier `.env`, clé ou jeton trouvé.

### Contenu proposé pour .gitignore (à copier, pas appliqué par cet agent)

Le `.gitignore` actuel contient déjà : `__pycache__/`, `*.pyc`, `.env`, `*.token`,
`tokens.json`. Bloc complet proposé :

```gitignore
# Python
__pycache__/
*.py[cod]

# Secrets et jetons
.env
.env.*
*.token
tokens.json
*.key
*.pem
*.p12
*.pfx

# Sorties générées (reproductibles depuis data/ et scripts/) : à décider
build/

# Système et éditeurs
.DS_Store
Thumbs.db
.idea/
.vscode/
```

Décision à prendre : `build/` (18,3 Mo) est un dossier généré, l'ignorer garde le dépôt
léger. `raw/` (66,6 Mo) est le corpus collecté : à garder si le dépôt doit être autonome,
à ignorer (ou à déplacer vers un stockage externe) si seul `data/` compte. Sans `raw/`
ni `build/`, le dépôt suivi tombe à environ 25 Mo.

## 2. Recommandation

- Nom : `open-meluch`
- Description courte proposée :
  « Corpus public des prises de parole de Jean-Luc Mélenchon et page de lecture
  « Révolution française » (47 passages datés et sourcés). »
- Topics proposés (minuscules, 20 maximum) :
  `melenchon`, `corpus`, `knowledge-base`, `open-data`, `french-politics`,
  `revolution-francaise`, `rag`, `nlp`, `french`, `static-site`

## 3. Procédure exacte

Depuis la racine du projet (`F:\DBXSSD\Dropbox\vibecoding\openmeluch\open-meluch`),
une fois le `.gitignore`, le `README.md` et les licences relus :

```powershell
cd F:\DBXSSD\Dropbox\vibecoding\openmeluch\open-meluch
git init
git branch -M main
git add .
git status                  # contrôler la liste avant de valider
git commit -m "<message de la section 5>"
```

Puis, avec la connexion gh déjà active (`gh auth status`) :

```powershell
# Crée le dépôt privé, le lie comme origin et pousse dans une seule commande
gh repo create open-meluch --private --source=. --remote=origin --push
```

Variante sans `--push` (créer le dépôt d'abord, pousser ensuite) :

```powershell
gh repo create open-meluch --private --source=. --remote=origin
git push -u origin main
```

Vérification finale :

```powershell
git remote -v
git log --oneline -1
git count-objects -vH       # taille réelle du dépôt local
```

## 4. Checklist avant push

- [ ] `.gitignore` complété (section 1) et `scripts/__pycache__` absent du suivi.
- [ ] Taille : aucun fichier suivi au-dessus de 50 Mo (`git count-objects -vH`).
- [ ] Secrets : aucun `.env`, jeton ou clé dans `git ls-files`.
- [ ] Fichiers générés : `build/` ignoré, ou décision explicite de le versionner.
- [ ] Licence : `LICENSE` (MIT, code) et `LICENSE-DATA` (CC BY 4.0, données) présentes.
      `LICENSE-DATA` : attribution corrigée (OPEN MÉLUCHE / Jean-Luc Mélenchon).
      `LICENSE` conserve le copyright MIT d'origine : obligation légale.
- [ ] `README.md` rédigé (racine du projet).
- [ ] `CHANGELOG.md` rédigé.
- [ ] Page `site/revolution-francaise/index.html` vérifiée (tests Playwright et
      validation des données).
- [ ] Dépôt privé confirmé : `gh repo view open-meluch --json visibility`.

## 5. Message de commit proposé

Convention française, à l'impératif, sans emoji :

```text
Initialise le dépôt du corpus OPEN MÉLUCHE

- ajoute le corpus public (raw/), la base de connaissances (data/) et les scripts d'extraction
- ajoute la page « Révolution française » : 47 passages datés et sourcés, fil continu
- ajoute la licence MIT pour le code et CC BY 4.0 pour les données
```

Si `raw/` ou `build/` sont ignorés, adapter la première ligne (retirer `raw/`).
