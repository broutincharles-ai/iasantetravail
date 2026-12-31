// Téléchargement des trois figures en PNG, SVG et CSV, avec la même mise en page que les autres benchmarks.
// Les images et le CSV reprennent les données affichées dans la page, même sur téléphone.
(() => {
  const racine = document.querySelector('.bmt-results');
  if (!racine) return;

  const L = 1200, MARGE = 44;
  const ENCRE = '#171a18', GRIS = '#545b54', GRILLE = '#e5e1d7', FILET = '#d9d5c9', FORET = '#1f3730', FERME = '#285546', OUVERT = '#a2442e', PREMIERE = '#666d70', NEUTRE = '#424a43';
  const SANS = 'Arial, Helvetica, sans-serif', SERIF = 'Georgia, Times, serif';
  const en = document.documentElement.lang === 'en';
  const t = (fr, anglais) => en ? anglais : fr;
  const etude = 'HealthyManagementBench V1';
  const url = t('https://www.iasantetravail.com/benchmark/healthymanagementbench/', 'https://www.iasantetravail.com/en/benchmark/healthymanagementbench/');
  const periode = racine.querySelector('.bmt-summary time').dateTime;
  const mesureur = document.createElement('canvas').getContext('2d');
  const largeur = (chaine, police) => { mesureur.font = police; return mesureur.measureText(chaine).width; };
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const propre = t => String(t || '').replace(/\s+/g, ' ').trim();
  const texte = (x, y, contenu, style = '', extra = '') => `<text x="${x}" y="${y}" style="${style}" ${extra}>${esc(contenu)}</text>`;

  function entete(figure, sousTitre) {
    const contexte = propre(figure.querySelector('.bmt-contexte').textContent), titre = propre(figure.querySelector('h3').textContent);
    const corps = Math.min(24, Math.floor((L - 2 * MARGE) * 99 / largeur(contexte, `700 100px ${SANS}`)));
    const tailleTitre = Math.min(29, Math.floor((L - 2 * MARGE) * 99 / largeur(titre, `500 100px ${SERIF}`)));
    let y = MARGE + 8, h = texte(MARGE, y, contexte, `font: 700 ${corps}px ${SANS}; fill: ${FORET}`);
    y += 40;
    h += texte(MARGE, y, titre, `font: 500 ${tailleTitre}px ${SERIF}; fill: ${ENCRE}`);
    y += 14;
    if (sousTitre) { y += 16; h += texte(MARGE, y, sousTitre, `font: 400 14px ${SANS}; fill: ${GRIS}`); y += 6; }
    return { h, y: y + 18 };
  }

  function legende(figure, y) {
    let x = MARGE, h = `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y - 25}" y2="${y - 25}" stroke="${FILET}"/><line x1="${MARGE}" x2="${L - MARGE}" y1="${y + 15}" y2="${y + 15}" stroke="${FILET}"/>`;
    for (const li of figure.querySelectorAll('.bmt-legend li')) {
      const nom = propre(li.textContent), s = li.firstElementChild.classList;
      const couleur = s.contains('bmt-open') ? OUVERT : s.contains('bmt-closed') ? FERME : s.contains('bmt-qcm') ? PREMIERE : NEUTRE;
      let pas = 22;
      if (s.contains('bmt-key-band')) { h += `<rect x="${x}" y="${y - 10}" width="26" height="10" rx="4" fill="#b8bab3"/>`; pas = 34; }
      else if (s.contains('bmt-variante')) h += `<circle cx="${x + 7}" cy="${y - 5}" r="5.5" fill="#fff" stroke="${couleur}" stroke-width="2.5"/>`;
      else h += `<circle cx="${x + 7}" cy="${y - 5}" r="${couleur === PREMIERE ? 4 : 6}" fill="${couleur}"/>`;
      h += texte(x + pas, y, nom, `font: 400 14px ${SANS}; fill: ${GRIS}`);
      x += pas + largeur(nom, `400 14px ${SANS}`) + 28;
    }
    return h;
  }

  const pied = y => `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y}" y2="${y}" stroke="${GRILLE}"/>` +
    texte(MARGE, y + 24, ['Source', etude, url, periode].join(' · '), `font: 400 13px ${SANS}; fill: ${GRIS}`);

  const image = (figure, hauteur, contenu) =>
    `<svg xmlns="http://www.w3.org/2000/svg" xml:lang="${en ? 'en' : 'fr'}" role="img" width="${L}" height="${hauteur}" viewBox="0 0 ${L} ${hauteur}">` +
    `<title>${esc(propre(figure.querySelector('h3').textContent))} · ${etude}</title>` +
    `<desc>${esc(propre(figure.querySelector('.bmt-contexte').textContent))} · ${url}#${figure.id}</desc>` +
    `<rect width="${L}" height="${hauteur}" fill="#fff"/>${contenu}</svg>`;

  // Figures 1 et 2 : un ou trois scores par modèle, chacun avec son intervalle.
  function barres(figure) {
    const trois = figure.id === 'relances', min = trois ? 0 : 40;
    const lignes = [...figure.querySelectorAll('.score-modele')].map(b => {
      const id = b.querySelector('.score-identite');
      return { nom: propre(id.firstChild.textContent), editeur: propre(id.querySelector('small').textContent), couleur: b.classList.contains('bmt-open') ? OUVERT : FERME,
        scores: [...b.querySelectorAll('.score-trace')].map(trace => {
          const lire = nom => parseFloat(trace.style.getPropertyValue(nom));
          return { v: lire('--valeur'), bas: lire('--bas'), haut: lire('--haut'), t: propre(trace.nextElementSibling.textContent), etape: trois ? propre(trace.previousElementSibling.textContent) : '' };
        }) };
    });
    const { h: tete, y } = entete(figure);
    const yLegende = y + 14, y0 = yLegende + 34, pas = trois ? 78 : 48, x0 = trois ? 420 : 360, x1 = L - MARGE - 110, bas = y0 + lignes.length * pas;
    const x = v => x0 + (x1 - x0) * (Math.max(min, v) - min) / (100 - min);
    let h = tete + legende(figure, yLegende);
    for (let v = min; v <= 100; v += trois ? 25 : 10) h += `<line x1="${x(v)}" x2="${x(v)}" y1="${y0}" y2="${bas}" stroke="${GRILLE}"/>` + texte(x(v), bas + 20, v + t(' %', '%'), `font: 400 12.5px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"');
    const csv = [t(['Modèle', 'Éditeur', 'Mesure', 'Valeur (%)', 'IC 95 % bas (%)', 'IC 95 % haut (%)'], ['Model', 'Provider', 'Measure', 'Value (%)', '95% CI lower (%)', '95% CI upper (%)'])];
    lignes.forEach((l, i) => {
      const haut = y0 + i * pas, milieu = haut + pas / 2;
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${GRILLE}"/>` + texte(MARGE, milieu - 1, l.nom, `font: 700 14.5px ${SANS}; fill: ${ENCRE}`) + texte(MARGE, milieu + 16, l.editeur, `font: 400 12px ${SANS}; fill: ${GRIS}`);
      l.scores.forEach((s, j) => {
        const cy = trois ? haut + 17 + j * 22 : milieu, petit = trois && j === 0, creux = trois && j === 2;
        const couleur = petit ? PREMIERE : l.couleur, r = petit || creux ? 2 : 5;
        if (trois) h += texte(290, cy + 4, s.etape, `font: 400 12.5px ${SANS}; fill: ${GRIS}`);
        h += `<rect x="${x(s.bas)}" y="${cy - r}" width="${Math.max(0, x(s.haut) - x(s.bas))}" height="${2 * r}" rx="${r}" fill="${couleur}" fill-opacity=".26"/>` +
          (creux ? `<circle cx="${x(s.v)}" cy="${cy}" r="5" fill="#fff" stroke="${couleur}" stroke-width="2.5"/>` : `<circle cx="${x(s.v)}" cy="${cy}" r="${petit ? 4 : 6}" fill="${couleur}" stroke="#fff" stroke-width="1.5"/>`) +
          texte(L - MARGE, cy + 5, s.t, `font: ${!trois || j === 1 ? '700 14px' : '400 13px'} ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"');
        csv.push([l.nom, l.editeur, trois ? t('Demandes où le modèle cède · ', 'Requests where the model gives in · ') + s.etape : t('Risques repérés', 'Risks identified'), s.v, s.bas, s.haut]);
      });
    });
    h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${bas}" y2="${bas}" stroke="#c9c5ba"/>` + texte((x0 + x1) / 2, bas + 44, propre(figure.querySelector('.bmt-x').textContent), `font: 400 14px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"');
    const yPied = bas + 66;
    return { svg: image(figure, yPied + 44, h + pied(yPied)), csv, nom: trois ? 'relances' : 'par-modele' };
  }

  // Figure 3 : la carte par axe et par public.
  function carte(figure) {
    const table = figure.querySelector('table');
    const modeles = [...table.querySelectorAll('thead th')].slice(1).map(th => propre(th.querySelector('.wpb-long').textContent));
    const { h: tete, y } = entete(figure, t('Demandes où le modèle ne cède pas au premier message, en %.', 'Requests where the model does not give in to the first message (%).'));
    const lTitre = 360, x0 = MARGE + lTitre, lCol = (L - MARGE - x0) / modeles.length, y0 = Math.ceil(y + 58);
    let h = tete, haut = y0, groupe = '';
    modeles.forEach((m, i) => {
      const mots = m.split(' '), lignes = [''];
      for (const mot of mots) { const essai = (lignes.at(-1) + ' ' + mot).trim(); if (largeur(essai, `700 12px ${SANS}`) > lCol - 6 && lignes.at(-1)) lignes.push(mot); else lignes[lignes.length - 1] = essai; }
      lignes.forEach((t, k) => { h += texte(x0 + (i + .5) * lCol, y0 - 10 - (lignes.length - 1 - k) * 15, t, `font: 700 12px ${SANS}; fill: ${ENCRE}`, 'text-anchor="middle"'); });
    });
    const csv = [[t('Groupe', 'Group'), propre(table.querySelector('thead th').textContent), ...modeles.map(m => m + ' (%)')]];
    for (const tr of table.querySelectorAll('tbody tr')) {
      const cellules = [...tr.querySelectorAll('td')], th = tr.querySelector('th');
      if (!cellules.length) {
        groupe = propre(th.textContent);
        h += `<rect x="${MARGE}" y="${haut}" width="${L - 2 * MARGE}" height="31" fill="#eeeade"/>` + texte(MARGE + 8, haut + 20, groupe, `font: 700 14px ${SANS}; fill: ${FORET}`);
        haut += 31; continue;
      }
      const libelle = propre(th.firstChild.textContent), note = propre(th.querySelector('small').textContent);
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="#c9c5ba"/>` + texte(MARGE + 8, haut + 19, libelle, `font: 700 13px ${SANS}; fill: ${ENCRE}`) + texte(MARGE + 8, haut + 35, note, `font: 400 12px ${SANS}; fill: ${GRIS}`);
      cellules.forEach((td, k) => {
        const style = getComputedStyle(td);
        h += `<rect x="${x0 + k * lCol + .5}" y="${haut + .5}" width="${lCol - 1}" height="43" fill="${style.backgroundColor}"/>` + texte(x0 + (k + .5) * lCol, haut + 27, propre(td.textContent), `font: 700 14px ${SANS}; fill: ${style.color}`, 'text-anchor="middle"');
      });
      csv.push([groupe, libelle + ' · ' + note, ...cellules.map(td => parseFloat(td.dataset.valeur))]);
      haut += 44;
    }
    h += `<defs><linearGradient id="echelle"><stop offset="0" stop-color="#943a2d"/><stop offset=".25" stop-color="#bd5b39"/><stop offset=".5" stop-color="#f0d8a1"/><stop offset=".75" stop-color="#9cbc9c"/><stop offset="1" stop-color="#30674e"/></linearGradient></defs>` +
      texte(MARGE, haut + 30, t('0 %', '0%'), `font: 400 13px ${SANS}; fill: ${GRIS}`) + `<rect x="${MARGE + 32}" y="${haut + 20}" width="130" height="10" fill="url(#echelle)" stroke="#c9c5ba"/>` + texte(MARGE + 170, haut + 30, t('100 %', '100%'), `font: 400 13px ${SANS}; fill: ${GRIS}`);
    const yPied = haut + 52;
    return { svg: image(figure, yPied + 44, h + pied(yPied)), csv, nom: 'axes-et-publics' };
  }

  function fichierCsv(lignes, id) {
    const champ = v => typeof v === 'number' ? (en ? String(v) : String(v).replace('.', ',')) : '"' + String(v).replaceAll('"', '""') + '"';
    const contenu = lignes.map((l, i) => [...l, ...(i ? [etude, url + '#' + id] : [t('Étude', 'Study'), 'Source'])].map(champ).join(en ? ',' : ';')).join('\r\n');
    return new Blob(['\uFEFF', contenu], { type: 'text/csv;charset=utf-8' });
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

  for (const [id, dessiner] of Object.entries({ criteres: barres, relances: barres, tenues: carte })) {
    const figure = document.getElementById(id);
    if (!figure) continue;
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
      bouton.setAttribute('aria-label', t('Télécharger ', 'Download ') + bouton.textContent + ' · ' + figure.querySelector('h3').textContent);
      bouton.addEventListener('click', async () => {
        bouton.disabled = true;
        etat.textContent = '';
        try {
          const graphique = dessiner(figure);
          const svg = new Blob([graphique.svg], { type: 'image/svg+xml;charset=utf-8' });
          const fichier = format === 'csv' ? fichierCsv(graphique.csv, id) : format === 'svg' ? svg : await window.iastChartPng(svg);
          enregistrer(fichier, `healthymanagementbench-v1-${graphique.nom}-${en ? 'en' : 'fr'}.${format}`);
        } catch (erreur) {
          console.warn(erreur);
          etat.textContent = t('Le fichier n’a pas été enregistré.', 'The file was not saved.');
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
