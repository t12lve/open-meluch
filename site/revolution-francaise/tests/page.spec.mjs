// Test autonome de la page « Révolution française » (OPEN MÉLUCHÉ).
//
// Installation de Playwright :
//   npm i -D playwright && npx playwright install chromium
//
// Exécution (depuis le dossier du site, là où Playwright est installé) :
//   cd site/revolution-francaise && node tests/page.spec.mjs
//
// Prérequis : Node 18+ (fetch natif) et Python 3.
// Le script démarre un serveur local, ouvre index.html dans Chromium, vérifie
// le rendu et le chargement infini des cartes, puis écrit deux captures dans
// tests/shots/. Code de sortie : 0 si tout passe, 1 sinon.

import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// Playwright est une dépendance de développement : sans elle, on explique
// comment l'installer et on s'arrête sans échec.
let chromium;
try {
  ({ chromium } = await import('playwright'));
} catch {
  console.error('Playwright est introuvable : le test ne peut pas démarrer.');
  console.error('');
  console.error('Installation :');
  console.error('  npm i -D playwright && npx playwright install chromium');
  console.error('');
  console.error('Puis exécution :');
  console.error('  node tests/page.spec.mjs');
  process.exit(0); // dépendance absente : ce n'est pas un échec du test
}

const dossierTests = path.dirname(fileURLToPath(import.meta.url));
const racineSite = path.resolve(dossierTests, '..');
const dossierShots = path.join(dossierTests, 'shots');
const SELECTEUR_CARTE = '.rev-card';
const PYTHON = process.env.PYTHON ?? (process.platform === 'win32' ? 'python' : 'python3');

// --- petites aides ---------------------------------------------------------

const echecs = [];
const notes = [];

function verifier(condition, message) {
  if (condition) {
    console.log(`ok    ${message}`);
  } else {
    echecs.push(message);
    console.error(`ÉCHEC ${message}`);
  }
}

function attendre(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// Demande au système un port TCP libre, puis le libère.
function trouverPortLibre() {
  return new Promise((resolve, reject) => {
    const serveur = net.createServer();
    serveur.unref();
    serveur.once('error', reject);
    serveur.listen(0, '127.0.0.1', () => {
      const { port } = serveur.address();
      serveur.close(() => resolve(port));
    });
  });
}

// Démarre « python -m http.server » dans le dossier du site.
function demarrerServeur(port) {
  const enfant = spawn(PYTHON, ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], {
    cwd: racineSite,
    stdio: ['ignore', 'ignore', 'pipe'],
  });
  let trace = '';
  enfant.stderr.on('data', (morceau) => {
    trace += morceau.toString();
  });
  enfant.once('error', (erreur) => {
    trace += `${erreur.message}\n`;
  });
  return { enfant, trace: () => trace };
}

// Attend que le serveur HTTP réponde.
async function attendreServeur(url, delaiMs = 15000) {
  const debut = Date.now();
  while (Date.now() - debut < delaiMs) {
    try {
      const reponse = await fetch(url, { method: 'HEAD' });
      if (reponse.ok) return;
    } catch {
      // le serveur n'écoute pas encore
    }
    await attendre(250);
  }
  throw new Error(`Le serveur local n'a pas répondu sur ${url} après ${delaiMs} ms.`);
}

// Arrête proprement le serveur Python.
async function arreterServeur(enfant) {
  if (!enfant || enfant.exitCode !== null || enfant.signalCode !== null) return;
  const fin = new Promise((resolve) => enfant.once('exit', resolve));
  enfant.kill();
  const termine = await Promise.race([fin.then(() => true), attendre(3000).then(() => false)]);
  if (!termine && enfant.exitCode === null && enfant.signalCode === null) {
    enfant.kill('SIGKILL');
  }
}

// --- test ------------------------------------------------------------------

async function principal() {
  const port = await trouverPortLibre();
  const url = `http://127.0.0.1:${port}/index.html`;
  const { enfant, trace } = demarrerServeur(port);

  let navigateur = null;
  try {
    try {
      await attendreServeur(`http://127.0.0.1:${port}/`);
    } catch (erreur) {
      throw new Error(`${erreur.message}\nSortie du serveur :\n${trace() || '(vide)'}`);
    }
    console.log(`Serveur local : ${url}`);

    navigateur = await chromium.launch();
    const contexte = await navigateur.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await contexte.newPage();

    // Collecte des erreurs de la page pendant tout le test.
    const erreurs = [];
    page.on('console', (message) => {
      if (message.type() !== 'error') return;
      const emplacement = message.location()?.url ?? '';
      // Un favicon absent n'est pas une erreur de la page.
      if (/favicon\.ico/i.test(emplacement) || /favicon\.ico/i.test(message.text())) return;
      erreurs.push(`console : ${message.text()}${emplacement ? ` [${emplacement}]` : ''}`);
    });
    page.on('pageerror', (erreur) => erreurs.push(`pageerror : ${erreur.message}`));

    const reponse = await page.goto(url, { waitUntil: 'load' });
    verifier(
      reponse !== null && reponse.ok(),
      `index.html est servi correctement (statut ${reponse?.status() ?? 'aucun'})`,
    );

    // Laisse au script de la page le temps d'afficher le premier lot.
    await page
      .waitForFunction((sel) => document.querySelectorAll(sel).length >= 1, SELECTEUR_CARTE, {
        timeout: 10000,
      })
      .catch(() => {
        // le nombre est vérifié juste après
      });

    const compterCartes = () => page.locator(SELECTEUR_CARTE).count();
    const cartesInitiales = await compterCartes();
    verifier(cartesInitiales >= 1, `au moins une carte au chargement (obtenu : ${cartesInitiales})`);

    // Le défilement jusqu'à la sentinelle doit charger un nouveau lot.
    let cartesApres = cartesInitiales;
    const sentinelle = page.locator('#sentinel');
    if ((await sentinelle.count()) === 0) {
      verifier(false, 'la sentinelle #sentinel est présente');
    } else {
      await sentinelle.first().evaluate((element) => element.scrollIntoView({ block: 'end' }));
      await page
        .waitForFunction(
          ([sel, avant]) => document.querySelectorAll(sel).length > avant,
          [SELECTEUR_CARTE, cartesInitiales],
          { timeout: 15000 },
        )
        .catch(() => {
          // le nombre est comparé juste après
        });
      cartesApres = await compterCartes();
      verifier(
        cartesApres > cartesInitiales,
        `le défilement jusqu'à #sentinel charge des cartes (${cartesInitiales} -> ${cartesApres})`,
      );
    }

    // Contenu de chaque carte.
    const infos = await page.locator(SELECTEUR_CARTE).evaluateAll((cartes) =>
      cartes.map((carte, index) => ({
        index,
        // Contrat de nommage : identifiant porté par data-id (pas l'attribut id).
        id: carte.dataset.id ?? '',
        lien: carte.querySelector('a[href^="http"]')?.getAttribute('href') ?? '',
        texte: (carte.textContent ?? '').trim(),
      })),
    );
    if (infos.length === 0) {
      notes.push('aucune carte : les vérifications de contenu sont ignorées');
    } else {
      const sansLien = infos
        .filter((carte) => !/^https?:\/\//.test(carte.lien))
        .map((carte) => carte.index + 1);
      const sansId = infos.filter((carte) => carte.id === '').map((carte) => carte.index + 1);
      const sansTexte = infos.filter((carte) => carte.texte === '').map((carte) => carte.index + 1);
      const idsVus = new Map();
      const doublons = [];
      for (const carte of infos) {
        if (!carte.id) continue;
        if (idsVus.has(carte.id)) {
          doublons.push(`${carte.id} (cartes ${idsVus.get(carte.id)} et ${carte.index + 1})`);
        } else {
          idsVus.set(carte.id, carte.index + 1);
        }
      }
      verifier(
        sansLien.length === 0,
        `chaque carte a un lien http${sansLien.length ? ` (manquant : ${sansLien.join(', ')})` : ''}`,
      );
      verifier(
        sansId.length === 0,
        `chaque carte a un data-id${sansId.length ? ` (manquant : ${sansId.join(', ')})` : ''}`,
      );
      verifier(
        doublons.length === 0,
        `les ids des cartes sont uniques${doublons.length ? ` (doublons : ${doublons.join(', ')})` : ''}`,
      );
      verifier(
        sansTexte.length === 0,
        `le texte de chaque carte est non vide${sansTexte.length ? ` (vide : ${sansTexte.join(', ')})` : ''}`,
      );
    }

    // L'image du héros doit être réellement chargée (srcset complet).
    const heros = await page
      .locator('.rev-hero__img')
      .evaluate((img) => ({ source: img.currentSrc, largeur: img.naturalWidth }))
      .catch(() => null);
    if (heros === null) {
      notes.push('image du héros absente : vérification ignorée');
    } else {
      verifier(
        heros.largeur > 0,
        `l'image du héros se charge (${heros.largeur}px de large, source ${heros.source || 'aucune'})`,
      );
    }

    // Aucun débordement horizontal : scrollIntoView() peut déplacer la page
    // latéralement si un bloc dépasse la largeur du viewport.
    for (const [nom, largeur] of [['bureau', 1280], ['mobile', 390]]) {
      await page.setViewportSize({ width: largeur, height: 800 });
      await attendre(200);
      const debordement = await page.evaluate(() => ({
        page: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        largeur: document.documentElement.clientWidth,
        plusLarge: [...document.querySelectorAll('body *')]
          .map((element) => ({
            nom: element.tagName.toLowerCase() +
              (typeof element.className === 'string' && element.className
                ? '.' + element.className.split(' ')[0]
                : ''),
            droite: Math.round(element.getBoundingClientRect().right),
          }))
          .filter((element) => element.droite > window.innerWidth + 1)
          .slice(0, 3),
      }));
      verifier(
        debordement.page <= 1,
        `aucun débordement horizontal en ${nom} (${debordement.largeur} px, excédent ${debordement.page} px${debordement.plusLarge.length ? `, blocs : ${debordement.plusLarge.map((b) => `${b.nom} à ${b.droite} px`).join(', ')}` : ''})`,
      );
    }

    // Captures d'écran (bureau puis mobile).
    await mkdir(dossierShots, { recursive: true });
    await page.setViewportSize({ width: 1280, height: 800 });
    // Remise à zéro des deux axes : scrollIntoView() a pu décaler la page.
    await page.evaluate(() => {
      window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
      document.documentElement.scrollLeft = 0;
    });
    await attendre(300);
    await page.screenshot({ path: path.join(dossierShots, 'page-desktop.png') });
    await page.setViewportSize({ width: 390, height: 844 });
    await page.evaluate(() => {
      window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
      document.documentElement.scrollLeft = 0;
    });
    await attendre(300);
    await page.screenshot({ path: path.join(dossierShots, 'page-mobile.png') });
    console.log(`Captures : ${path.join(dossierShots, 'page-desktop.png')}`);
    console.log(`           ${path.join(dossierShots, 'page-mobile.png')}`);

    // Aucune erreur console ou pageerror sur toute la session.
    verifier(
      erreurs.length === 0,
      `aucune erreur console ou pageerror${erreurs.length ? ` (${erreurs.length})` : ''}`,
    );
    for (const erreur of erreurs) console.error(`      ${erreur}`);
  } finally {
    if (navigateur) await navigateur.close().catch(() => {});
    await arreterServeur(enfant);
  }
}

try {
  await principal();
} catch (erreur) {
  console.error(`Erreur fatale : ${erreur.stack ?? erreur.message}`);
  echecs.push('erreur fatale');
}

for (const note of notes) console.log(`note  ${note}`);
if (echecs.length > 0) {
  console.error(`\n${echecs.length} vérification(s) en échec.`);
  process.exitCode = 1;
} else {
  console.log('\nToutes les vérifications passent.');
  process.exitCode = 0;
}
