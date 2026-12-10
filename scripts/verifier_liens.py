#!/usr/bin/env python3
"""Teste les URLs du corpus en HTTP et écrit un CSV des codes obtenus.

  python scripts/verifier_liens.py build/parts --sortie build/liens.csv
  python scripts/verifier_liens.py build/fixtures/liens.txt --delai 0

Lit des entrées JSONL (champ source_url) ou une URL par ligne.
Un 401/403/429/451/503 est classé « a_verifier » : le serveur bloque
probablement les bots, ce n'est pas une preuve que le lien est mort.
Avec --strict, le code de sortie est 1 si un lien est « mort » (404/410).
"""
import argparse
import csv
import http.client
import json
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

AGENT = "Mozilla/5.0 (compatible; melenchon-rag-verif/1.0)"
STATUTS_MANUELS = {401, 403, 429, 451, 503}


def forcer_utf8():
    """Évite les erreurs d'encodage de la console Windows."""
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")


def chemins(argument):
    """Résout un fichier, un dossier ou un motif glob en liste de fichiers."""
    chemin = Path(argument)
    if chemin.is_dir():
        return sorted(chemin.glob("*.jsonl"))
    if any(c in argument for c in "*?["):
        return sorted(Path(".").glob(argument))
    return [chemin]


def extraire_urls(fichier):
    """URLs d'un JSONL (source_url) ou d'un fichier une URL par ligne."""
    urls = []
    for ligne in fichier.read_text(encoding="utf-8").splitlines():
        ligne = ligne.lstrip("\ufeff").strip()
        if not ligne:
            continue
        if ligne.startswith("{"):
            try:
                entree = json.loads(ligne)
            except json.JSONDecodeError:
                continue
            url = entree.get("source_url") if isinstance(entree, dict) else None
        else:
            url = ligne
        if isinstance(url, str) and url.startswith(("http://", "https://")):
            urls.append(url.strip())
    return urls


def requete(url, methode, timeout):
    """Fait une requête HTTP minimale et rend le code de statut."""
    demande = urllib.request.Request(url, method=methode, headers={
        "User-Agent": AGENT,
        "Accept": "*/*",
    })
    with urllib.request.urlopen(demande, timeout=timeout) as reponse:
        if methode == "GET":
            reponse.read(2048)  # on ne lit que le début, pas la page entière
        return reponse.status


def essayer(url, methode, timeout):
    """Rend (code ou None, détail lisible)."""
    try:
        return requete(url, methode, timeout), ""
    except urllib.error.HTTPError as e:
        return e.code, f"HTTP {e.reason}"
    except urllib.error.URLError as e:
        return None, f"réseau : {e.reason}"
    except (TimeoutError, OSError, ValueError, http.client.HTTPException) as e:
        return None, f"réseau : {e}"


def tester(url, timeout):
    """HEAD puis GET si le serveur refuse HEAD. Rend (code, méthode, détail)."""
    code, detail = essayer(url, "HEAD", timeout)
    if code in (403, 405, 501):
        # HEAD bloqué : GET donne parfois la vraie réponse
        code_get, detail_get = essayer(url, "GET", timeout)
        if code_get is not None:
            return code_get, "GET", detail_get
    return code, "HEAD", detail


def classer(code):
    """Classe un code HTTP : ok, a_verifier (bot bloqué), mort, erreur."""
    if code is None:
        return "erreur_reseau"
    if 200 <= code < 400:
        return "ok"
    if code in STATUTS_MANUELS:
        return "a_verifier"
    if code in (404, 410):
        return "mort"
    if 400 <= code < 500:
        return "erreur"
    return "erreur_serveur"


def main(argv=None):
    forcer_utf8()
    ap = argparse.ArgumentParser(
        description="Teste les URLs du corpus et écrit un CSV des codes HTTP.")
    ap.add_argument("entrees", nargs="+",
                    help="fichiers JSONL, fichiers d'URLs, dossiers ou motifs")
    ap.add_argument("--sortie", default="build/liens.csv",
                    help="CSV à écrire (défaut build/liens.csv)")
    ap.add_argument("--timeout", type=float, default=15,
                    help="délai d'attente par requête en secondes (défaut 15)")
    ap.add_argument("--delai", type=float, default=0.5,
                    help="pause entre deux requêtes en secondes (défaut 0.5)")
    ap.add_argument("--max", type=int, default=0,
                    help="nombre maximum d'URLs à tester (0 = toutes)")
    ap.add_argument("--strict", action="store_true",
                    help="code de sortie 1 si un lien est mort (404/410)")
    a = ap.parse_args(argv)

    urls, vues = [], set()
    for argument in a.entrees:
        for fichier in chemins(argument):
            if not fichier.exists():
                print(f"{fichier} : fichier introuvable")
                continue
            for url in extraire_urls(fichier):
                if url not in vues:
                    vues.add(url)
                    urls.append(url)
    if a.max > 0:
        urls = urls[:a.max]
    if not urls:
        print("aucune URL à tester")
        return 1

    resultats = []
    for i, url in enumerate(urls):
        if i and a.delai:
            time.sleep(a.delai)
        code, methode, detail = tester(url, a.timeout)
        resultats.append((url, code, classer(code), methode, detail))
        print(f"[{i + 1}/{len(urls)}] {code or '---'} {url}")

    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(sortie, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["url", "code", "statut", "methode", "detail"])
        for url, code, statut, methode, detail in resultats:
            w.writerow([url, code if code is not None else "", statut, methode, detail])

    compte = Counter(statut for _, _, statut, _, _ in resultats)
    print(f"\n{len(resultats)} URL(s) testée(s) : "
          + ", ".join(f"{s} {n}" for s, n in compte.most_common()))
    print(f"CSV écrit dans {sortie}")
    return 1 if a.strict and compte.get("mort") else 0


if __name__ == "__main__":
    sys.exit(main())