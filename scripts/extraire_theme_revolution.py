#!/usr/bin/env python3
"""Extrait du corpus OPEN MÉLUCHE les passages qui citent explicitement la Révolution française.

Critère : au moins un marqueur historique explicite (année 1789-1794, Bastille,
Robespierre, jacobins, sans-culottes, Ancien Régime, Convention nationale...).
Les mentions modernes de l'Assemblée nationale ou d'une assemblée constituante
ne comptent pas : elles ne désignent pas la Révolution.
Sortie : site/revolution-francaise/data/passages.json + rapport sur la sortie standard.
"""
import json, re, unicodedata, collections, os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(RACINE, "data", "kb.jsonl")
SORTIE = os.path.join(RACINE, "site", "revolution-francaise", "data", "passages.json")

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("\u2019", "'")

MARQUEURS = {
 "Révolution française": r"r[ée]volution fran[çc]aise",
 "1789": r"\b1789\b", "1791": r"\b1791\b", "1792": r"\b1792\b",
 "1793": r"\b1793\b", "1794": r"\b1794\b",
 "Bastille": r"bastille", "Robespierre": r"robespierre", "Danton": r"danton",
 "jacobins": r"jacobin", "montagnards": r"montagnard", "girondins": r"girondin",
 "sans-culottes": r"sans-culotte", "Thermidor": r"thermidor", "Valmy": r"valmy",
 "Convention nationale": r"convention nationale", "Ancien Régime": r"ancien r[ée]gime",
 "Comité de salut public": r"comit[ée] de salut public", "Marat": r"\bmarat\b",
 "Saint-Just": r"saint-just", "14 juillet": r"14 juillet",
 "suffrage censitaire": r"suffrage censitaire", "tiers état": r"tiers[- ]\u00e9tat",
}

rows = []
for ligne in open(KB, encoding="utf-8"):
    if not ligne.strip():
        continue
    e = json.loads(ligne)
    t = norm(e["claim"])
    ms = [nom for nom, rx in MARQUEURS.items() if re.search(rx, t)]
    if ms:
        rows.append(dict(e, marqueurs=ms))

rows.sort(key=lambda r: (r.get("date") or "", r["id"]), reverse=True)
os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
with open(SORTIE, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

compte = collections.Counter(m for r in rows for m in r["marqueurs"])
print(f"{len(rows)} passages écrits dans {SORTIE}")
print("marqueurs :", json.dumps(dict(compte.most_common()), ensure_ascii=False))
print("sources :", json.dumps(dict(collections.Counter(r["source_type"] for r in rows)), ensure_ascii=False))
print("période :", min((r["date"] for r in rows if r["date"]), default=None), "->", max((r["date"] for r in rows if r["date"]), default=None))
