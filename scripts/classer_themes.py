#!/usr/bin/env python3
"""Classe les passages du corpus Mélenchon/LFI par thème.

Lit un JSONL (data/kb.jsonl par défaut), remplit le champ « theme »
(1 à 3 slugs, ou ["divers"]) et écrit le JSONL enrichi.

La classification est lexicale : normalisation des accents et de la casse,
lexique aligné sur data/themes_taxonomie.md, règles de priorité pour les
termes ambigus. Un même texte donne toujours le même résultat.

  python scripts/classer_themes.py --entree data/kb.jsonl --vers data/kb_themes.jsonl
  python scripts/classer_themes.py --entree data/kb.jsonl --dry-run --seuil 2
"""
import argparse
import json
import os
import re
import sys
import unicodedata

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTREE_DEFAUT = os.path.join(RACINE, "data", "kb.jsonl")

# --- Lexique : thème -> liste de (motif normalisé, poids) ---------------------
# Poids 1 = mot seul, 2 = expression (plus spécifique).
# Les motifs sont écrits sans accent ni majuscule : voir normaliser().
LEXIQUE = {
    "retraites": [
        (r"\bretraites?\b", 1),
        (r"\bpensions? de retraite\b", 2),
        (r"\b(?:age|ages) de depart\b", 2),
        (r"\bdepart (?:a la |en )?retraite\b", 2),
        (r"\bcarrieres? longues?\b", 2),
        (r"\bpenibilite\b", 1),
        (r"\bregimes? de retraite\b", 2),
        (r"\breforme des retraites\b", 2),
        (r"\bretraite par repartition\b", 2),
        (r"\bretraite par capitalisation\b", 2),
        (r"\bminimum contributif\b", 2),
        (r"\bcotisations? retraite\b", 2),
    ],
    "travail": [
        (r"\btravail\b", 1),
        (r"\btravailleurs?\b", 1),
        (r"\bsalaires?\b", 1),
        (r"\bsalaries?\b", 1),
        (r"\bsmic\b", 2),
        (r"\bchomage\b", 1),
        (r"\bchomeurs?\b", 1),
        (r"\bcdi\b", 1),
        (r"\bcdd\b", 1),
        (r"\binterim\b", 1),
        (r"\b32 heures\b", 2),
        (r"\btemps de travail\b", 2),
        (r"\bsyndicats?\b", 1),
        (r"\bgreve\b", 1),
        (r"\blicenciements?\b", 1),
        (r"\bprecarite\b", 1),
        (r"\bassurance chomage\b", 2),
        (r"\bemploi\b", 1),
        (r"\buberisation\b", 2),
        (r"\bconditions de travail\b", 2),
        (r"\bmarche du travail\b", 2),
    ],
    "economie-fiscalite": [
        (r"\bimpots?\b", 1),
        (r"\bfiscalite\b", 1),
        (r"\btaxes?\b", 1),
        (r"\btva\b", 1),
        (r"\bisf\b", 1),
        (r"\bcsg\b", 1),
        (r"\bsuperprofits?\b", 2),
        (r"\bmultinationales?\b", 1),
        (r"\bdividendes?\b", 1),
        (r"\bactionnaires?\b", 1),
        (r"\bcapitalisme\b", 1),
        (r"\bcapitalistes?\b", 1),
        (r"\bliberalisme\b", 1),
        (r"\bausterite\b", 1),
        (r"\bnationalisations?\b", 1),
        (r"\bpouvoir d achat\b", 2),
        (r"\binflation\b", 1),
        (r"\bevasion fiscale\b", 2),
        (r"\bparadis fiscaux?\b", 2),
        (r"\bredistribution\b", 1),
        (r"\bprofits?\b", 1),
        (r"\bpatronat\b", 1),
        (r"\bentreprises?\b", 1),
        (r"\briches\b", 1),
    ],
    "finance-dette": [
        (r"\bdette\b", 1),
        (r"\bdette publique\b", 2),
        (r"\bdeficit\b", 1),
        (r"\bbanques?\b", 1),
        (r"\bbce\b", 1),
        (r"\bbanque centrale\b", 2),
        (r"\bmarches? financiers?\b", 2),
        (r"\btaux d interet\b", 2),
        (r"\bcreanciers?\b", 1),
        (r"\bagences? de notation\b", 2),
        (r"\baudit de la dette\b", 2),
        (r"\bemprunts?\b", 1),
        (r"\bbudget de l etat\b", 2),
        (r"\bloi de finances\b", 2),
        (r"\bfinances publiques\b", 2),
        (r"\bdepenses publiques\b", 2),
        (r"\bcapitalisation boursiere\b", 2),
    ],
    "services-publics": [
        (r"\bservices? publics?\b", 2),
        (r"\bfonction publique\b", 2),
        (r"\bfonctionnaires?\b", 1),
        (r"\bagents publics?\b", 2),
        (r"\bsncf\b", 1),
        (r"\bratp\b", 1),
        (r"\bla poste\b", 1),
        (r"\bprivatisations?\b", 1),
        (r"\bguichets?\b", 1),
        (r"\bregies?\b", 1),
        (r"\bstatut public\b", 2),
        (r"\bsecteur public\b", 2),
    ],
    "sante": [
        (r"\bsante\b", 1),
        (r"\bhopit(?:al|aux)\b", 1),
        (r"\bmedecins?\b", 1),
        (r"\bmedicaments?\b", 1),
        (r"\bsecurite sociale\b", 2),
        (r"\bmutuelles?\b", 1),
        (r"\bdeserts? medicaux?\b", 2),
        (r"\burgences\b", 1),
        (r"\bpsychiatrie\b", 1),
        (r"\behpad\b", 1),
        (r"\bdependance\b", 1),
        (r"\bsoignants?\b", 1),
        (r"\binfirmiers?\b", 1),
        (r"\bmaladie\b", 1),
        (r"\bsante mentale\b", 2),
        (r"\bvaccins?\b", 1),
        (r"\bpharmaceutiques?\b", 1),
        (r"\bmaternite\b", 1),
        (r"\bsoins?\b", 1),
    ],
    "education": [
        (r"\becole\b", 1),
        (r"\benseignants?\b", 1),
        (r"\bprofesseurs?\b", 1),
        (r"\bcollege\b", 1),
        (r"\blycee\b", 1),
        (r"\buniversite\b", 1),
        (r"\bparcoursup\b", 2),
        (r"\bbaccalaureat\b", 2),
        (r"\beleves?\b", 1),
        (r"\beducation nationale\b", 2),
        (r"\bpedagogie\b", 1),
        (r"\betudiants?\b", 1),
        (r"\bapprentissage\b", 1),
        (r"\bcreches?\b", 1),
        (r"\bharcelement scolaire\b", 2),
        (r"\bformation professionnelle\b", 2),
        (r"\bbourses? (?:scolaires?|etudiantes?)\b", 2),
        (r"\bmanuels scolaires\b", 2),
    ],
    "ecologie-planification": [
        (r"\becologie\b", 1),
        (r"\bclimat\b", 1),
        (r"\breechauffement climatique\b", 2),
        (r"\bbiodiversite\b", 1),
        (r"\bplanification ecologique\b", 2),
        (r"\bplanification\b", 1),
        (r"\bbifurcation\b", 1),
        (r"\bartificialisation\b", 1),
        (r"\beaux?\b", 1),
        (r"\bsecheresse\b", 1),
        (r"\bforets?\b", 1),
        (r"\bpollution\b", 1),
        (r"\bdechets\b", 1),
        (r"\bcanicule\b", 1),
        (r"\binondations?\b", 1),
        (r"\brenovation energetique\b", 2),
        (r"\btransition ecologique\b", 2),
        (r"\blimites planetaires\b", 2),
    ],
    "energie-nucleaire": [
        (r"\bnucleaire\b", 1),
        (r"\bepr\b", 1),
        (r"\bcentrales? nucleaires?\b", 2),
        (r"\breacteurs?\b", 1),
        (r"\belectricite\b", 1),
        (r"\bsolaire\b", 1),
        (r"\beolien(?:ne)?s?\b", 1),
        (r"\bhydraulique\b", 1),
        (r"\bhydrogene\b", 1),
        (r"\bgaz\b", 1),
        (r"\bpetrole\b", 1),
        (r"\bfacture d energie\b", 2),
        (r"\btarifs? reglementes?\b", 2),
        (r"\bmix energetique\b", 2),
        (r"\breseau electrique\b", 2),
        (r"\bbarrages?\b", 1),
        (r"\benergies? renouvelables?\b", 1),
        (r"\btransition energetique\b", 2),
    ],
    "institutions-6e-republique": [
        (r"\b6e republique\b", 2),
        (r"\bsixieme republique\b", 2),
        (r"\bassemblee constituante\b", 2),
        (r"\bconstituante\b", 1),
        (r"\b49 3\b", 1),
        (r"\bsenat\b", 1),
        (r"\bassemblee nationale\b", 1),
        (r"\bpresidentialisme\b", 1),
        (r"\bmonarchie presidentielle\b", 2),
        (r"\bve republique\b", 2),
        (r"\bcinquieme republique\b", 2),
        (r"\bcoup d etat\b", 2),
        (r"\bordonnances?\b", 1),
        (r"\bmandat unique\b", 2),
        (r"\bregime presidentiel\b", 2),
    ],
    "europe": [
        (r"\beurope\b", 1),
        (r"\beuropeen(?:ne)?s?\b", 1),
        (r"\bunion europeenne\b", 2),
        (r"\bue\b", 1),
        (r"\bbruxelles\b", 1),
        (r"\bcommission europeenne\b", 2),
        (r"\bparlement europeen\b", 2),
        (r"\btraites? europeens?\b", 2),
        (r"\bzone euro\b", 2),
        (r"\bmarche unique\b", 2),
        (r"\bpacte de stabilite\b", 2),
        (r"\bregles? budgetaires\b", 1),
        (r"\beurozone\b", 1),
        (r"\bbrexit\b", 1),
        (r"\ballemagne\b", 1),
        (r"\bdirectives? europeennes?\b", 2),
    ],
    "international": [
        (r"\binternational\b", 1),
        (r"\bdiplomatie\b", 1),
        (r"\bonu\b", 1),
        (r"\betats unis\b", 2),
        (r"\bchine\b", 1),
        (r"\bafrique\b", 1),
        (r"\bamerique latine\b", 2),
        (r"\bsahel\b", 1),
        (r"\bbresil\b", 1),
        (r"\bvenezuela\b", 1),
        (r"\bambassades?\b", 1),
        (r"\bmondialisation\b", 1),
        (r"\bimperialisme\b", 1),
        (r"\bfrancophonie\b", 1),
        (r"\bcooperation internationale\b", 2),
        (r"\binde\b", 1),
        (r"\bjapon\b", 1),
        (r"\biran\b", 1),
    ],
    "immigration": [
        (r"\bimmigration\b", 1),
        (r"\bimmigres?\b", 1),
        (r"\bmigrants?\b", 1),
        (r"\brefugies?\b", 1),
        (r"\basile\b", 1),
        (r"\btitres? de sejour\b", 2),
        (r"\boqtf\b", 2),
        (r"\bregularisation\b", 1),
        (r"\bsans papiers\b", 2),
        (r"\bfrontieres?\b", 1),
        (r"\bnaturalisation\b", 1),
        (r"\bdemandeurs? d asile\b", 2),
        (r"\bschengen\b", 1),
        (r"\bretention\b", 1),
        (r"\bloi immigration\b", 2),
        (r"\bexil\b", 1),
    ],
    "laicite": [
        (r"\blaicite\b", 1),
        (r"\bloi de 1905\b", 2),
        (r"\bsignes? religieux?\b", 2),
        (r"\bvoile\b", 1),
        (r"\babaya\b", 1),
        (r"\bproselytisme\b", 1),
        (r"\bislam\b", 1),
        (r"\bmusulmans?\b", 1),
        (r"\bcatholiques?\b", 1),
        (r"\beglises?\b", 1),
        (r"\bsynagogues?\b", 1),
        (r"\breligions?\b", 1),
        (r"\bblaspheme\b", 1),
        (r"\bconcordat\b", 1),
        (r"\bseparatisme\b", 1),
        (r"\bclericalisme\b", 1),
    ],
    "securite-justice": [
        (r"\bpolice\b", 1),
        (r"\bgendarmerie\b", 1),
        (r"\bjustice\b", 1),
        (r"\bprisons?\b", 1),
        (r"\btribunaux?\b", 1),
        (r"\bjuges?\b", 1),
        (r"\bproces\b", 1),
        (r"\bdelinquance\b", 1),
        (r"\bvideosurveillance\b", 1),
        (r"\bgarde a vue\b", 2),
        (r"\bcrimes?\b", 1),
        (r"\bviolences? policieres?\b", 2),
        (r"\bavocats?\b", 1),
        (r"\bcasier\b", 1),
        (r"\bpeines?\b", 1),
        (r"\bdetention\b", 1),
    ],
    "logement": [
        (r"\blogements?\b", 1),
        (r"\bloyers?\b", 1),
        (r"\bhlm\b", 1),
        (r"\bbaux?\b", 1),
        (r"\bencadrement des loyers\b", 2),
        (r"\bexpulsions?\b", 1),
        (r"\bsans abri\b", 2),
        (r"\bsdf\b", 1),
        (r"\bhebergement d urgence\b", 2),
        (r"\bimmobilier\b", 1),
        (r"\blocataires?\b", 1),
        (r"\bproprietaires?\b", 1),
        (r"\binsalubrite\b", 1),
        (r"\bfoncier\b", 1),
        (r"\bairbnb\b", 1),
    ],
    "agriculture-alimentation": [
        (r"\bagriculture\b", 1),
        (r"\bagriculteurs?\b", 1),
        (r"\bpaysans?\b", 1),
        (r"\bpac\b", 1),
        (r"\belevage\b", 1),
        (r"\bviande\b", 1),
        (r"\balimentation\b", 1),
        (r"\bpesticides?\b", 1),
        (r"\bglyphosate\b", 1),
        (r"\bpeche\b", 1),
        (r"\babattoirs?\b", 1),
        (r"\bmethanisation\b", 1),
        (r"\bsemences?\b", 1),
        (r"\bsecurite alimentaire\b", 2),
        (r"\bagriculture bio\b", 2),
        (r"\bcantines?\b", 1),
        (r"\bexploitations? agricoles?\b", 2),
    ],
    "numerique-ia": [
        (r"\bnumerique\b", 1),
        (r"\bintelligence artificielle\b", 2),
        (r"\bia\b", 1),
        (r"\balgorithmes?\b", 1),
        (r"\bdonnees?\b", 1),
        (r"\brgpd\b", 2),
        (r"\bgafa\b", 2),
        (r"\bgoogle\b", 1),
        (r"\bamazon\b", 1),
        (r"\breseaux sociaux\b", 2),
        (r"\btiktok\b", 1),
        (r"\bcyber\w*\b", 1),
        (r"\bsmartphones?\b", 1),
        (r"\blogiciels? libres?\b", 2),
        (r"\brobots?\b", 1),
        (r"\bcloud\b", 1),
    ],
    "median": [
        (r"\bmedias?\b", 1),
        (r"\bpresse\b", 1),
        (r"\bjournalistes?\b", 1),
        (r"\btelevision\b", 1),
        (r"\bradio\b", 1),
        (r"\bbfmtv\b", 1),
        (r"\bcnews\b", 1),
        (r"\bbollore\b", 1),
        (r"\bhanouna\b", 1),
        (r"\baudiovisuel public\b", 2),
        (r"\barcom\b", 1),
        (r"\bpublicite\b", 1),
        (r"\bfake news\b", 2),
        (r"\binfox\w*\b", 1),
        (r"\bcensure\b", 1),
        (r"\bfigaro\b", 1),
        (r"\bpropagande\b", 1),
    ],
    "outre-mer": [
        (r"\boutre mer\b", 2),
        (r"\bguadeloupe\b", 1),
        (r"\bmartinique\b", 1),
        (r"\bguyane\b", 1),
        (r"\bla reunion\b", 1),
        (r"\bmayotte\b", 1),
        (r"\bnouvelle caledonie\b", 2),
        (r"\bkanaky\b", 1),
        (r"\btahiti\b", 1),
        (r"\bpolynesie\b", 1),
        (r"\bchlordecone\b", 1),
        (r"\bbeke\b", 1),
        (r"\bcyclone\b", 1),
        (r"\bmarronnage\b", 1),
        (r"\bantilles\b", 1),
    ],
    "culture": [
        (r"\bculture\b", 1),
        (r"\bcinema\b", 1),
        (r"\btheatre\b", 1),
        (r"\bmusique\b", 1),
        (r"\bartistes?\b", 1),
        (r"\bcreation artistique\b", 2),
        (r"\bpatrimoine\b", 1),
        (r"\bmusees?\b", 1),
        (r"\blivres?\b", 1),
        (r"\blangue francaise\b", 2),
        (r"\bdroit d auteur\b", 2),
        (r"\bspectacle\b", 1),
        (r"\bopera\b", 1),
        (r"\bhip hop\b", 1),
        (r"\beducation artistique\b", 2),
    ],
    "social-solidarite": [
        (r"\bsolidarite\b", 1),
        (r"\brsa\b", 1),
        (r"\ballocations?\b", 1),
        (r"\baide sociale\b", 2),
        (r"\bhandicap\w*\b", 1),
        (r"\bpersonnes? agees?\b", 2),
        (r"\bfamille\b", 1),
        (r"\bminima sociaux\b", 2),
        (r"\bpauvrete\b", 1),
        (r"\bprecarite\b", 1),
        (r"\bassociations?\b", 1),
        (r"\bcreches?\b", 1),
        (r"\bprotection de l enfance\b", 2),
        (r"\bcmu\b", 1),
        (r"\bdependance\b", 1),
        (r"\bexclusion\b", 1),
    ],
    "democratie-electorale": [
        (r"\belections?\b", 1),
        (r"\belecteurs?\b", 1),
        (r"\babstention\b", 1),
        (r"\bsuffrage\b", 1),
        (r"\bvote blanc\b", 2),
        (r"\bric\b", 1),
        (r"\breferendum\b", 1),
        (r"\bscrutin\b", 1),
        (r"\blegislatives?\b", 1),
        (r"\bpresidentielle\b", 1),
        (r"\bmunicipales?\b", 1),
        (r"\bcirconscription\b", 1),
        (r"\bnupes\b", 1),
        (r"\bcampagne electorale\b", 2),
        (r"\bsondages?\b", 1),
        (r"\bprocuration\b", 1),
        (r"\bvote\b", 1),
    ],
    "constitution": [
        (r"\bconstitution\b", 1),
        (r"\bconseil constitutionnel\b", 2),
        (r"\betat d urgence\b", 2),
        (r"\blibertes publiques\b", 2),
        (r"\bqpc\b", 1),
        (r"\bcontrole de constitutionnalite\b", 2),
        (r"\bpreambule\b", 1),
        (r"\bcharte\b", 1),
        (r"\bdroits fondamentaux\b", 2),
        (r"\brevision constitutionnelle\b", 2),
        (r"\bdecret\b", 1),
        (r"\bcours? supreme\b", 2),
        (r"\betat de droit\b", 2),
        (r"\blibertes? d expression\b", 2),
    ],
    "guerre-paix": [
        (r"\bguerre\b", 1),
        (r"\bpaix\b", 1),
        (r"\barmees?\b", 1),
        (r"\bmilitaires?\b", 1),
        (r"\bdefense\b", 1),
        (r"\botan\b", 1),
        (r"\bdissuasion\b", 1),
        (r"\barme nucleaire\b", 2),
        (r"\bogives?\b", 1),
        (r"\bmissiles?\b", 1),
        (r"\bdrone(?:s)?\b", 1),
        (r"\bukraine\b", 1),
        (r"\brussie\b", 1),
        (r"\bgaza\b", 1),
        (r"\bpalestine\b", 1),
        (r"\bisrael\b", 1),
        (r"\bgenocide\b", 1),
        (r"\bcessez le feu\b", 2),
        (r"\bembargo\b", 1),
        (r"\bsoldats?\b", 1),
        (r"\bconflits?\b", 1),
        (r"\boccupation\b", 1),
        (r"\bresolution de l onu\b", 2),
        (r"\bbudget militaire\b", 2),
        (r"\bindustrie d armement\b", 2),
        (r"\btroupes?\b", 1),
        (r"\boffensive\b", 1),
        (r"\bimperialisme\b", 1),
        (r"\bpuissance nucleaire\b", 2),
        (r"\bservice militaire\b", 2),
    ],
    "egalite-discriminations": [
        (r"\begalite\b", 1),
        (r"\bdiscriminations?\b", 1),
        (r"\bracisme\b", 1),
        (r"\bsexisme\b", 1),
        (r"\bfeminicides?\b", 1),
        (r"\bviolences faites aux femmes\b", 2),
        (r"\blgbt\b", 1),
        (r"\bhomophobie\b", 1),
        (r"\btransphobie\b", 1),
        (r"\bintersectionnalite\b", 1),
        (r"\bdecolonial\w*\b", 1),
        (r"\bviolences policieres\b", 2),
        (r"\bantiracisme\b", 1),
        (r"\bfeminisme\b", 1),
        (r"\bdroits des femmes\b", 2),
        (r"\bmariage pour tous\b", 2),
        (r"\bislamophobie\b", 1),
    ],
    "industrie-production": [
        (r"\bindustrie\b", 1),
        (r"\busines?\b", 1),
        (r"\bouvriers?\b", 1),
        (r"\bproduction\b", 1),
        (r"\brelocalisations?\b", 1),
        (r"\breindustrialisation\b", 1),
        (r"\bmetallurgie\b", 1),
        (r"\bautomobile\b", 1),
        (r"\bacier\b", 1),
        (r"\bchimie\b", 1),
        (r"\bfermeture d usine\b", 2),
        (r"\bsous traitance\b", 2),
        (r"\bsouverainete industrielle\b", 2),
    ],
    "transports-mobilite": [
        (r"\btransports?\b", 1),
        (r"\btrains?\b", 1),
        (r"\bter\b", 1),
        (r"\btgv\b", 1),
        (r"\bligne ferroviaire\b", 2),
        (r"\bavions?\b", 1),
        (r"\bvoitures?\b", 1),
        (r"\bvelo\b", 1),
        (r"\bpistes? cyclables?\b", 2),
        (r"\bbus\b", 1),
        (r"\bmetro\b", 1),
        (r"\brer\b", 1),
        (r"\bautoroutes?\b", 1),
        (r"\bpeages?\b", 1),
        (r"\bfret\b", 1),
        (r"\bmobilite\b", 1),
        (r"\bpermis\b", 1),
        (r"\bcovoiturage\b", 1),
        (r"\bzone a faibles emissions\b", 2),
    ],
    "ruralites-territoires": [
        (r"\brural\w*\b", 1),
        (r"\bvillages?\b", 1),
        (r"\bcommunes?\b", 1),
        (r"\bmaires?\b", 1),
        (r"\bmetropoles?\b", 1),
        (r"\bdepartements?\b", 1),
        (r"\bregions?\b", 1),
        (r"\bcollectivites?\b", 1),
        (r"\bdecentralisation\b", 1),
        (r"\bdesertification\b", 1),
        (r"\bproximite\b", 1),
        (r"\bquartiers? populaires?\b", 2),
        (r"\bbanlieues?\b", 1),
        (r"\bperipherie\b", 1),
        (r"\bmontagne\b", 1),
        (r"\blittoral\b", 1),
        (r"\bmaison france services\b", 2),
    ],
    "recherche-science": [
        (r"\brecherche\b", 1),
        (r"\bchercheurs?\b", 1),
        (r"\bcnrs\b", 1),
        (r"\binserm\b", 1),
        (r"\bscience\b", 1),
        (r"\bscientifiques?\b", 1),
        (r"\binnovation\b", 1),
        (r"\bbrevets?\b", 1),
        (r"\bdoctorat\b", 1),
        (r"\bfinancement de la recherche\b", 2),
        (r"\bmathematiques\b", 1),
        (r"\bastrophysique\b", 1),
        (r"\bclimatologie\b", 1),
    ],
    "jeunesse": [
        (r"\bjeunesse\b", 1),
        (r"\bjeunes?\b", 1),
        (r"\bsnu\b", 1),
        (r"\bservice national universel\b", 2),
        (r"\bservice national\b", 2),
        (r"\bstages?\b", 1),
        (r"\balternance\b", 1),
        (r"\bemploi des jeunes\b", 2),
        (r"\benfants?\b", 1),
        (r"\bados?\b", 1),
        (r"\bprecarite etudiante\b", 2),
        (r"\brevenu d emancipation\b", 2),
    ],
}


def normaliser(texte):
    """Minuscules, sans accents, ponctuation réduite à des espaces."""
    texte = (texte or "").replace("’", "'")
    texte = unicodedata.normalize("NFKD", texte)
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    texte = texte.lower().replace("'", " ")
    texte = re.sub(r"[^a-z0-9]+", " ", texte)
    return " " + texte.strip() + " "


def faux_positif(theme, texte, m):
    """Règles de priorité pour les termes ambigus.

    Retourne True si l'occurrence m ne doit pas compter pour theme.
    Les règles sont documentées dans data/themes_taxonomie.md.
    """
    mot = m.group(0)
    avant = texte[max(0, m.start() - 40):m.start()]
    apres = texte[m.end():m.end() + 40]

    if mot.startswith("retraite"):
        # « battre en retraite » ou « retraite aux flambeaux » : pas une pension.
        if re.search(r"\bbatt\w* en\s*$", avant):
            return True
        if re.match(r"\s+(?:aux flambeaux|spirituelle)\b", apres):
            return True
        if re.search(r"\bsonn\w* la\s*$", avant):
            return True

    if mot == "defense":
        # Militaire seulement dans un contexte de défense. Sinon « défense » est
        # un argument (« défense des droits », « défense de la laïcité ») : ignoré.
        contexte = avant[-30:] + " " + apres[:30]
        if not re.search(r"\b(?:nationale|militaire|armees?|armement|otan|aerienne|"
                         r"antimissile|missiles?|forces?|budget|ministere|ministre|"
                         r"industrie|base|pays|nation|frontieres?|guerre|europeenne)\b", contexte):
            return True

    if mot == "nucleaire" and theme == "energie-nucleaire":
        # Le nucléaire militaire appartient à guerre-paix.
        if re.search(r"\b(?:armes?|dissuasion|frappe|guerre|ogives?|essais?|puissance)\s*$", avant):
            return True
        if re.match(r"\s+militaire\b", apres):
            return True

    if mot == "securite":
        # « sécurité sociale » -> santé ; « sécurité alimentaire » -> agriculture.
        if re.match(r"\s+(?:sociale|alimentaire)\b", apres):
            return True

    if mot == "climat":
        # « climat social » n'est pas le climat écologique.
        if re.match(r"\s+(?:social|politique|des affaires)\b", apres):
            return True

    if mot == "censure" and theme == "median":
        # Censure constitutionnelle ou motion de censure : pas les médias.
        if re.search(r"\b(?:conseil constitutionnel|motion)\b", avant):
            return True
        if re.match(r"\s+(?:de la loi|du gouvernement)\b", apres):
            return True

    if mot.startswith("urgence") and theme == "sante":
        # « état d'urgence » relève de la constitution, pas de l'hôpital.
        if re.search(r"\betat d\s*$", avant):
            return True

    return False


def classer(texte, seuil=1.0, max_themes=3):
    """Retourne 1 à max_themes slugs, ou ["divers"] si rien ne passe le seuil."""
    texte = normaliser(texte)
    scores, positions = {}, {}
    for theme, motifs in LEXIQUE.items():
        for motif, poids in motifs:
            # Un motif compte une fois, même s'il revient plusieurs fois.
            for m in re.finditer(motif, texte):
                if faux_positif(theme, texte, m):
                    continue
                scores[theme] = scores.get(theme, 0) + poids
                positions.setdefault(theme, m.start())
                break
    gardes = [(t, s) for t, s in scores.items() if s >= seuil]
    # Tri stable : score, puis première occurrence, puis slug.
    gardes.sort(key=lambda x: (-x[1], positions[x[0]], x[0]))
    return [t for t, _ in gardes[:max_themes]] or ["divers"]


def lire_jsonl(chemin):
    entrees = []
    with open(chemin, encoding="utf-8-sig") as f:
        for n, ligne in enumerate(f, 1):
            ligne = ligne.strip()
            if not ligne:
                continue
            try:
                entrees.append(json.loads(ligne))
            except json.JSONDecodeError as e:
                raise SystemExit(f"{chemin}:{n} : JSON invalide ({e.msg})")
    return entrees


def ecrire_jsonl(entrees, chemin):
    lignes = [json.dumps(e, ensure_ascii=False) for e in entrees]
    if not chemin:
        for ligne in lignes:
            print(ligne)
        return
    os.makedirs(os.path.dirname(os.path.abspath(chemin)), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        for ligne in lignes:
            f.write(ligne + "\n")
    print(f"{len(lignes)} passages écrits dans {chemin}")


def resume(resultats):
    comptes = {}
    for r in resultats:
        for th in r["theme"]:
            comptes[th] = comptes.get(th, 0) + 1
    divers = sum(1 for r in resultats if r["theme"] == ["divers"])
    print(f"{len(resultats)} passages, {divers} en « divers »")
    for th, n in sorted(comptes.items(), key=lambda x: (-x[1], x[0])):
        print(f"  {th:30} {n}")


def main(argv=None):
    # Accents corrects quand la sortie est redirigée sous Windows.
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description="Classe les passages Mélenchon/LFI par thème.")
    ap.add_argument("--entree", default=ENTREE_DEFAUT,
                    help="JSONL à classer (défaut : data/kb.jsonl)")
    ap.add_argument("--vers", default=None,
                    help="JSONL de sortie (défaut : sortie standard)")
    ap.add_argument("--seuil", type=float, default=1.0,
                    help="score minimal pour garder un thème (défaut : 1.0)")
    ap.add_argument("--max-themes", type=int, default=3,
                    help="nombre maximal de thèmes par passage (défaut : 3)")
    ap.add_argument("--dry-run", action="store_true",
                    help="ne rien écrire, afficher seulement le résumé")
    a = ap.parse_args(argv)
    if a.max_themes < 1:
        ap.error("--max-themes doit être supérieur ou égal à 1")
    if not os.path.exists(a.entree):
        ap.error(f"entrée introuvable : {a.entree} (utiliser --entree)")

    resultats = []
    for entree in lire_jsonl(a.entree):
        texte = entree.get("claim") or entree.get("texte") or entree.get("quote") or ""
        sortie = dict(entree)
        sortie["theme"] = classer(texte, a.seuil, a.max_themes)
        resultats.append(sortie)

    if a.dry_run:
        resume(resultats)
        return 0
    ecrire_jsonl(resultats, a.vers)
    return 0


if __name__ == "__main__":
    sys.exit(main())
