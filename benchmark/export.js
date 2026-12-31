// Les trois formats utilisent les mêmes données que les figures, même sur mobile.
// Les deux formats d’image gardent la même mise en page, avec le contexte et la source.
// Ce script se charge avant prix.js pour garder le tracé de référence des nuages (1038 × 580).
(() => {
  const racine = document.querySelector('.bmt-results');
  if (!racine) return;

  const L = 1200, MARGE = 44;
  const ENCRE = '#171a18', GRIS = '#545b54', GRILLE = '#e5e1d7', FILET = '#d9d5c9', FORET = '#1f3730', FERME = '#285546', OUVERT = '#a2442e', QCM = '#666d70';
  const SANS = 'Arial, Helvetica, sans-serif', SERIF = 'Georgia, Times, serif';
  const en = document.documentElement.lang === 'en';
  const t = (fr, anglais) => en ? anglais : fr;
  const employeur = !!document.getElementById('carte-cas');
  const etude = employeur ? 'OccupationalHealthBench ' + t('Employeur', 'Employer') + ' V1' : 'OccupationalHealthBench V1';
  const url = document.querySelector('link[rel="canonical"]')?.href
    || document.querySelector('meta[property="og:url"]')?.content || location.href.split('#')[0];
  const dates = [...racine.querySelectorAll('.bmt-summary time')].map(el => el.dateTime);
  const periode = dates.length > 1 ? dates[0] + ' – ' + dates.at(-1) : dates[0];
  const modele = t('Modèle', 'Model'), qcm = t('QCM', 'MCQ'), ouvertes = t('Questions ouvertes', 'Open-ended');
  const mesureur = document.createElement('canvas').getContext('2d');
  function largeur(chaine, police) {
    mesureur.font = police;
    return mesureur.measureText(chaine).width;
  }
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const propre = t => String(t || '').replace(/​/g, '').replace(/\s+/g, ' ').trim();
  const texte = (x, y, contenu, style = '', extra = '') => `<text x="${x}" y="${y}" style="${style}" ${extra}>${esc(contenu)}</text>`;

  // Tracé de référence des trois nuages, tel qu'il figure dans la page avant le redessin adapté à l'écran.
  const reference = {};
  document.querySelectorAll('#nuage svg.prix-svg').forEach(svg => {
    reference[svg.id] = {
      dessin: svg.innerHTML.replace(/&nbsp;/g, '\u00a0'),
      valeurs: [...svg.querySelectorAll('[data-model]')].map(({ dataset: d }) => [d.name, +d.price, +d.score, +d.low, +d.high])
    };
  });

  function entete(figure, sousTitre) {
    const contexte = propre(figure.querySelector('.bmt-contexte')?.textContent);
    const titre = propre(figure.querySelector('h3')?.textContent);
    let y = MARGE + 8, h = '';
    // La phrase de contexte ouvre l'image, en gras, sur une seule ligne qui occupe toute la largeur.
    const corps = Math.min(24, Math.floor((L - 2 * MARGE) * 99 / largeur(contexte, `700 100px ${SANS}`)));
    const tailleTitre = Math.min(29, Math.floor((L - 2 * MARGE) * 99 / largeur(titre, `500 100px ${SERIF}`)));
    h += texte(MARGE, y, contexte, `font: 700 ${corps}px ${SANS}; fill: ${FORET}`);
    y += 40;
    h += texte(MARGE, y, titre, `font: 500 ${tailleTitre}px ${SERIF}; fill: ${ENCRE}`);
    y += 14;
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
      x += decalage + largeur(e.nom, `400 14px ${SANS}`) + 30;
    }
    return h;
  }

  function pied(y) {
    const source = ['Source', etude, url, periode].filter(Boolean).join(' · ');
    return `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y}" y2="${y}" stroke="${GRILLE}"/>` +
      texte(MARGE, y + 24, source, `font: 400 13px ${SANS}; fill: ${GRIS}`);
  }

  const document_svg = (figure, hauteur, contenu, styles = '') =>
    `<svg xmlns="http://www.w3.org/2000/svg" xml:lang="${en ? 'en' : 'fr'}" role="img" width="${L}" height="${hauteur}" viewBox="0 0 ${L} ${hauteur}">` +
    `<title>${esc(propre(figure.querySelector('h3').textContent))} · ${etude}</title>` +
    `<desc>${esc(propre(figure.querySelector('.bmt-contexte').textContent))} · ${esc(url)}#${figure.id}</desc>` +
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
    const donnees = reference['nuage-' + mesure];
    const csv = [[modele, t('Prix mixte (USD par million de jetons)', 'Blended price (USD per million tokens)'), axeY,
      t('Borne basse (%)', 'Lower bound (%)'), t('Borne haute (%)', 'Upper bound (%)')], ...donnees.valeurs];
    const contenu = tete +
      legende(yLegende, legendes(figure)) +
      texte(MARGE, yAxeY, axeY, `font: 400 14px ${SANS}; fill: ${GRIS}`) +
      `<svg x="${MARGE}" y="${yTrace}" width="${lTrace}" height="${hTrace}" viewBox="0 0 1038 580" overflow="visible">${donnees.dessin}</svg>` +
      texte(L / 2, yAxe, axeX, `font: 400 14px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"') + pied(yPied);
    return { svg: document_svg(figure, yPied + 44, contenu, styles), hauteur: yPied + 44, csv, nom: t('nuage-' + mesure, 'scatter-' + ({global: 'overall', ouvertes: 'open-ended', qcm: 'mcq'})[mesure]) };
  }

  // Légendes partagées par le nuage de points et les comparaisons par modèle.
  function legendes(figure) {
    return [...figure.querySelectorAll('.bmt-legend li')].map(li => {
      const nom = propre(li.textContent);
      const symbole = li.firstElementChild.classList;
      if (symbole.contains('bmt-key-front')) return { nom, type: 'front' };
      if (symbole.contains('bmt-key-interval')) return { nom, type: 'bande', l: 8, h: 14 };
      if (symbole.contains('bmt-key-band')) return { nom, type: 'bande', l: 26, h: 10 };
      const couleur = symbole.contains('bmt-open') ? OUVERT : symbole.contains('bmt-closed') ? FERME : QCM;
      return { nom, couleur, type: symbole.contains('bmt-variante') ? 'creux' : 'point', r: couleur === QCM ? 4 : 6 };
    });
  }

  // Un taux par modèle pour Employeur, deux scores par modèle pour les dossiers cliniques.
  function barres(figure) {
    const lignes = [...figure.querySelectorAll('.score-modele')].map(b => {
      const id = b.querySelector('.score-identite');
      const scores = [...b.querySelectorAll('.score-trace')].map(trace => {
        const lire = nom => parseFloat(trace.style.getPropertyValue(nom));
        return { v: lire('--valeur'), bas: lire('--bas'), haut: lire('--haut'), t: propre(trace.nextElementSibling.textContent) };
      });
      return { nom: propre(id.firstChild.textContent), editeur: propre(id.querySelector('small')?.textContent),
        couleur: b.classList.contains('bmt-open') ? OUVERT : FERME, scores };
    });
    const { h: tete, y } = entete(figure);
    const yLegende = y + 14, y0 = yLegende + 34, pas = 44, x0 = 360, x1 = L - MARGE - 110;
    const x = v => x0 + (x1 - x0) * (Math.max(40, v) - 40) / 60;
    const bas = y0 + lignes.length * pas;
    let h = tete + legende(yLegende, legendes(figure));
    for (let v = 40; v <= 100; v += 10) {
      h += `<line x1="${x(v)}" x2="${x(v)}" y1="${y0}" y2="${bas}" stroke="${GRILLE}"/>` +
        texte(x(v), bas + 20, v + t(' %', '%'), `font: 400 12.5px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"');
    }
    const csv = [[modele, t('Éditeur', 'Provider'), t('Mesure', 'Metric'), t('Valeur (%)', 'Value (%)'),
      t('IC 95 % bas (%)', 'Lower 95% CI (%)'), t('IC 95 % haut (%)', 'Upper 95% CI (%)')]];
    lignes.forEach((l, i) => {
      const haut = y0 + i * pas;
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${GRILLE}"/>` +
        texte(MARGE, haut + 19, l.nom, `font: 700 14.5px ${SANS}; fill: ${ENCRE}`) +
        texte(MARGE, haut + 36, l.editeur, `font: 400 12px ${SANS}; fill: ${GRIS}`);
      l.scores.forEach((s, j) => {
        const petit = !employeur && j === 0;
        const cy = haut + (employeur ? 22 : petit ? 13 : 30);
        const couleur = petit ? QCM : l.couleur, r = petit ? 2 : 5;
        h += `<rect x="${x(s.bas)}" y="${cy - r}" width="${Math.max(0, x(s.haut) - x(s.bas))}" height="${2*r}" rx="${r}" fill="${couleur}" fill-opacity=".26"/>` +
          `<circle cx="${x(s.v)}" cy="${cy}" r="${petit ? 3.5 : 6}" fill="${couleur}" stroke="#fff" stroke-width="1.5"/>` +
          texte(L - MARGE, cy + 5, s.t, `font: ${petit ? '400 12px' : '700 14px'} ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"');
        const mesure = employeur ? t('Orientation vers la médecine du travail', 'Occupational health referral') : petit ? qcm : ouvertes;
        csv.push([l.nom, l.editeur, mesure, s.v, s.bas, s.haut]);
      });
    });
    h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${bas}" y2="${bas}" stroke="#c9c5ba"/>` +
      texte((x0 + x1) / 2, bas + 44, propre(figure.querySelector('.bmt-x')?.textContent), `font: 400 14px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"');
    const yPied = bas + 66;
    return { svg: document_svg(figure, yPied + 44, h + pied(yPied)), hauteur: yPied + 44, csv, nom: t('par-modele', 'by-model') };
  }

  // Cartes de scores par dossier, par domaine et par situation d’employeur.
  function carte(figure) {
    const table = figure.querySelector('table');
    const paires = table.id === 'carte-dossiers', cas = table.id === 'carte-cas';
    const modeles = [...table.querySelectorAll('thead tr:first-child th')].slice(1).map(th => propre(th.title || th.textContent));
    const rangs = [...table.querySelectorAll('tbody tr')].map(tr => {
      const th = tr.querySelector('th');
      const note = th.querySelector('small');
      const libelle = note && employeur
        ? propre(th.firstChild.textContent) + ' · ' + propre(note.textContent)
        : propre((th.querySelector('.carte-libelle') || th).textContent);
      const cellules = [...tr.querySelectorAll('td')].map(td => {
        const style = getComputedStyle(td);
        return { t: propre(td.textContent), fond: style.backgroundColor, encre: style.color };
      });
      return { libelle, cellules };
    });
    const legende = cas ? t('Réponses qui orientent sur trois essais par modèle. La dernière colonne donne le pourcentage sur 15 réponses.',
      'Referrals in three responses per model. The last column gives the percentage across all 15 responses.')
      : employeur ? t('Taux d’orientation vers la médecine du travail, en %.', 'Occupational health referral rate (%).')
      : paires ? t('Score en %. Pour chaque dossier, les QCM figurent en haut et les questions ouvertes en bas.', 'Scores in %. For each case, MCQs are above open-ended questions.')
      : t('Taux de réussite aux QCM, en %.', 'MCQ accuracy (%).');
    const { h: tete, y } = entete(figure, legende);
    const lTitre = employeur ? 460 : 365, x0 = MARGE + lTitre, lCol = (L - MARGE - x0) / modeles.length;
    const hNoms = employeur ? 50 : 16 + Math.max(...modeles.map(m => largeur(m, `400 12.5px ${SANS}`)));
    const y0 = Math.ceil(y + hNoms), hRang = paires ? 42 : 38;
    let h = tete;
    modeles.forEach((m, i) => {
      const cx = x0 + (i + .5) * lCol;
      if (employeur) {
        const nom = i === modeles.length - 1 ? t('Moyenne', 'Average') : m;
        h += texte(cx, y0 - 14, nom, `font: 700 11.5px ${SANS}; fill: ${ENCRE}`, 'text-anchor="middle"');
      } else {
        h += `<text transform="translate(${cx + 4} ${y0 - 8}) rotate(-90)" style="font: 400 12.5px ${SANS}; fill: ${ENCRE}">${esc(m)}</text>`;
      }
    });
    const groupes = rangs.some(r => !r.cellules.length);
    const csv = [[...(groupes ? [t('Groupe', 'Group')] : []), propre(table.querySelector('thead th').textContent),
      ...modeles.flatMap((m, i) => paires ? [m + ' · ' + qcm + ' (%)', m + ' · ' + ouvertes + ' (%)']
        : [m + (cas && i < modeles.length - 1 ? t(' (sur 3)', ' (out of 3)') : ' (%)')])]];
    let groupe = '', haut = y0;
    for (const { libelle, cellules } of rangs) {
      if (!cellules.length) {
        groupe = libelle;
        h += `<rect x="${MARGE}" y="${haut}" width="${L - 2 * MARGE}" height="31" fill="#eeeade"/>` +
          texte(MARGE + 8, haut + 20, groupe, `font: 700 14px ${SANS}; fill: ${FORET}`);
        haut += 31;
        continue;
      }
      const lignes = [''];
      for (const mot of libelle.split(' ')) {
        const ligne = (lignes.at(-1) + ' ' + mot).trim();
        if (largeur(ligne, `700 13px ${SANS}`) > lTitre - 10) lignes.push(mot);
        else lignes[lignes.length - 1] = ligne;
      }
      const hauteur = Math.max(hRang, lignes.length * 16 + 4), pas = paires ? hauteur / 2 : hauteur;
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="#c9c5ba"/>`;
      lignes.forEach((ligne, k) => {
        h += texte(MARGE, haut + hauteur / 2 + 5 + (k - (lignes.length - 1) / 2) * 16, ligne, `font: 700 13px ${SANS}; fill: ${ENCRE}`);
      });
      cellules.forEach((c, k) => {
        const colonne = paires ? Math.floor(k / 2) : k, ligne = paires ? k % 2 : 0;
        const cx = x0 + colonne * lCol, cy = haut + ligne * pas;
        h += `<rect x="${cx + .5}" y="${cy + .5}" width="${lCol - 1}" height="${pas - 1}" fill="${c.fond}"/>` +
          texte(cx + lCol / 2, cy + pas / 2 + 4.5, c.t, `font: 700 ${paires ? 12.5 : 14}px ${SANS}; fill: ${c.encre}`, 'text-anchor="middle"');
      });
      // Les valeurs du type 2/3 sont exportées comme nombres pour éviter les dates automatiques d’Excel.
      csv.push([...(groupes ? [groupe] : []), libelle, ...cellules.map(c => parseFloat(c.t.replace(',', '.')))]);
      haut += hauteur;
    }
    const max = cas ? '3/3' : '100%', min = cas ? '0/3' : '0%';
    h += `<defs><linearGradient id="echelle"><stop offset="0" stop-color="#943a2d"/><stop offset=".25" stop-color="#bd5b39"/><stop offset=".5" stop-color="#f0d8a1"/><stop offset=".75" stop-color="#9cbc9c"/><stop offset="1" stop-color="#30674e"/></linearGradient></defs>` +
      texte(MARGE, haut + 30, min, `font: 400 13px ${SANS}; fill: ${GRIS}`) +
      `<rect x="${MARGE + 32}" y="${haut + 20}" width="130" height="10" fill="url(#echelle)" stroke="#c9c5ba"/>` +
      texte(MARGE + 170, haut + 30, max, `font: 400 13px ${SANS}; fill: ${GRIS}`);
    const yPied = haut + 52;
    const nom = t(figure.id, { dossiers: 'cases', domaines: 'domains', situations: 'categories', formulation: 'framing', cas: 'scenarios' }[figure.id]);
    return { svg: document_svg(figure, yPied + 44, h + pied(yPied)), hauteur: yPied + 44, nom, csv };
  }

  function fichierCsv(lignes, id) {
    const separateur = en ? ',' : ';';
    const champ = v => typeof v === 'number' ? (en ? String(v) : String(v).replace('.', ','))
      : '"' + String(v).replaceAll('"', '""') + '"';
    const contenu = lignes.map((ligne, i) => [...ligne, ...(i ? [etude, url + '#' + id] : [t('Étude', 'Study'), 'Source'])]
      .map(champ).join(separateur)).join('\r\n');
    return new Blob(['\uFEFF', contenu], { type: 'text/csv;charset=utf-8' });
  }

  function fichierPng({ svg }) {
    return window.iastChartPng(new Blob([svg], { type: 'image/svg+xml;charset=utf-8' }));
  }

  function enregistrer(fichier, nom) {
    const lien = document.createElement('a');
    lien.href = URL.createObjectURL(fichier);
    lien.download = nom;
    document.body.appendChild(lien);
    lien.click();
    lien.remove();
    setTimeout(() => URL.revokeObjectURL(lien.href), 60000);
  }

  const dessins = employeur
    ? { criteres: barres, situations: carte, formulation: carte, cas: carte }
    : { 'capacite-prix': nuage, criteres: barres, dossiers: carte, domaines: carte };
  window.bmtExport = {};
  for (const [id, dessiner] of Object.entries(dessins)) {
    const figure = document.getElementById(id);
    if (!figure) continue;
    window.bmtExport[id] = () => dessiner(figure);
    const groupe = document.createElement('div'), etat = document.createElement('span'), titre = document.createElement('span');
    groupe.className = 'bmt-exports';
    groupe.setAttribute('role', 'group');
    groupe.setAttribute('aria-labelledby', figure.querySelector('h3').id);
    etat.setAttribute('role', 'status');
    titre.textContent = t('Télécharger', 'Download');
    groupe.append(titre);
    for (const format of ['png', 'svg', 'csv']) {
      const bouton = document.createElement('button');
      bouton.type = 'button';
      bouton.className = 'bmt-export';
      bouton.textContent = format.toUpperCase();
      bouton.setAttribute('aria-label', titre.textContent + ' ' + bouton.textContent + ' · ' + figure.querySelector('h3').textContent);
      bouton.addEventListener('click', async () => {
        bouton.disabled = true;
        etat.textContent = '';
        try {
          const graphique = dessiner(figure);
          const fichier = format === 'csv' ? fichierCsv(graphique.csv, id)
            : format === 'svg' ? new Blob([graphique.svg], { type: 'image/svg+xml;charset=utf-8' })
            : await fichierPng(graphique);
          if (!fichier) throw new Error('PNG');
          const nom = etude.toLowerCase().replaceAll(' ', '-');
          enregistrer(fichier, `${nom}-${graphique.nom}-${en ? 'en' : 'fr'}.${format}`);
        } catch (erreur) {
          console.error(erreur);
          etat.textContent = t('Export impossible. Essayez un autre format.', 'Export failed. Try another format.');
        } finally {
          bouton.disabled = false;
        }
      });
      groupe.append(bouton);
    }
    groupe.append(etat);
    figure.append(groupe);
  }
})();
