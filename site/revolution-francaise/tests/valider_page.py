#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Valide les données de la page « Révolution française ».

Usage :
    python tests/valider_page.py [chemin/vers/kb.jsonl]

Vérifie :
  a) data/passages.json : 11 champs du schéma + marqueurs, id égal à
     sha1(source_url + claim)[:16], source_url http(s), date ISO ou null,
     absence de doublon d'id, claim non vide, marqueurs liste de chaînes ;
  b) chaque claim est une sous-chaîne du corpus kb.jsonl, retrouvé via l'id ;
  c) le bloc <script id="passages-data"> de index.html, s'il est rempli,
     est égal à data/passages.json ;
  d) les fichiers frères (sous_themes.json, frise.json, stats.json,
     citations.jsonl), s'ils existent, ne citent que des ids existants.

Sortie lisible : OK / AVERTISSEMENT / ERREUR.
Code de sortie : 1 si au moins une erreur, 0 sinon.
Bibliothèque standard uniquement.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

# Racine de la page : .../site/revolution-francaise
RACINE = Path(__file__).resolve().parents[1]
DOSSIER_DATA = RACINE / "data"
PASSAGES = DOSSIER_DATA / "passages.json"
INDEX = RACINE / "index.html"
FRERES = ("sous_themes.json", "frise.json", "stats.json", "citations.jsonl")

# Les 11 champs du schéma de la base, puis le champ ajouté marqueurs.
CHAMPS = (
    "id",
    "claim",
    "quote",
    "speaker",
    "source_type",
    "source_title",
    "source_url",
    "date",
    "date_precision",
    "theme",
    "verification",
)
CHAMPS_REQUIS = CHAMPS + ("marqueurs",)

TYPES = {
    "id": (str,),
    "claim": (str,),
    "quote": (str, type(None)),
    "speaker": (str,),
    "source_type": (str,),
    "source_title": (str,),
    "source_url": (str,),
    "date": (str, type(None)),
    "date_precision": (str, type(None)),
    "theme": (list,),
    "verification": (str,),
    "marqueurs": (list,),
}

ID_RE = re.compile(r"^[0-9a-f]{16}$")
DATE_RE = re.compile(r"^\d{4}(?:-\d{2}(?:-\d{2})?)?$")
BLOC_RE = re.compile(
    r"""<script\b[^>]*\bid\s*=\s*["']passages-data["'][^>]*>(.*?)</script>""",
    re.S | re.I,
)


class Rapport:
    """Compte les erreurs et les avertissements pendant la validation."""

    def __init__(self) -> None:
        self.erreurs = 0
        self.avertissements = 0

    def ok(self, cible: str, message: str) -> None:
        print(f"{'OK':<13} {cible} : {message}")

    def avertir(self, cible: str, message: str) -> None:
        self.avertissements += 1
        print(f"{'AVERTISSEMENT':<13} {cible} : {message}")

    def erreur(self, cible: str, message: str) -> None:
        self.erreurs += 1
        print(f"{'ERREUR':<13} {cible} : {message}")


def preparer_sortie() -> None:
    """Force l'UTF-8 pour afficher les accents, quel que soit le terminal."""
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def charger_json(chemin: Path):
    with chemin.open("r", encoding="utf-8") as fichier:
        return json.load(fichier)


def valider_passages(rapport: Rapport):
    """Vérifie le schéma et la cohérence de data/passages.json.

    Rend la liste des passages si le fichier est exploitable, sinon None.
    """
    cible = "data/passages.json"
    if not PASSAGES.is_file():
        rapport.erreur(cible, "fichier introuvable")
        return None
    try:
        passages = charger_json(PASSAGES)
    except (OSError, json.JSONDecodeError) as exc:
        rapport.erreur(cible, f"illisible : {exc}")
        return None
    if not isinstance(passages, list):
        rapport.erreur(cible, "la racine doit être une liste d'objets")
        return None

    vus: dict[str, int] = {}
    problemes_total = 0
    for rang, passage in enumerate(passages, 1):
        prefixe = f"passage {rang}"
        if not isinstance(passage, dict):
            rapport.erreur(cible, f"{prefixe} : objet JSON attendu")
            problemes_total += 1
            continue

        problemes: list[str] = []

        # Champs requis et champs inattendus.
        for champ in CHAMPS_REQUIS:
            if champ not in passage:
                problemes.append(f"champ manquant « {champ} »")
        for champ in passage:
            if champ not in CHAMPS_REQUIS:
                rapport.avertir(cible, f"{prefixe} : champ inattendu « {champ} »")

        # Types de base.
        for champ, types in TYPES.items():
            if champ in passage and not isinstance(passage[champ], types):
                attendu = " ou ".join(t.__name__ for t in types)
                problemes.append(f"« {champ} » doit être de type {attendu}")

        # Identifiant : format hexadécimal, unicité, dérivation sha1.
        ident = passage.get("id")
        if isinstance(ident, str):
            if ident in vus:
                problemes.append(f"id « {ident} » déjà vu au passage {vus[ident]}")
            else:
                vus[ident] = rang
            if not ID_RE.match(ident):
                problemes.append(f"id « {ident} » n'est pas 16 caractères hexadécimaux")
            url = passage.get("source_url")
            claim = passage.get("claim")
            if isinstance(url, str) and isinstance(claim, str):
                attendu = hashlib.sha1((url + claim).encode("utf-8")).hexdigest()[:16]
                if ident != attendu:
                    problemes.append(
                        f"id « {ident} » différent de sha1(source_url + claim)[:16] = « {attendu} »"
                    )

        # Claim non vide.
        claim = passage.get("claim")
        if isinstance(claim, str) and not claim.strip():
            problemes.append("claim vide")

        # URL http(s).
        url = passage.get("source_url")
        if isinstance(url, str):
            parties = urlsplit(url)
            if parties.scheme not in ("http", "https") or not parties.netloc:
                problemes.append(f"source_url invalide « {url} »")

        # Date ISO (année, année-mois ou date complète) ou null.
        date = passage.get("date")
        if date is not None and isinstance(date, str):
            if not DATE_RE.match(date):
                problemes.append(f"date non ISO « {date} »")
            else:
                try:
                    if len(date) == 10:
                        datetime.date.fromisoformat(date)
                    elif len(date) == 7:
                        datetime.date(int(date[:4]), int(date[5:]), 1)
                    else:
                        datetime.date(int(date), 1, 1)
                except ValueError:
                    problemes.append(f"date impossible « {date} »")

        # Marqueurs : liste de chaînes.
        marqueurs = passage.get("marqueurs")
        if isinstance(marqueurs, list) and any(not isinstance(m, str) for m in marqueurs):
            problemes.append("marqueurs : seules des chaînes sont admises")

        if problemes:
            problemes_total += len(problemes)
            rapport.erreur(cible, f"{prefixe} : " + " ; ".join(problemes))

    if problemes_total == 0:
        rapport.ok(cible, f"{len(passages)} passages valides, {len(vus)} identifiants uniques")
    return passages


def trouver_corpus(argument: str | None) -> Path | None:
    """Cherche kb.jsonl : argument, ../../data, puis racine du dépôt."""
    candidats: list[Path] = []
    if argument:
        candidats.append(Path(argument))
    # ../../data/kb.jsonl depuis le dossier courant (ex. revolution-francaise).
    candidats.append(Path.cwd() / ".." / ".." / "data" / "kb.jsonl")
    # ../../data/kb.jsonl depuis le dossier du script (tests/).
    candidats.append(Path(__file__).resolve().parent / ".." / ".." / "data" / "kb.jsonl")
    # Racine du dépôt open-meluch/data/kb.jsonl.
    candidats.append(Path(__file__).resolve().parents[3] / "data" / "kb.jsonl")
    for candidat in candidats:
        if candidat.is_file():
            return candidat.resolve()
    return None


def verifier_corpus(rapport: Rapport, passages, argument: str | None = None) -> None:
    """Vérifie que chaque claim est contenue dans l'entrée kb.jsonl de même id."""
    cible = "corpus kb.jsonl"
    if passages is None:
        rapport.avertir(cible, "passages.json invalide : vérification ignorée")
        return
    if argument and not Path(argument).is_file():
        rapport.avertir(cible, f"chemin indiqué introuvable « {argument} »")
    corpus = trouver_corpus(argument)
    if corpus is None:
        rapport.avertir(
            cible,
            "kb.jsonl introuvable (essayé ../../data/kb.jsonl et la racine du dépôt) : vérification ignorée",
        )
        return

    index: dict[str, str] = {}
    try:
        with corpus.open("r", encoding="utf-8") as fichier:
            for numero, ligne in enumerate(fichier, 1):
                ligne = ligne.strip()
                if not ligne:
                    continue
                try:
                    entree = json.loads(ligne)
                except json.JSONDecodeError as exc:
                    rapport.erreur(cible, f"ligne {numero} : JSON invalide ({exc})")
                    continue
                if not isinstance(entree, dict):
                    continue
                ident = entree.get("id")
                if isinstance(ident, str):
                    claim = entree.get("claim")
                    index.setdefault(ident, claim if isinstance(claim, str) else "")
    except OSError as exc:
        rapport.avertir(cible, f"lecture impossible : {exc}")
        return

    absents: list[str] = []
    tronques: list[str] = []
    verifies = 0
    for passage in passages:
        if not isinstance(passage, dict):
            continue
        ident = passage.get("id")
        claim = passage.get("claim")
        if not isinstance(ident, str) or not isinstance(claim, str):
            continue
        verifies += 1
        if ident not in index:
            absents.append(ident)
        elif claim not in index[ident]:
            tronques.append(ident)

    if absents:
        extrait = ", ".join(absents[:5]) + (" …" if len(absents) > 5 else "")
        rapport.erreur(cible, f"{len(absents)} id absent(s) du corpus : {extrait}")
    if tronques:
        extrait = ", ".join(tronques[:5]) + (" …" if len(tronques) > 5 else "")
        rapport.erreur(cible, f"{len(tronques)} claim(s) hors du texte du corpus : {extrait}")
    if not absents and not tronques:
        rapport.ok(cible, f"{verifies}/{verifies} claims retrouvées dans {corpus} (via l'id)")


def verifier_index(rapport: Rapport, passages) -> None:
    """Compare le bloc #passages-data de index.html à passages.json."""
    cible = "index.html"
    if passages is None:
        rapport.avertir(cible, "passages.json invalide : comparaison ignorée")
        return
    if not INDEX.is_file():
        rapport.avertir(cible, "fichier absent : vérification ignorée")
        return
    try:
        html = INDEX.read_text(encoding="utf-8")
    except OSError as exc:
        rapport.erreur(cible, f"lecture impossible : {exc}")
        return

    trouve = BLOC_RE.search(html)
    if not trouve:
        rapport.avertir(cible, "aucun bloc <script id=\"passages-data\"> : vérification ignorée")
        return
    contenu = trouve.group(1).strip()
    if not contenu:
        rapport.avertir(cible, "bloc non rempli : ignoré")
        return
    try:
        embarque = json.loads(contenu)
    except json.JSONDecodeError as exc:
        rapport.erreur(cible, f"bloc #passages-data : JSON invalide ({exc})")
        return
    if embarque != passages:
        rapport.erreur(cible, "le bloc #passages-data diffère de data/passages.json")
    else:
        rapport.ok(cible, "le bloc #passages-data est égal à data/passages.json")


def identifiants_cites(valeur) -> list[str]:
    """Rend tous les identifiants de passage (16 hex) cités dans une valeur JSON."""
    trouves: list[str] = []
    if isinstance(valeur, str):
        if ID_RE.match(valeur):
            trouves.append(valeur)
    elif isinstance(valeur, list):
        for element in valeur:
            trouves.extend(identifiants_cites(element))
    elif isinstance(valeur, dict):
        for element in valeur.values():
            trouves.extend(identifiants_cites(element))
    return trouves


def verifier_freres(rapport: Rapport, ids_valides: set[str]) -> None:
    """Vérifie que les fichiers frères ne citent que des ids existants."""
    for nom in FRERES:
        chemin = DOSSIER_DATA / nom
        cible = f"data/{nom}"
        if not chemin.is_file():
            rapport.avertir(cible, "fichier absent : vérification ignorée")
            continue

        valeurs = []
        try:
            if chemin.suffix == ".jsonl":
                with chemin.open("r", encoding="utf-8") as fichier:
                    for numero, ligne in enumerate(fichier, 1):
                        ligne = ligne.strip()
                        if not ligne:
                            continue
                        try:
                            valeurs.append(json.loads(ligne))
                        except json.JSONDecodeError as exc:
                            rapport.erreur(cible, f"ligne {numero} : JSON invalide ({exc})")
            else:
                valeurs.append(charger_json(chemin))
        except (OSError, json.JSONDecodeError) as exc:
            rapport.erreur(cible, f"illisible : {exc}")
            continue

        cites: list[str] = []
        for valeur in valeurs:
            cites.extend(identifiants_cites(valeur))
        inconnus = sorted({ident for ident in cites if ident not in ids_valides})
        if inconnus:
            extrait = ", ".join(inconnus[:5]) + (" …" if len(inconnus) > 5 else "")
            rapport.erreur(cible, f"{len(inconnus)} id inconnu(s) : {extrait}")
        elif cites:
            rapport.ok(cible, f"{len(set(cites))} id(s) cité(s), tous connus")
        else:
            rapport.ok(cible, "aucun id cité")


def main(argv: list[str]) -> int:
    preparer_sortie()
    argument = argv[1] if len(argv) > 1 else None

    print("Validation de la page « Révolution française »")
    print()
    rapport = Rapport()
    passages = valider_passages(rapport)
    verifier_corpus(rapport, passages, argument)
    verifier_index(rapport, passages)
    ids_valides = {
        passage["id"]
        for passage in passages or []
        if isinstance(passage, dict) and isinstance(passage.get("id"), str)
    }
    verifier_freres(rapport, ids_valides)

    print()
    if rapport.erreurs:
        print(
            f"Résultat : ERREUR ({rapport.erreurs} erreur(s), "
            f"{rapport.avertissements} avertissement(s))"
        )
        return 1
    print(f"Résultat : OK ({rapport.avertissements} avertissement(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
