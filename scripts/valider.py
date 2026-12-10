#!/usr/bin/env python3
"""Valide des fichiers JSONL d'entrées du corpus melenchon-rag.

Chaque entrée doit avoir les 11 champs du BRIEF, les bons types, et un id
cohérent avec sha1(source_url + claim)[:16].

  python scripts/valider.py build/parts/*.jsonl
  python scripts/valider.py build/parts --min-mots 30 --max-mots 500

Code de sortie : 0 si aucune erreur bloquante, 1 sinon.
Les doublons et les longueurs hors bornes sont des avertissements.
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

CHAMPS = [
    "id", "claim", "quote", "speaker", "source_type", "source_title",
    "source_url", "date", "date_precision", "theme", "verification",
]

ID_RE = re.compile(r"^[0-9a-f]{16}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ANNEE_RE = re.compile(r"^\d{4}$")
URL_RE = re.compile(r"^https?://\S+$")


def identifiant(source_url, claim):
    """Id attendu : sha1(source_url + claim) tronqué à 16 caractères."""
    return hashlib.sha1((source_url + claim).encode("utf-8")).hexdigest()[:16]


def normaliser_texte(texte):
    """Normalise un passage pour comparer deux entrées (espaces, casse)."""
    return " ".join(texte.split()).casefold()


def normaliser_url(url):
    """Normalise une URL pour la détection de doublons (slash final)."""
    return url.strip().rstrip("/")


def cle_doublon(entree):
    """Clé de doublon de contenu : même URL et même passage normalisé."""
    return (normaliser_url(str(entree.get("source_url") or "")),
            normaliser_texte(str(entree.get("claim") or "")))


def valider_entree(entree, min_mots=40, max_mots=400):
    """Valide une entrée. Rend (erreurs bloquantes, avertissements)."""
    erreurs, avertissements = [], []
    if not isinstance(entree, dict):
        return ["l'entrée n'est pas un objet JSON"], []

    # présence des 11 champs
    for champ in CHAMPS:
        if champ not in entree:
            erreurs.append(f"champ manquant : {champ}")
    for champ in sorted(set(entree) - set(CHAMPS)):
        avertissements.append(f"champ inconnu : {champ}")

    def texte(champ):
        """Rend la valeur si c'est une chaîne non vide, sinon signale et rend None."""
        valeur = entree.get(champ)
        if champ not in entree:
            return None  # déjà signalé comme champ manquant
        if not isinstance(valeur, str):
            erreurs.append(f"{champ} : chaîne attendue, reçu {type(valeur).__name__}")
            return None
        if not valeur.strip():
            erreurs.append(f"{champ} : chaîne vide")
            return None
        return valeur

    claim = texte("claim")
    source_url = texte("source_url")
    source_title = texte("source_title")
    texte("speaker")
    texte("source_type")
    texte("verification")

    # quote : texte ou null
    quote = entree.get("quote")
    if quote is not None and not isinstance(quote, str):
        erreurs.append("quote : chaîne ou null attendu")

    # id : 16 caractères hexadécimaux, cohérent avec l'URL et le passage
    ident = entree.get("id")
    if ident is not None:
        if not isinstance(ident, str):
            erreurs.append("id : chaîne attendue")
        elif not ID_RE.match(ident):
            erreurs.append(f"id : 16 caractères hexadécimaux attendus, reçu « {ident} »")

    # source_url : http(s)
    if source_url and not URL_RE.match(source_url):
        erreurs.append("source_url : URL http(s) attendue")

    if isinstance(ident, str) and ID_RE.match(ident) and source_url and claim:
        attendu = identifiant(source_url, claim)
        if ident != attendu:
            erreurs.append(
                f"id incohérent : « {ident} » ≠ sha1(source_url + claim)[:16] = « {attendu} »")

    # date et précision
    date = entree.get("date")
    precision = entree.get("date_precision")
    if precision is not None and precision not in ("day", "year"):
        erreurs.append(f"date_precision : day, year ou null attendu, reçu {precision!r}")
    if date is None:
        if precision is not None:
            erreurs.append("date_precision doit être null quand date est null")
    elif not isinstance(date, str):
        erreurs.append("date : chaîne AAAA-MM-JJ ou null attendue")
    elif DATE_RE.match(date):
        try:
            datetime.date.fromisoformat(date)
        except ValueError:
            erreurs.append(f"date invalide : {date}")
        if precision == "year":
            avertissements.append("date complète mais date_precision = year")
        elif precision is None:
            avertissements.append("date renseignée sans date_precision")
    elif ANNEE_RE.match(date):
        # une année seule n'a de sens qu'avec date_precision = year
        if precision != "year":
            erreurs.append("date AAAA acceptée seulement avec date_precision = year")
    else:
        erreurs.append(f"date : format AAAA-MM-JJ attendu, reçu « {date} »")

    # theme : liste non vide de chaînes
    theme = entree.get("theme")
    if not isinstance(theme, list) or not theme:
        erreurs.append("theme : liste non vide attendue")
    else:
        if any(not isinstance(t, str) or not t.strip() for t in theme):
            erreurs.append("theme : chaque thème doit être une chaîne non vide")
        elif len(set(theme)) != len(theme):
            avertissements.append("theme : thème en double dans la liste")

    # source_title : 200 caractères max (avertissement, pas blocage)
    if source_title and len(source_title) > 200:
        avertissements.append(f"source_title : {len(source_title)} caractères (200 max)")

    # longueur du passage : avertissement seulement
    if claim:
        mots = len(claim.split())
        if mots < min_mots:
            avertissements.append(f"claim court : {mots} mots (< {min_mots})")
        elif mots > max_mots:
            avertissements.append(f"claim long : {mots} mots (> {max_mots})")

    return erreurs, avertissements


def chemins_jsonl(argument):
    """Résout un fichier, un dossier ou un motif glob en liste de fichiers."""
    chemin = Path(argument)
    if chemin.is_dir():
        return sorted(chemin.glob("*.jsonl"))
    if any(c in argument for c in "*?["):
        return sorted(Path(".").glob(argument))
    return [chemin]


def forcer_utf8():
    """Évite les erreurs d'encodage de la console Windows."""
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")


def afficher(titre, lignes, maxi=None):
    if not lignes:
        return
    print(f"\n{titre} ({len(lignes)}) :")
    for ligne in (lignes[:maxi] if maxi else lignes):
        print(f"  - {ligne}")
    if maxi and len(lignes) > maxi:
        print(f"  ... et {len(lignes) - maxi} autres")


def main(argv=None):
    forcer_utf8()
    ap = argparse.ArgumentParser(
        description="Valide des fichiers JSONL d'entrées du corpus melenchon-rag.")
    ap.add_argument("fichiers", nargs="+",
                    help="fichiers JSONL, dossier ou motif glob")
    ap.add_argument("--min-mots", type=int, default=40,
                    help="borne basse du passage en mots (avertissement, défaut 40)")
    ap.add_argument("--max-mots", type=int, default=400,
                    help="borne haute du passage en mots (avertissement, défaut 400)")
    a = ap.parse_args(argv)

    fichiers = []
    for argument in a.fichiers:
        fichiers += chemins_jsonl(argument)
    if not fichiers:
        print("aucun fichier JSONL trouvé")
        return 1

    erreurs, avertissements, doublons = [], [], []
    vus_id, vus_cle = {}, {}
    total = 0

    for fichier in fichiers:
        if not fichier.exists():
            erreurs.append(f"{fichier} : fichier introuvable")
            continue
        for numero, ligne in enumerate(
                fichier.read_text(encoding="utf-8").splitlines(), 1):
            ligne = ligne.lstrip("\ufeff").strip()
            if not ligne:
                continue
            total += 1
            origine = f"{fichier}:{numero}"
            try:
                entree = json.loads(ligne)
            except json.JSONDecodeError as e:
                erreurs.append(f"{origine} : JSON invalide ({e.msg})")
                continue

            err, av = valider_entree(entree, a.min_mots, a.max_mots)
            erreurs += [f"{origine} : {m}" for m in err]
            avertissements += [f"{origine} : {m}" for m in av]

            # doublons : id identique, ou même URL + passage normalisé
            if isinstance(entree, dict):
                ident = entree.get("id")
                cle = cle_doublon(entree)
                if isinstance(ident, str) and ident and ident in vus_id:
                    doublons.append(f"{origine} : id en double avec {vus_id[ident]}")
                elif cle[0] and cle[1] and cle in vus_cle:
                    doublons.append(
                        f"{origine} : source_url + claim en double avec {vus_cle[cle]}")
                else:
                    if isinstance(ident, str) and ident:
                        vus_id[ident] = origine
                    if cle[0] and cle[1]:
                        vus_cle[cle] = origine

    print(f"Fichiers : {len(fichiers)} | entrées lues : {total}")
    print(f"Erreurs bloquantes : {len(erreurs)} | avertissements : {len(avertissements)}"
          f" | doublons : {len(doublons)}")
    afficher("ERREURS", erreurs)
    afficher("AVERTISSEMENTS", avertissements, maxi=50)
    afficher("DOUBLONS", doublons, maxi=50)
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())