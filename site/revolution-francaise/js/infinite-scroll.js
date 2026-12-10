/**
 * infinite-scroll.js
 * Fil de lecture infini de la page « Révolution française » (OPEN MÉLUCHE).
 * Module IIFE sans dépendance : lit les passages de
 * <script type="application/json" id="passages-data">, les rend par lots de 8,
 * et charge la suite quand #sentinel approche du viewport (IntersectionObserver,
 * rootMargin 400px). #charger-plus sert de secours si l'API est indisponible ou
 * après une erreur de rendu.
 *
 * Deux rendus, un seul contrat de nommage (.rev-card, .rev-card__texte,
 * .rev-card__meta, .rev-card__source, .rev-card__type, .rev-card__date,
 * .rev-card__marqueurs, .rev-chip, .rev-card__lien) :
 *   - si <template id="gabarit-carte"> existe, la carte est un clone du gabarit,
 *     rempli champ par champ, jamais avec innerHTML ;
 *   - sinon, la carte est construite élément par élément avec les mêmes classes.
 *
 * API publique : window.RevInfiniteScroll
 *   init()        Démarre le fil (idempotent : jamais deux fois le même id).
 *   chargerLot()  Rend le lot suivant, renvoie le nombre de cartes ajoutées.
 *   observateurs  { sentinelle, cartes } : IntersectionObserver utilisés,
 *                 ou null quand l'API n'est pas disponible.
 *
 * Éléments attendus : #passages-data, #fil, #sentinel, #statut (aria-live
 * polite), #charger-plus, et éventuellement #gabarit-carte.
 * Tout texte est injecté via textContent.
 */
(function () {
  "use strict";

  const LOT = 8;          // cartes par lot
  const dom = {};         // éléments de la page
  const observateurs = { sentinelle: null, cartes: null };

  let passages = [];      // passages valides, ids uniques, ordre d'origine
  let index = 0;          // prochain passage à rendre
  let rendus = new Set(); // ids déjà affichés (garde-fou anti-doublon)
  let termine = false;    // tout le fil est rendu
  let gabarit = null;     // <template id="gabarit-carte">, ou null

  // Préférence système : pas d'apparition animée si demandée.
  const mouvementReduit = window.matchMedia
    ? window.matchMedia("(prefers-reduced-motion: reduce)")
    : { matches: false };

  function messageStatut(texte) {
    if (dom.statut) dom.statut.textContent = texte;
  }

  // Date ISO en français, et sa valeur normalisée pour <time datetime>.
  // Renvoie null si la date est absente ou illisible : mieux vaut pas de date
  // qu'une date fausse ou un « Invalid Date » à l'écran.
  function decoderDate(valeur, precision) {
    if (typeof valeur !== "string") return null;
    const brut = valeur.trim();
    const morceaux = /^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$/.exec(brut);
    if (!morceaux) return null;
    const annee = Number(morceaux[1]);
    const mois = morceaux[2] ? Number(morceaux[2]) : null;
    const jour = morceaux[3] ? Number(morceaux[3]) : null;
    if (mois !== null && (mois < 1 || mois > 12)) return null;
    const date = new Date(annee, (mois || 1) - 1, jour || 1);
    if (Number.isNaN(date.getTime())) return null;
    if (jour !== null && date.getDate() !== jour) return null; // 31 février, etc.
    // La précision annoncée ne peut que réduire le détail affiché.
    let options;
    if (precision === "year" || mois === null) options = { year: "numeric" };
    else if (precision === "month" || jour === null) options = { year: "numeric", month: "long" };
    else options = { day: "numeric", month: "long", year: "numeric" };
    return {
      datetime: brut,
      texte: new Intl.DateTimeFormat("fr-FR", options).format(date)
    };
  }

  // Crée un élément avec sa classe et son texte (jamais innerHTML).
  function creerElement(balise, classe, texte) {
    const element = document.createElement(balise);
    element.className = classe;
    element.textContent = texte;
    return element;
  }

  // Texte du passage : claim, sinon quote. Valeur rendue telle quelle
  // (verbatim), ou chaîne vide si aucune des deux n'est exploitable.
  function texteDuPassage(passage) {
    for (const valeur of [passage.claim, passage.quote]) {
      if (typeof valeur === "string" && valeur.trim() !== "") return valeur;
    }
    return "";
  }

  // Un lien n'est créé que pour une URL https : pas de javascript:, pas de
  // relatif. Il reste toujours hors référence : rel="noopener noreferrer".
  function urlSure(valeur) {
    return typeof valeur === "string" && /^https:\/\//i.test(valeur.trim());
  }

  // Lit et valide #passages-data. En cas de problème : message dans #statut,
  // tableau vide, et rien dans la console.
  function lirePassages() {
    const source = document.getElementById("passages-data");
    if (!source) {
      messageStatut("données des passages introuvables");
      return [];
    }
    let donnees;
    try {
      donnees = JSON.parse(source.textContent || "");
    } catch (erreur) {
      messageStatut("données des passages illisibles");
      return [];
    }
    if (!Array.isArray(donnees)) {
      messageStatut("données des passages invalides");
      return [];
    }
    // Objets identifiables seulement, sans doublon d'id.
    const vus = new Set();
    return donnees.filter(function (passage) {
      if (!passage || typeof passage !== "object") return false;
      if (typeof passage.id !== "string" || passage.id === "") return false;
      if (vus.has(passage.id)) return false;
      vus.add(passage.id);
      return true;
    });
  }

  // Un <li class="rev-chip"> par marqueur, sans doublon. L'accent de la
  // première puce vient du CSS (:first-child) : un seul accent par carte.
  function remplirMarqueurs(liste, marqueurs) {
    if (!Array.isArray(marqueurs)) return 0;
    const vus = new Set();
    let ajoutes = 0;
    for (const marqueur of marqueurs) {
      if (typeof marqueur !== "string") continue;
      const texte = marqueur.trim();
      if (texte === "" || vus.has(texte)) continue;
      vus.add(texte);
      liste.appendChild(creerElement("li", "rev-chip", texte));
      ajoutes += 1;
    }
    return ajoutes;
  }

  // --- Rendu sans gabarit : la carte est construite élément par élément -----

  function creerLienSource(url, titre) {
    if (!urlSure(url)) return null;
    const lien = creerElement("a", "rev-card__source",
      typeof titre === "string" && titre.trim() !== "" ? titre : "Voir la source");
    lien.href = url;
    lien.target = "_blank";
    lien.rel = "noopener noreferrer";
    return lien;
  }

  function creerCarteSimple(passage) {
    const carte = document.createElement("article");
    carte.className = "rev-card";
    carte.dataset.id = passage.id;

    const texte = texteDuPassage(passage);
    if (texte !== "") carte.appendChild(creerElement("p", "rev-card__texte", texte));

    const pied = document.createElement("footer");
    pied.className = "rev-card__meta";
    if (typeof passage.source_type === "string" && passage.source_type.trim() !== "") {
      pied.appendChild(creerElement("span", "rev-card__type", passage.source_type));
    }
    const date = decoderDate(passage.date, passage.date_precision);
    if (date) {
      const moment = creerElement("time", "rev-card__date", date.texte);
      moment.setAttribute("datetime", date.datetime);
      pied.appendChild(moment);
    }
    const lien = creerLienSource(passage.source_url, passage.source_title);
    if (lien) pied.appendChild(lien);
    if (pied.firstChild) carte.appendChild(pied);

    if (Array.isArray(passage.marqueurs)) {
      const liste = document.createElement("ul");
      liste.className = "rev-card__marqueurs";
      if (remplirMarqueurs(liste, passage.marqueurs) > 0) carte.appendChild(liste);
    }

    return carte;
  }

  // --- Rendu avec gabarit : clone de <template id="gabarit-carte"> ----------

  // Le gabarit n'est retenu que s'il contient bien une carte .rev-card.
  function trouverGabarit() {
    const modele = document.getElementById("gabarit-carte");
    if (!modele || !modele.content) return null;
    if (!modele.content.querySelector(".rev-card")) return null;
    return modele;
  }

  // Un champ absent ou invalide retire son nœud : pas de paragraphe vide, pas
  // de <time> sans date, pas de lien mort.
  function remplirCarteGabarit(carte, passage) {
    const texte = texteDuPassage(passage);
    const noeudTexte = carte.querySelector(".rev-card__texte");
    if (noeudTexte) {
      if (texte !== "") noeudTexte.textContent = texte;
      else noeudTexte.remove();
    }

    const noeudSource = carte.querySelector(".rev-card__source");
    if (noeudSource) {
      if (typeof passage.source_title === "string" && passage.source_title.trim() !== "") {
        noeudSource.textContent = passage.source_title;
      } else {
        noeudSource.remove();
      }
    }

    const noeudType = carte.querySelector(".rev-card__type");
    if (noeudType) {
      if (typeof passage.source_type === "string" && passage.source_type.trim() !== "") {
        noeudType.textContent = passage.source_type;
      } else {
        noeudType.remove();
      }
    }

    const noeudDate = carte.querySelector(".rev-card__date");
    if (noeudDate) {
      const date = decoderDate(passage.date, passage.date_precision);
      if (date) {
        noeudDate.textContent = date.texte;
        noeudDate.setAttribute("datetime", date.datetime);
      } else {
        noeudDate.remove();
      }
    }

    const noeudLien = carte.querySelector(".rev-card__lien");
    if (noeudLien) {
      if (urlSure(passage.source_url)) {
        noeudLien.setAttribute("href", passage.source_url.trim());
        noeudLien.setAttribute("target", "_blank");
        noeudLien.setAttribute("rel", "noopener noreferrer");
      } else {
        noeudLien.remove();
      }
    }

    let liste = carte.querySelector(".rev-card__marqueurs, .rev-card__chips");
    if (!liste) {
      liste = document.createElement("ul");
      carte.appendChild(liste);
    }
    // Contrat de nommage : la liste porte toujours .rev-card__marqueurs.
    liste.classList.add("rev-card__marqueurs");
    while (liste.firstChild) liste.removeChild(liste.firstChild);
    if (remplirMarqueurs(liste, passage.marqueurs) === 0) liste.remove();
  }

  function creerCarteGabarit(passage) {
    const carte = gabarit.content.firstElementChild.cloneNode(true);
    carte.dataset.id = passage.id;
    remplirCarteGabarit(carte, passage);
    return carte;
  }

  // --- Rendu commun ---------------------------------------------------------

  function creerCarte(passage) {
    return gabarit ? creerCarteGabarit(passage) : creerCarteSimple(passage);
  }

  // Cartes transparentes et décalées, posées à l'entrée dans le viewport.
  // Seuls opacity et transform sont animés ; rien si mouvement réduit.
  function preparerApparition(carte) {
    if (mouvementReduit.matches || !observateurs.cartes) return;
    carte.style.opacity = "0";
    carte.style.transform = "translateY(12px)";
    carte.style.transition = "opacity 320ms ease, transform 320ms ease";
  }

  function creerObservateurCartes() {
    if (!("IntersectionObserver" in window) || mouvementReduit.matches) return null;
    return new IntersectionObserver(function (entrees) {
      for (const entree of entrees) {
        if (!entree.isIntersecting) continue;
        entree.target.style.opacity = "1";
        entree.target.style.transform = "none";
        observateurs.cartes.unobserve(entree.target);
      }
    });
  }

  function boutonVisible(visible) { if (dom.bouton) dom.bouton.hidden = !visible; }

  // Rend le lot suivant ; renvoie le nombre de cartes ajoutées.
  function afficherLot() {
    if (termine || passages.length === 0) return 0;
    const fragment = document.createDocumentFragment();
    const fin = Math.min(index + LOT, passages.length);
    let ajoutes = 0;
    while (index < fin) {
      const passage = passages[index];
      index += 1;
      if (rendus.has(passage.id)) continue; // jamais deux fois le même id
      rendus.add(passage.id);
      const carte = creerCarte(passage);
      preparerApparition(carte);
      if (observateurs.cartes) observateurs.cartes.observe(carte);
      fragment.appendChild(carte);
      ajoutes += 1;
    }
    dom.fil.appendChild(fragment);

    if (index < passages.length) {
      // « 8 passages affichés sur 47 » ; « fin du fil » est écrit à la fin.
      const n = rendus.size;
      messageStatut(n + (n > 1 ? " passages affichés sur " : " passage affiché sur ") + passages.length);
      return ajoutes;
    }
    termine = true;
    if (observateurs.sentinelle) observateurs.sentinelle.disconnect();
    boutonVisible(false);
    messageStatut("fin du fil");
    return ajoutes;
  }

  // Enveloppe de afficherLot : bascule sur le bouton de secours en cas d'échec.
  function chargerSuite() {
    let ajoutes = 0;
    try {
      ajoutes = afficherLot();
    } catch (erreur) {
      if (observateurs.sentinelle) observateurs.sentinelle.disconnect();
      boutonVisible(true);
      messageStatut("chargement interrompu, utilisez le bouton pour continuer");
      return 0;
    }
    if (termine) return ajoutes;
    if (!observateurs.sentinelle) {
      boutonVisible(true); // pas d'IntersectionObserver : secours permanent
      return ajoutes;
    }
    boutonVisible(false);
    // Un nouvel observe() livre l'état courant : le chargement repart si la sentinelle est proche.
    observateurs.sentinelle.unobserve(dom.sentinel);
    observateurs.sentinelle.observe(dom.sentinel);
    return ajoutes;
  }

  function surIntersection(entrees) {
    if (entrees.some(function (entree) { return entree.isIntersecting; })) chargerSuite();
  }

  function init() {
    if (dom.fil) return; // init déjà exécutée
    for (const id of ["fil", "sentinel", "statut"]) dom[id] = document.getElementById(id);
    dom.bouton = document.getElementById("charger-plus");

    passages = lirePassages();
    if (passages.length === 0) {
      if (dom.statut && dom.statut.textContent === "") messageStatut("aucun passage à afficher");
      return;
    }
    if (!dom.fil) {
      messageStatut("conteneur des passages introuvable");
      return;
    }

    gabarit = trouverGabarit();
    observateurs.cartes = creerObservateurCartes();
    if (dom.bouton) dom.bouton.addEventListener("click", function () { chargerSuite(); });

    if ("IntersectionObserver" in window && dom.sentinel) {
      observateurs.sentinelle = new IntersectionObserver(surIntersection, { rootMargin: "400px" });
      observateurs.sentinelle.observe(dom.sentinel);
    } else {
      boutonVisible(true); // secours : pas d'infinite scroll possible
    }
    chargerSuite(); // premier lot immédiat
  }

  // API publique documentée en tête de fichier.
  window.RevInfiniteScroll = { init: init, chargerLot: chargerSuite, observateurs: observateurs };

  // Démarrage automatique dès que le DOM est prêt.
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
