# Taxonomie de thèmes — corpus Mélenchon / LFI

Fichier de référence de la classification lexicale. Le classifieur
`scripts/classer_themes.py` applique cette taxonomie aux passages du corpus
(parole de Jean-Luc Mélenchon et textes officiels du programme de La France
insoumise).

## Principes

- 32 thèmes au total, dont `divers`. Chaque thème a un slug français kebab-case.
- Un passage reçoit 1 à 3 thèmes, triés par score décroissant (`--max-themes`,
  défaut 3). `divers` remplace la liste quand aucun thème ne passe le seuil.
- La classification est lexicale et déterministe : mêmes règles, même texte,
  même résultat.
- Les thèmes suivent la réalité du discours de Mélenchon et du programme de
  LFI. Ce n'est pas une ontologie générale.
- Un passage peut cumuler plusieurs thèmes. C'est normal dans un discours
  politique qui relie souvent plusieurs sujets.
- Les exemples de `data/lexique_exemples.jsonl` sont **fictifs**. Ce ne sont
  pas des citations de Mélenchon.

## Conventions de nommage

- Slug en français, kebab-case, sans accent, au singulier ou au pluriel selon
  l'usage courant (`retraites`, `travail`, `median`).
- Un thème par sujet identifiable, pas par mot. « Hôpital » va dans `sante`,
  même si le mot « public » est présent.
- `divers` est un dernier recours, jamais un fourre-tout pour un thème connu.

## Règles de priorité pour les termes ambigus

| Terme | Contexte | Lecture retenue |
|---|---|---|
| retraite | « battre en retraite », « retraite aux flambeaux », « retraite spirituelle » | ignoré pour `retraites` |
| retrait | « retrait des troupes », « retrait d'un projet » | pas `retraites` (seul « retraite » compte) |
| défense | « défense nationale », « ministère de la Défense », « budget de la défense » | `guerre-paix` |
| défense | « défense des droits », « défense des travailleurs », « défense des libertés » | argument : ignoré pour `guerre-paix` |
| nucléaire | « arme nucléaire », « dissuasion nucléaire », « frappe nucléaire », « puissance nucléaire » | `guerre-paix`, pas `energie-nucleaire` |
| nucléaire | « centrale nucléaire », « énergie nucléaire », « EPR », « réacteur » | `energie-nucleaire` |
| sécurité | « sécurité sociale » | `sante` |
| sécurité | « sécurité alimentaire » | `agriculture-alimentation` |
| sécurité | « sécurité » seul, « police », « justice » | `securite-justice` |
| climat | « climat social », « climat politique », « climat des affaires » | ignoré pour `ecologie-planification` |
| marché | « marché du travail » | `travail` |
| marché | « marchés financiers » | `finance-dette` |
| 49.3 | procédure parlementaire | `institutions-6e-republique` |
| OTAN | alliance militaire | `guerre-paix` |
| euro | « euro » seul peut être un montant | seul « zone euro » compte pour `europe` |

## Thèmes

### `retraites`

- **Définition** : système de retraite, âge de départ, pensions, financement.
- **Mots-clés** : retraite, pension, âge de départ, pénibilité, carrière longue, répartition, capitalisation, réforme des retraites, cotisations.
- **Exemples** : âge légal de départ, pension minimale, abrogation d'une réforme, régime spécial.
- **Pourquoi dans le corpus LFI** : Mélenchon en fait un thème de campagne récurrent. LFI défend la retraite par répartition et un départ plus tôt.

### `travail`

- **Définition** : emploi, salaires, conditions de travail, chômage, droit du travail, syndicats.
- **Mots-clés** : SMIC, salaire, salarié, chômage, CDD, intérim, 32 heures, syndicat, grève, licenciement, précarité, assurance chômage.
- **Exemples** : hausse du SMIC, réduction du temps de travail, droits syndicaux.
- **Pourquoi dans le corpus LFI** : LFI place les salaires et la réduction du temps de travail au cœur de son programme.

### `economie-fiscalite`

- **Définition** : impôts, redistribution, capital, entreprises, pouvoir d'achat, modèle économique.
- **Mots-clés** : impôt, taxe, TVA, ISF, superprofits, multinationales, dividendes, actionnaires, capitalisme, austérité, inflation, évasion fiscale.
- **Exemples** : taxation des superprofits, justice fiscale, critique de la finance.
- **Pourquoi dans le corpus LFI** : la redistribution et la critique du capitalisme structurent le discours de Mélenchon.

### `finance-dette`

- **Définition** : dette publique, banques, banque centrale, marchés financiers, budget de l'État.
- **Mots-clés** : dette, déficit, banque, BCE, taux d'intérêt, créanciers, agence de notation, audit de la dette, finances publiques.
- **Exemples** : audit citoyen de la dette, poids des marchés financiers, politique monétaire.
- **Pourquoi dans le corpus LFI** : Mélenchon oppose souvent le budget public aux marchés et propose un audit de la dette.

### `services-publics`

- **Définition** : services publics, fonction publique, privatisations, guichets, statuts publics.
- **Mots-clés** : service public, fonction publique, fonctionnaire, agent public, SNCF, RATP, La Poste, privatisation, statut public.
- **Exemples** : maintien d'un service public ferroviaire, défense des guichets, refus des privatisations.
- **Pourquoi dans le corpus LFI** : la défense des services publics et la critique des privatisations sont centrales chez LFI.

### `sante`

- **Définition** : hôpital, soins, assurance maladie, médicaments, santé mentale.
- **Mots-clés** : santé, hôpital, médecin, infirmier, sécurité sociale, médicament, désert médical, urgences, psychiatrie, EHPAD.
- **Exemples** : lits à l'hôpital, accès aux soins, remboursement.
- **Pourquoi dans le corpus LFI** : l'hôpital public et la Sécurité sociale reviennent dans le programme et les interventions.

### `education`

- **Définition** : école, lycée, université, enseignants, pédagogie, formation.
- **Mots-clés** : école, professeur, enseignant, lycée, collège, université, Parcoursup, bac, élèves, étudiants, bourses.
- **Exemples** : classes surchargées, recrutement d'enseignants, réforme de l'université.
- **Pourquoi dans le corpus LFI** : l'école et l'université sont des sujets réguliers du programme de LFI.

### `ecologie-planification`

- **Définition** : climat, biodiversité, planification écologique, ressources, pollution.
- **Mots-clés** : écologie, climat, biodiversité, planification, bifurcation, artificialisation, eau, forêt, sécheresse, canicule.
- **Exemples** : rénovation des bâtiments, protection des forêts, sobriété.
- **Pourquoi dans le corpus LFI** : la planification écologique et la bifurcation sont des axes majeurs de Mélenchon depuis 2019-2022.

### `energie-nucleaire`

- **Définition** : production et consommation d'énergie, mix électrique, nucléaire, renouvelables, tarifs.
- **Mots-clés** : nucléaire, EPR, centrale, réacteur, électricité, éolien, solaire, hydraulique, gaz, facture d'énergie.
- **Exemples** : parc nucléaire, développement du solaire, hausse des tarifs.
- **Pourquoi dans le corpus LFI** : le nucléaire est un sujet discuté à LFI. Mélenchon parle du mix électrique et des prix de l'énergie.

### `institutions-6e-republique`

- **Définition** : organisation politique du pays, régime, Parlement, présidentialisme.
- **Mots-clés** : 6e République, assemblée constituante, 49.3, Sénat, Assemblée nationale, monarchie présidentielle, Ve République.
- **Exemples** : constituante, suppression du 49.3, mandat unique.
- **Pourquoi dans le corpus LFI** : la Sixième République est un marqueur ancien du discours de Mélenchon.

### `europe`

- **Définition** : Union européenne, traités, règles budgétaires, institutions européennes.
- **Mots-clés** : Union européenne, Bruxelles, Commission européenne, Parlement européen, traité, zone euro, pacte de stabilité, directive.
- **Exemples** : renégociation des traités, critique des règles budgétaires.
- **Pourquoi dans le corpus LFI** : Mélenchon critique les traités européens et les règles budgétaires.

### `international`

- **Définition** : relations internationales hors conflit armé : diplomatie, pays, organisations.
- **Mots-clés** : diplomatie, ONU, États-Unis, Chine, Afrique, Amérique latine, Sahel, Brésil, mondialisation.
- **Exemples** : diplomatie alternative, coopération, relations avec un pays.
- **Pourquoi dans le corpus LFI** : Mélenchon parle souvent de politique étrangère et des pays du Sud.

### `immigration`

- **Définition** : droit des étrangers, asile, séjour, frontières, intégration.
- **Mots-clés** : immigration, migrant, réfugié, asile, titre de séjour, OQTF, régularisation, sans-papiers, frontière, naturalisation.
- **Exemples** : protection du droit d'asile, régularisation des travailleurs.
- **Pourquoi dans le corpus LFI** : les lois immigration et le droit des étrangers sont des sujets fréquents à LFI.

### `laicite`

- **Définition** : rapport entre l'État et les religions, laïcité, signes religieux.
- **Mots-clés** : laïcité, loi de 1905, signe religieux, voile, abaya, islam, musulman, catholique, religion, blasphème.
- **Exemples** : application de la laïcité à l'école, débat sur les signes religieux.
- **Pourquoi dans le corpus LFI** : Mélenchon se dit laïque et ce sujet revient souvent.

### `securite-justice`

- **Définition** : police, justice, prisons, délinquance, procédures.
- **Mots-clés** : police, gendarmerie, justice, prison, tribunal, juge, procès, délinquance, vidéosurveillance, garde à vue.
- **Exemples** : surpopulation carcérale, réforme de la police.
- **Pourquoi dans le corpus LFI** : le programme et les débats parlementaires traitent police, justice et prison.

### `logement`

- **Définition** : logement, loyers, HLM, hébergement, urbanisme.
- **Mots-clés** : logement, loyer, HLM, bail, encadrement, expulsion, sans-abri, hébergement d'urgence, immobilier, locataire.
- **Exemples** : encadrement des loyers, construction de HLM, hébergement d'urgence.
- **Pourquoi dans le corpus LFI** : la crise du logement figure dans le programme de LFI.

### `agriculture-alimentation`

- **Définition** : agriculture, élevage, alimentation, PAC, pêche.
- **Mots-clés** : agriculture, agriculteur, paysan, PAC, élevage, viande, alimentation, pesticide, glyphosate, pêche.
- **Exemples** : revenu des paysans, réduction des pesticides, cantines.
- **Pourquoi dans le corpus LFI** : LFI défend les petits agriculteurs et critique les lobbies agrochimiques.

### `numerique-ia`

- **Définition** : numérique, intelligence artificielle, données, plateformes, réseaux sociaux.
- **Mots-clés** : numérique, intelligence artificielle, algorithme, données, RGPD, GAFA, réseau social, cyber, logiciel libre.
- **Exemples** : encadrement des algorithmes, protection des données.
- **Pourquoi dans le corpus LFI** : les GAFA et l'IA sont des sujets récents et fréquents.

### `median`

- **Définition** : médias, presse, audiovisuel, journalistes, censure.
- **Mots-clés** : média, presse, journaliste, télévision, radio, Bolloré, BFMTV, CNews, audiovisuel public, propagande.
- **Exemples** : concentration des médias, indépendance de la presse.
- **Pourquoi dans le corpus LFI** : Mélenchon critique souvent les médias et leur concentration.

### `outre-mer`

- **Définition** : départements et collectivités d'outre-mer.
- **Mots-clés** : outre-mer, Guadeloupe, Martinique, Guyane, La Réunion, Mayotte, Nouvelle-Calédonie, Kanaky, chlordécone.
- **Exemples** : chlordécone aux Antilles, crise à Mayotte, Nouvelle-Calédonie.
- **Pourquoi dans le corpus LFI** : LFI a un chapitre outre-mer et ces territoires sont régulièrement évoqués.

### `culture`

- **Définition** : arts, création, patrimoine, industries culturelles.
- **Mots-clés** : culture, cinéma, théâtre, musique, artiste, patrimoine, musée, livre, langue française, droit d'auteur.
- **Exemples** : budget de la culture, statut des artistes, musées.
- **Pourquoi dans le corpus LFI** : Mélenchon est auteur et la culture a sa place dans le programme.

### `social-solidarite`

- **Définition** : aides sociales, pauvreté, handicap, familles, protection sociale.
- **Mots-clés** : solidarité, RSA, allocation, aide sociale, handicap, personne âgée, famille, minima sociaux, pauvreté, crèche.
- **Exemples** : revalorisation du RSA, allocation handicap, crèches.
- **Pourquoi dans le corpus LFI** : le programme social de LFI couvre ces sujets.

### `democratie-electorale`

- **Définition** : élections, vote, participation, vie des partis.
- **Mots-clés** : élection, électeur, abstention, suffrage, vote blanc, RIC, référendum, législatives, présidentielle, NUPES.
- **Exemples** : vote blanc, RIC, campagne électorale.
- **Pourquoi dans le corpus LFI** : les élections, l'abstention et la NUPES reviennent souvent.

### `constitution`

- **Définition** : droit constitutionnel, libertés publiques, institutions juridictionnelles.
- **Mots-clés** : constitution, Conseil constitutionnel, état d'urgence, libertés publiques, QPC, état de droit, révision constitutionnelle.
- **Exemples** : censure d'une loi, état d'urgence, liberté d'expression.
- **Pourquoi dans le corpus LFI** : le Conseil constitutionnel, l'état d'urgence et les libertés publiques sont des points juridiques fréquents.

### `guerre-paix`

- **Définition** : conflits armés, armées, dissuasion, interventions.
- **Mots-clés** : guerre, paix, armée, militaire, défense (militaire), OTAN, dissuasion, arme nucléaire, Ukraine, Russie, Gaza, Palestine, cessez-le-feu.
- **Exemples** : cessez-le-feu, budget militaire, dissuasion.
- **Pourquoi dans le corpus LFI** : l'Ukraine, Gaza, l'armement et la dissuasion occupent une place croissante.

### `egalite-discriminations`

- **Définition** : égalité, antiracisme, féminisme, droits LGBT.
- **Mots-clés** : égalité, discrimination, racisme, sexisme, féminicide, violences faites aux femmes, LGBT, homophobie, transphobie, intersectionnalité.
- **Exemples** : violences de genre, antiracisme, mariage pour tous.
- **Pourquoi dans le corpus LFI** : LFI porte ces sujets dans son programme et ses interventions.

### `industrie-production`

- **Définition** : industrie, usines, production, relocalisation.
- **Mots-clés** : industrie, usine, ouvrier, production, relocalisation, réindustrialisation, métallurgie, automobile, acier, sous-traitance.
- **Exemples** : fermeture d'usine, relocalisation, filière.
- **Pourquoi dans le corpus LFI** : la réindustrialisation et les conflits sociaux industriels sont des thèmes du programme et des luttes.

### `transports-mobilite`

- **Définition** : train, routes, avions, transports urbains, mobilités.
- **Mots-clés** : transport, train, TER, TGV, avion, voiture, vélo, bus, métro, autoroute, péage, fret.
- **Exemples** : investissement ferroviaire, vélo, aérien.
- **Pourquoi dans le corpus LFI** : le programme écologique traite le rail, la voiture et l'aérien.

### `ruralites-territoires`

- **Définition** : communes, collectivités, ruralité, quartiers, décentralisation.
- **Mots-clés** : rural, village, commune, maire, métropole, département, région, collectivité, décentralisation, quartier populaire, banlieue.
- **Exemples** : services de proximité, rôle des maires, quartiers populaires.
- **Pourquoi dans le corpus LFI** : les communes rurales, les maires et les quartiers populaires sont évoqués.

### `recherche-science`

- **Définition** : recherche publique et privée, science, innovation.
- **Mots-clés** : recherche, chercheur, CNRS, INSERM, science, innovation, brevet, doctorat, mathématiques.
- **Exemples** : budget de la recherche, liberté académique.
- **Pourquoi dans le corpus LFI** : la recherche publique fait partie du programme.

### `jeunesse`

- **Définition** : jeunes, étudiants, enfance, service national.
- **Mots-clés** : jeunesse, jeune, SNU, service national universel, stage, alternance, génération, enfants, revenu d'émancipation.
- **Exemples** : précarité étudiante, service national, stages.
- **Pourquoi dans le corpus LFI** : la précarité étudiante et le service national sont des sujets.

### `divers`

- **Définition** : passages sans sujet thématique identifiable.
- **Mots-clés** : aucun.
- **Exemples** : salutations, remerciements, anecdotes, transitions, digressions personnelles.
- **Pourquoi dans le corpus LFI** : nécessaire pour ne pas forcer un thème sur un passage court ou hors sujet.
