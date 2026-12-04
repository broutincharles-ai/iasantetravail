// Export des quatre graphiques en image PNG, sur fond blanc, avec titre, légende et source.
// Chaque image est redessinée en SVG à partir des données de la page, puis convertie dans un canevas :
// le rendu est le même sur ordinateur et sur téléphone, quelle que soit la largeur de l'écran.
// Ce script se charge avant prix.js pour garder le tracé de référence des nuages (1038 × 580).
(() => {
  const racine = document.querySelector('.bmt-results');
  if (!racine) return;

  const L = 1200, MARGE = 44, ECHELLE = 2;
  const ENCRE = '#171a18', GRIS = '#545b54', GRILLE = '#e5e1d7', FILET = '#d9d5c9', FORET = '#1f3730', FERME = '#285546', OUVERT = '#a2442e', QCM = '#666d70';
  const SANS = 'Arial, Helvetica, sans-serif', CONTEXTE = '"Source Sans 3", Arial, sans-serif', SERIF = 'Georgia, Times, serif';
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const propre = t => String(t || '').replace(/​/g, '').replace(/\s+/g, ' ').trim();
  const texte = (x, y, contenu, style = '', extra = '') => `<text x="${x}" y="${y}" style="${style}" ${extra}>${esc(contenu)}</text>`;

  // Tracé de référence des trois nuages, tel qu'il figure dans la page avant le redessin adapté à l'écran.
  const reference = {};
  document.querySelectorAll('#nuage svg.prix-svg').forEach(svg => { reference[svg.id] = svg.innerHTML.replace(/&nbsp;/g, '\u00a0'); });

  function releve() {
    const intro = [...racine.querySelectorAll('p')].find(p => /Données relevées/.test(p.textContent));
    const trouve = intro && propre(intro.textContent).match(/Données relevées[^.]*/);
    return trouve ? trouve[0].replace(/^D/, 'd') : '';
  }

  let phrase = null;   // phrase de contexte de l'image en cours

  function entete(figure, sousTitre) {
    const contexte = propre(figure.querySelector('.bmt-contexte')?.textContent);
    const titre = propre(figure.querySelector('h3')?.textContent);
    let y = MARGE + 8, h = '';
    // La phrase de contexte ouvre l'image, en gras, sur une seule ligne qui occupe toute la largeur.
    const toile = document.createElement('canvas').getContext('2d');
    toile.font = `700 100px ${CONTEXTE}`;
    const corps = Math.min(24, Math.floor((L - 2 * MARGE) / toile.measureText(contexte).width * 1000) / 10);
    y += corps - 17;
    // Elle est écrite sur le canevas, après le tracé : une image SVG ne peut pas employer la police du site.
    phrase = { texte: contexte, corps, x: MARGE, y }; y += 40;
    h += texte(MARGE, y, titre, `font: 500 29px ${SERIF}; fill: ${ENCRE}`); y += 14;
    if (sousTitre) { y += 16; h += texte(MARGE, y, sousTitre, `font: 400 14px ${SANS}; fill: ${GRIS}`); y += 6; }
    return { h, y: y + 18 };
  }

  function legende(y, entrees) {
    let x = MARGE, h = `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y - 25}" y2="${y - 25}" stroke="${FILET}"/><line x1="${MARGE}" x2="${L - MARGE}" y1="${y + 15}" y2="${y + 15}" stroke="${FILET}"/>`;
    for (const e of entrees) {
      if (e.type === 'point') h += `<circle cx="${x + 7}" cy="${y - 5}" r="${e.r || 6.5}" fill="${e.couleur}"/>`;
      if (e.type === 'creux') h += `<circle cx="${x + 7}" cy="${y - 5}" r="5.5" fill="#fff" stroke="${e.couleur}" stroke-width="2.5"/>`;
      if (e.type === 'bande') h += `<rect x="${x}" y="${y - 10}" width="${e.l || 8}" height="${e.h || 10}" rx="4" fill="${e.couleur || '#b8bab3'}"/>`;
      if (e.type === 'front') h += `<path d="M${x} ${y - 1}h8v-6h8v-4h8" fill="none" stroke="${ENCRE}" stroke-opacity=".5" stroke-width="1.5"/>`;
      const decalage = e.type === 'front' ? 32 : e.type === 'bande' ? (e.l || 8) + 8 : 22;
      h += texte(x + decalage, y, e.nom, `font: 400 14px ${SANS}; fill: ${GRIS}`);
      x += decalage + e.nom.length * 7.3 + 30;
    }
    return h;
  }

  function pied(y) {
    const source = `Source : BenchMedTrav V1 · iasantetravail.com/benchmark${releve() ? ' · ' + releve() : ''}`;
    return `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y}" y2="${y}" stroke="${GRILLE}"/>` +
      texte(MARGE, y + 24, source, `font: 400 13px ${SANS}; fill: ${GRIS}`);
  }

  const document_svg = (hauteur, contenu, styles = '') =>
    `<svg xmlns="http://www.w3.org/2000/svg" width="${L}" height="${hauteur}" viewBox="0 0 ${L} ${hauteur}">` +
    `<style>${styles}</style><rect width="${L}" height="${hauteur}" fill="#fff"/>${contenu}</svg>`;

  // 1. Nuage prix / score : le tracé de référence, habillé.
  function nuage(figure) {
    const actif = figure.querySelector('.bmt-switch button[aria-pressed="true"]');
    const mesure = actif ? actif.dataset.mesure : 'global';
    const bloc = figure.querySelector(`[data-bmt-plot="${mesure}"]`);
    // Ordre de lecture : titre, légende, puis l'intitulé de l'axe des scores juste au-dessus du tracé.
    const { h: tete, y } = entete(figure);
    const axeY = propre(bloc?.querySelector('.bmt-axis')?.textContent);
    const yLegende = y + 14, yAxeY = yLegende + 42, yTrace = yAxeY + 18;
    const lTrace = L - 2 * MARGE, hTrace = Math.round(lTrace * 580 / 1038);
    const styles = `
      .prix-grid { stroke: ${GRILLE}; stroke-width: 1; } .prix-base { stroke: #c9c5ba; stroke-width: 1; }
      .prix-tick { font: 400 11.5px ${SANS}; fill: ${GRIS}; }
      .prix-name { font: 500 12.5px ${SANS}; fill: ${ENCRE}; paint-order: stroke; stroke: #fff; stroke-width: 3.5px; stroke-linejoin: round; }
      .prix-area { fill: ${ENCRE}; opacity: .035; } .prix-front { fill: none; stroke: ${ENCRE}; stroke-opacity: .42; stroke-width: 1.25; stroke-linejoin: round; }
      .prix-hasard { stroke: ${GRIS}; stroke-width: 1; stroke-dasharray: 4 4; } .prix-leader { stroke: ${GRIS}; stroke-opacity: .55; stroke-width: 1; }
      .prix-band { fill-opacity: .24; } .prix-band.bmt-closed, .bmt-closed .prix-point { fill: ${FERME}; } .prix-band.bmt-open, .bmt-open .prix-point { fill: ${OUVERT}; }
      .prix-point { stroke: #fff; stroke-width: 2; } .prix-halo { fill: none; stroke: none; }
      .bmt-variante .prix-point { fill: #fff; stroke: ${OUVERT}; stroke-width: 2.5; } .bmt-closed.bmt-variante .prix-point { stroke: ${FERME}; }`;
    const axeX = propre(figure.querySelector('.bmt-x')?.textContent);
    const yAxe = yTrace + hTrace + 26, yPied = yAxe + 22;
    const contenu = tete +
      legende(yLegende, [{ type: 'point', couleur: FERME, nom: 'Modèle fermé (API)' }, { type: 'point', couleur: OUVERT, nom: 'Modèle à poids ouverts' },
        { type: 'creux', couleur: OUVERT, nom: 'Avec prompt système' }, { type: 'bande', l: 8, h: 14, nom: 'Intervalle à 95 %' }, { type: 'front', nom: 'Frontière d’efficience' }]) +
      texte(MARGE, yAxeY, axeY, `font: 400 14px ${SANS}; fill: ${GRIS}`) +
      `<svg x="${MARGE}" y="${yTrace}" width="${lTrace}" height="${hTrace}" viewBox="0 0 1038 580" overflow="visible">${reference['nuage-' + mesure] || ''}</svg>` +
      texte(L / 2, yAxe, axeX, `font: 400 14px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"') + pied(yPied);
    return { svg: document_svg(yPied + 44, contenu, styles), hauteur: yPied + 44, nom: 'nuage-' + mesure };
  }

  // 2. Scores aux QCM et aux questions ouvertes, avec leurs intervalles.
  function barres(figure) {
    const lignes = [...figure.querySelectorAll('.score-modele')].map(b => {
      const id = b.querySelector('.score-identite'), traces = b.querySelectorAll('.score-trace'), valeurs = b.querySelectorAll('.score-valeur');
      const lire = (t, nom) => parseFloat(t.style.getPropertyValue(nom));
      return {
        nom: propre(id.childNodes[0].textContent), editeur: propre(id.querySelector('small')?.textContent), ouvert: b.classList.contains('bmt-open'),
        qcm: { v: lire(traces[0], '--valeur'), bas: lire(traces[0], '--bas'), haut: lire(traces[0], '--haut'), t: propre(valeurs[0].textContent) },
        ouv: { v: lire(traces[1], '--valeur'), bas: lire(traces[1], '--bas'), haut: lire(traces[1], '--haut'), t: propre(valeurs[1].textContent) }
      };
    });
    const { h: tete, y } = entete(figure);
    const yLegende = y + 14, y0 = yLegende + 34, pas = 44, x0 = 330, x1 = L - MARGE - 110;
    const x = v => x0 + (x1 - x0) * (Math.max(40, v) - 40) / 60;
    const bas = y0 + lignes.length * pas;
    let h = tete + legende(yLegende, [{ type: 'point', couleur: QCM, r: 4, nom: 'QCM' }, { type: 'point', couleur: FERME, nom: 'Questions ouvertes · modèle fermé' },
      { type: 'point', couleur: OUVERT, nom: 'Questions ouvertes · poids ouverts' }, { type: 'bande', l: 26, h: 10, nom: 'Intervalle à 95 %' }]);
    for (let v = 40; v <= 100; v += 10) {
      h += `<line x1="${x(v)}" x2="${x(v)}" y1="${y0}" y2="${bas}" stroke="${GRILLE}"/>` +
        texte(x(v), bas + 20, v + ' %', `font: 400 12.5px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"');
    }
    lignes.forEach((l, i) => {
      const haut = y0 + i * pas, couleur = l.ouvert ? OUVERT : FERME;
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${GRILLE}"/>` +
        texte(MARGE, haut + 19, l.nom, `font: 700 14.5px ${SANS}; fill: ${ENCRE}`) +
        texte(MARGE, haut + 36, l.editeur, `font: 400 12px ${SANS}; fill: ${GRIS}`) +
        `<rect x="${x(l.qcm.bas)}" y="${haut + 11}" width="${Math.max(0, x(l.qcm.haut) - x(l.qcm.bas))}" height="4" rx="2" fill="${QCM}" fill-opacity=".3"/>` +
        `<circle cx="${x(l.qcm.v)}" cy="${haut + 13}" r="3.5" fill="${QCM}"/>` +
        `<rect x="${x(l.ouv.bas)}" y="${haut + 25}" width="${Math.max(0, x(l.ouv.haut) - x(l.ouv.bas))}" height="10" rx="5" fill="${couleur}" fill-opacity=".24"/>` +
        `<circle cx="${x(l.ouv.v)}" cy="${haut + 30}" r="6" fill="${couleur}" stroke="#fff" stroke-width="1.5"/>` +
        texte(L - MARGE, haut + 17, l.qcm.t, `font: 400 12px ${SANS}; fill: ${GRIS}`, 'text-anchor="end"') +
        texte(L - MARGE, haut + 35, l.ouv.t, `font: 700 14px ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"');
    });
    h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${bas}" y2="${bas}" stroke="#c9c5ba"/>` +
      texte((x0 + x1) / 2, bas + 44, propre(figure.querySelector('.bmt-x')?.textContent), `font: 400 14px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"');
    const yPied = bas + 66;
    return { svg: document_svg(yPied + 44, h + pied(yPied)), hauteur: yPied + 44, nom: 'qcm-et-questions-ouvertes' };
  }

  // 3 et 4. Cartes par dossier (QCM en haut, questions ouvertes en bas) et par domaine.
  function carte(figure) {
    const table = figure.querySelector('table'), paires = table.id === 'carte-dossiers';
    const modeles = [...table.querySelectorAll('thead tr:first-child th')].slice(1).map(th => propre(th.title || th.textContent));
    const rangs = [...table.querySelectorAll('tbody tr')].map(tr => {
      const th = tr.querySelector('th'), libelle = propre((th.querySelector('.carte-libelle') || th).textContent);
      const cellules = [...tr.querySelectorAll('td')].map(td => {
        const style = getComputedStyle(td);
        return { t: propre(td.textContent), fond: style.backgroundColor, encre: style.color };
      });
      return { libelle, cellules };
    });
    const { h: tete, y } = entete(figure, paires ? 'Score en %. Pour chaque dossier : QCM sur la ligne du haut, questions ouvertes sur la ligne du bas.' : 'Taux de réussite aux QCM, en %.');
    const lTitre = paires ? 360 : 330, x0 = MARGE + lTitre, lCol = (L - MARGE - x0) / modeles.length;
    const hNoms = 14 + Math.max(...modeles.map(m => m.length)) * 6.6, y0 = y + hNoms, hCase = paires ? 21 : 34, hRang = paires ? 2 * hCase : hCase;
    let h = tete;
    modeles.forEach((m, i) => {
      const cx = x0 + (i + .5) * lCol + 4;
      h += `<text transform="translate(${cx} ${y0 - 8}) rotate(-90)" style="font: 400 12.5px ${SANS}; fill: ${ENCRE}">${esc(m)}</text>`;
    });
    const couper = (t, max) => {
      const mots = t.split(' '), lignes = [''];
      for (const mot of mots) {
        if ((lignes[lignes.length - 1] + ' ' + mot).trim().length > max && lignes.length < 2) lignes.push(mot);
        else lignes[lignes.length - 1] = (lignes[lignes.length - 1] + ' ' + mot).trim();
      }
      if (lignes[1] && lignes[1].length > max) lignes[1] = lignes[1].slice(0, max - 1).trimEnd() + '…';
      return lignes;
    };
    rangs.forEach((r, i) => {
      const haut = y0 + i * hRang, lignes = couper(r.libelle, paires ? 50 : 46);
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="#c9c5ba"/>`;
      lignes.forEach((ligne, k) => {
        h += texte(MARGE, haut + hRang / 2 + 5 + (k - (lignes.length - 1) / 2) * 16, ligne, `font: ${k === 0 ? 700 : 400} 13px ${SANS}; fill: ${ENCRE}`);
      });
      r.cellules.forEach((c, k) => {
        const colonne = paires ? Math.floor(k / 2) : k, ligne = paires ? k % 2 : 0;
        const cx = x0 + colonne * lCol, cy = haut + ligne * hCase;
        h += `<rect x="${cx + .5}" y="${cy + .5}" width="${lCol - 1}" height="${hCase - 1}" fill="${c.fond}"/>` +
          texte(cx + lCol / 2, cy + hCase / 2 + 4.5, c.t, `font: 700 ${paires ? 12.5 : 14}px ${SANS}; fill: ${c.encre}`, 'text-anchor="middle"');
      });
    });
    const bas = y0 + rangs.length * hRang;
    h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${bas}" y2="${bas}" stroke="#c9c5ba"/>` +
      `<defs><linearGradient id="echelle"><stop offset="0" stop-color="#9e392b"/><stop offset=".25" stop-color="#e3a66b"/><stop offset=".5" stop-color="#f0e8c6"/><stop offset=".75" stop-color="#98b498"/><stop offset="1" stop-color="#30674e"/></linearGradient></defs>` +
      texte(MARGE, bas + 30, 'Score en %', `font: 400 13px ${SANS}; fill: ${GRIS}`) + texte(MARGE + 84, bas + 30, '0', `font: 400 13px ${SANS}; fill: ${GRIS}`) +
      `<rect x="${MARGE + 98}" y="${bas + 20}" width="130" height="10" fill="url(#echelle)" stroke="#c9c5ba"/>` + texte(MARGE + 236, bas + 30, '100', `font: 400 13px ${SANS}; fill: ${GRIS}`);
    const yPied = bas + 52;
    return { svg: document_svg(yPied + 44, h + pied(yPied)), hauteur: yPied + 44, nom: paires ? 'par-dossier' : 'par-domaine' };
  }

  function telecharger({ svg, hauteur, nom }, bouton) {
    const image = new Image(), initial = bouton.innerHTML;
    const etat = t => { bouton.textContent = t; setTimeout(() => { bouton.innerHTML = initial; bouton.disabled = false; }, 2200); };
    bouton.disabled = true;
    image.onload = () => {
      const canevas = document.createElement('canvas');
      canevas.width = L * ECHELLE; canevas.height = hauteur * ECHELLE;
      const dessin = canevas.getContext('2d');
      dessin.fillStyle = '#fff'; dessin.fillRect(0, 0, canevas.width, canevas.height);
      dessin.drawImage(image, 0, 0, canevas.width, canevas.height);
      if (phrase) {
        dessin.font = `700 ${phrase.corps * ECHELLE}px ${CONTEXTE}`; dessin.fillStyle = FORET;
        dessin.fillText(phrase.texte, phrase.x * ECHELLE, phrase.y * ECHELLE);
      }
      canevas.toBlob(blob => {
        if (!blob) { etat('Export impossible'); return; }
        const lien = document.createElement('a');
        // L'heure dans le nom évite qu'un nouvel export se range derrière un ancien fichier du même nom.
        const d = new Date(), deux = n => String(n).padStart(2, '0');
        const horodatage = `${d.getFullYear()}-${deux(d.getMonth() + 1)}-${deux(d.getDate())}-${deux(d.getHours())}h${deux(d.getMinutes())}m${deux(d.getSeconds())}`;
        lien.href = URL.createObjectURL(blob); lien.download = `benchmedtrav-${nom}-${horodatage}.png`;
        document.body.appendChild(lien); lien.click(); lien.remove();
        setTimeout(() => URL.revokeObjectURL(lien.href), 60000);
        etat('Image téléchargée');
      }, 'image/png');
    };
    image.onerror = () => etat('Export impossible');
    image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }

  const dessins = { 'capacite-prix': nuage, criteres: barres, dossiers: carte, domaines: carte };
  for (const [id, dessiner] of Object.entries(dessins)) {
    const figure = document.getElementById(id), resume = figure && figure.querySelector('details > summary');
    if (!resume) continue;
    const bouton = document.createElement('button');
    bouton.type = 'button'; bouton.className = 'bmt-export';
    bouton.innerHTML = 'Exporter<span class="bmt-export-suite"> l’image</span>';   // sur écran étroit, seul « Exporter » s'affiche
    bouton.setAttribute('aria-label', 'Exporter ce graphique en image PNG');
    bouton.addEventListener('click', e => {
      e.preventDefault(); e.stopPropagation();          // le bouton est dans le résumé : ne pas déplier le commentaire
      const exporter = () => { try { telecharger(dessiner(figure), bouton); } catch (erreur) { console.error(erreur); bouton.textContent = 'Export impossible'; } };
      // La police de la phrase de contexte doit être chargée avant de mesurer et d'écrire cette phrase.
      (document.fonts ? document.fonts.load(`700 20px ${CONTEXTE}`, 'Évaluation').catch(() => {}) : Promise.resolve()).then(exporter);
    });
    bouton.addEventListener('keydown', e => e.stopPropagation());
    bouton.addEventListener('keyup', e => e.stopPropagation());
    resume.appendChild(bouton);
  }
  window.bmtExport = Object.fromEntries(Object.entries(dessins).map(([id, f]) => [id, () => f(document.getElementById(id))]));
})();
