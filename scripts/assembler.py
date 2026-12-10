#!/usr/bin/env python3
"""Assemble le corpus melenchon-rag à partir des fichiers de build/parts/.

Étapes : lecture, validation, déduplication (id puis source_url + claim
normalisé), tri par date décroissante (les entrées sans date à la fin), puis
écriture de data/kb.jsonl, data/kb.csv, data/themes/<thème>.jsonl et
data/stats.json.

  python scripts/assembler.py --parts build/parts --vers .
  python scripts/assembler.py --parts build/parts --vers . --dry-run
  python scripts/assembler.py --parts build/parts --vers . --force

Sans --force, refuse d'écraser des fichiers existants dans data/.
"""
import argparse
import csv
import datetime
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import valider as v


def chemins_parts(argument):
    """Résout un fichier, un dossier ou un motif glob en liste de fichiers."""
    chemin = Path(argument)
    if chemin.is_dir():
        return sorted(chemin.glob("*.jsonl"))
    if any(c in argument for c in "*?["):
        return sorted(Path(".").glob(argument))
    return [chemin]


def slug(theme):
    """Nom de fichier sûr pour un thème : « Économie » -> « economie »."""
    t = unicodedata.normalize("NFKD", theme.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "divers"


def canonique(entree):
    """Garde seulement les 11 champs publiés, dans l'ordre du schéma."""
    return {champ: entree[champ] for champ in v.CHAMPS}


def lire_part(fichier):
    """Rend (origine, entrée) pour chaque ligne et les erreurs de parsing."""
    entrees, erreurs = [], []
    for numero, ligne in enumerate(
            fichier.read_text(encoding="utf-8").splitlines(), 1):
        ligne = ligne.lstrip("\ufeff").strip()
        if not ligne:
            continue
        origine = f"{fichier}:{numero}"
        try:
            entrees.append((origine, json.loads(ligne)))
        except json.JSONDecodeError as e:
            erreurs.append(f"{origine} : JSON invalide ({e.msg})")
    return entrees, erreurs


def valider_tout(entrees, min_mots, max_mots):
    """Valide chaque entrée et préfixe les messages par leur origine."""
    erreurs, avertissements = [], []
    for origine, entree in entrees:
        err, av = v.valider_entree(entree, min_mots, max_mots)
        erreurs += [f"{origine} : {m}" for m in err]
        avertissements += [f"{origine} : {m}" for m in av]
    return erreurs, avertissements


def dedoublonner(entrees):
    """Garde la première occurrence de chaque id / (source_url + claim)."""
    gardees, doublons = [], []
    vus_id, vus_cle = {}, {}
    for origine, entree in entrees:
        ident = entree["id"]
        cle = v.cle_doublon(entree)
        if ident in vus_id:
            doublons.append(f"{origine} : id en double avec {vus_id[ident]}")
        elif cle in vus_cle:
            doublons.append(f"{origine} : source_url + claim en double avec {vus_cle[cle]}")
        else:
            vus_id[ident] = origine
            vus_cle[cle] = origine
            gardees.append(entree)
    return gardees, doublons


def trier(entrees):
    """Date décroissante, sans date à la fin, id croissant à date égale."""
    par_id = sorted(entrees, key=lambda e: e.get("id") or "")
    avec_date = sorted((e for e in par_id if e.get("date")),
                       key=lambda e: e["date"], reverse=True)
    sans_date = [e for e in par_id if not e.get("date")]
    return avec_date + sans_date


def construire_stats(entrees, nb_themes):
    """Même forme que data/stats.json du corpus OPEN MÉLUCHE."""
    sources = Counter(e["source_type"] for e in entrees)
    themes = Counter(t for e in entrees for t in e["theme"])
    annees = Counter((e.get("date") or "")[:4] for e in entrees)
    sans = annees.pop("", 0)
    return {
        "entries": len(entrees),
        "themes": nb_themes,
        "avec_date": len(entrees) - sans,
        "sans_date": sans,
        "mots": sum(len(e["claim"].split()) for e in entrees),
        "date_export": datetime.date.today().isoformat(),
        "verification": ("corpus assemblé et validé : 11 champs, "
                         "identifiants sha1(source_url + claim) vérifiés"),
        "sources": dict(sorted(sources.items(), key=lambda x: (-x[1], x[0]))),
        "par_annee": {"sans": sans,
                      **{a: annees[a] for a in sorted(annees, reverse=True)}},
        "par_theme": dict(sorted(themes.items(), key=lambda x: (-x[1], x[0]))),
        "champs": v.CHAMPS,
    }


def ecrire(entrees, vers):
    """Écrit les quatre sorties. Rend (thèmes écrits, stats)."""
    data = vers / "data"
    themes_dir = data / "themes"
    themes_dir.mkdir(parents=True, exist_ok=True)

    par_theme = {}
    for entree in entrees:
        for theme in entree["theme"]:
            par_theme.setdefault(slug(theme), []).append(entree)

    with open(data / "kb.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for entree in entrees:
            f.write(json.dumps(entree, ensure_ascii=False) + "\n")

    with open(data / "kb.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(v.CHAMPS)
        for entree in entrees:
            w.writerow([";".join(entree[c]) if c == "theme"
                        else ("" if entree[c] is None else entree[c])
                        for c in v.CHAMPS])

    # remplace les fichiers de thèmes : les anciens thèmes disparus sont supprimés
    for ancien in themes_dir.glob("*.jsonl"):
        if ancien.stem not in par_theme:
            ancien.unlink()
    for theme, passages in sorted(par_theme.items()):
        with open(themes_dir / f"{theme}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for entree in passages:
                f.write(json.dumps(entree, ensure_ascii=False) + "\n")

    stats = construire_stats(entrees, len(par_theme))
    with open(data / "stats.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return par_theme, stats


def fichiers_existants(vers):
    """Fichiers de data/ qui seraient écrasés ou supprimés."""
    data = vers / "data"
    existants = [p for p in (data / "kb.jsonl", data / "kb.csv", data / "stats.json")
                 if p.exists()]
    if (data / "themes").is_dir():
        existants += sorted((data / "themes").glob("*.jsonl"))
    return existants


def main(argv=None):
    v.forcer_utf8()
    ap = argparse.ArgumentParser(
        description="Assemble et publie le corpus melenchon-rag.")
    ap.add_argument("--parts", default="build/parts",
                    help="dossier, fichier ou motif des JSONL à fusionner "
                         "(défaut build/parts)")
    ap.add_argument("--vers", required=True, type=Path,
                    help="racine du dépôt où écrire data/")
    ap.add_argument("--dry-run", action="store_true",
                    help="affiche les comptages sans rien écrire")
    ap.add_argument("--force", action="store_true",
                    help="écrase les fichiers existants dans data/")
    ap.add_argument("--min-mots", type=int, default=40)
    ap.add_argument("--max-mots", type=int, default=400)
    a = ap.parse_args(argv)

    fichiers = chemins_parts(a.parts)
    if not fichiers:
        print(f"aucun fichier JSONL dans {a.parts}")
        return 1

    entrees, erreurs = [], []
    for fichier in fichiers:
        if not fichier.exists():
            erreurs.append(f"{fichier} : fichier introuvable")
            continue
        e, err = lire_part(fichier)
        entrees += e
        erreurs += err
        print(f"{fichier} : {len(e)} entrées")
    print(f"Entrées lues : {len(entrees)}")

    erreurs_val, avertissements = valider_tout(entrees, a.min_mots, a.max_mots)
    erreurs += erreurs_val
    v.afficher("AVERTISSEMENTS", avertissements, maxi=50)
    if erreurs:
        v.afficher("ERREURS", erreurs)
        print("\nAssemblage annulé : corriger les erreurs ci-dessus.")
        return 1

    gardees, doublons = dedoublonner(entrees)
    triees = trier([canonique(e) for e in gardees])
    themes_slugs = {slug(t) for e in triees for t in e["theme"]}
    stats = construire_stats(triees, len(themes_slugs))

    v.afficher("DOUBLONS IGNORÉS", doublons, maxi=20)
    print(f"\nEntrées finales : {stats['entries']} "
          f"(avec date : {stats['avec_date']}, sans date : {stats['sans_date']})")
    print(f"Thèmes : {stats['themes']} | mots : {stats['mots']}")

    if a.dry_run:
        print("\n--dry-run : rien n'a été écrit.")
        return 0

    existants = fichiers_existants(a.vers)
    if existants and not a.force:
        print(f"\n{len(existants)} fichier(s) existent déjà dans {a.vers / 'data'} :")
        for p in existants[:10]:
            print(f"  - {p}")
        print("Relancer avec --force pour les écraser.")
        return 1

    par_theme, stats = ecrire(triees, a.vers)
    print(f"\nÉcrit dans {a.vers / 'data'} : kb.jsonl, kb.csv, stats.json, "
          f"{len(par_theme)} fichier(s) de thèmes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())