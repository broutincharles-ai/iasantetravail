// Droit & santé au travail : tous les résultats sont dans le HTML. Ce script ajuste la phrase de contexte,
// affiche le détail au survol comme sur les pages OccupationalHealthBench, et ajoute à chaque figure ses
// téléchargements (PNG, SVG, CSV), dessinés à partir des valeurs de la page.
(() => {
  const report = document.querySelector('.bmt-results');
  if (!report) return;
  const en = document.documentElement.lang === 'en';
  const t = (fr, anglais) => en ? anglais : fr;

  // ---------- Phrase de contexte : sur une ligne dès qu'elle reste lisible ----------
  const contextes = [...report.querySelectorAll('.bmt-contexte')];
  const mesure = document.createElement('canvas').getContext('2d');
  let frame = 0;
  function fitContext() {
    frame = 0;
    for (const el of contextes) {
      el.style.fontSize = el.style.whiteSpace = '';
      const style = getComputedStyle(el);
      mesure.font = `${style.fontWeight} 100px ${style.fontFamily}`;
      const corps = Math.min(21, Math.floor(el.clientWidth / mesure.measureText(el.textContent.trim()).width * 1000) / 10 - .1);
      if (corps >= 14) { el.style.fontSize = corps + 'px'; el.style.whiteSpace = 'nowrap'; }
    }
  }
  const schedule = () => { if (!frame) frame = requestAnimationFrame(fitContext); };
  fitContext();
  window.addEventListener('resize', schedule);
  document.fonts?.ready.then(schedule);

  // ---------- Détail au survol, au clavier et au toucher ----------
  let activeTip = null;
  function closeTip() {
    if (activeTip) activeTip.hidden = true;
    activeTip = null;
  }
  function showTip(target, x, y) {
    closeTip();
    const tip = target.closest('.bmt-figure')?.querySelector('.bmt-inspect');
    if (!target.dataset.bmtHeat || !tip) return;
    tip.textContent = target.dataset.bmtHeat;
    tip.hidden = false;
    activeTip = tip;
    const box = tip.getBoundingClientRect();
    const left = Math.max(8, Math.min(innerWidth - box.width - 8, x - box.width / 2));
    const top = y > box.height + 18 ? y - box.height - 12 : Math.min(innerHeight - box.height - 8, y + 18);
    tip.style.left = left + 'px';
    tip.style.top = Math.max(8, top) + 'px';
  }
  const selector = '[data-bmt-heat]';
  report.addEventListener('pointermove', event => {
    if (event.pointerType === 'touch') return;
    const target = event.target.closest(selector);
    if (target) showTip(target, event.clientX, event.clientY);
    else closeTip();
  });
  report.addEventListener('pointerleave', closeTip);
  document.addEventListener('click', event => {
    const target = event.target.closest?.(selector);
    if (target && report.contains(target)) {
      const box = target.getBoundingClientRect();
      showTip(target, event.clientX || box.left + box.width / 2, event.clientY || box.top);
    } else closeTip();
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeTip(); });
  window.addEventListener('scroll', closeTip, { passive: true });

  // ---------- Téléchargements ----------
  const L = 1200, MARGE = 44;
  const ENCRE = '#171a18', GRIS = '#545b54', GRILLE = '#e5e1d7', FILET = '#c9c5ba', FORET = '#1f3730', PISTE = '#eeeeeb';
  const COULEURS = {
    'dl-sans': '#858e81', 'dl-legi': '#1f3730', 'dl-lean': '#a2442e',
    'dl-juste': '#30674e', 'dl-fausse': '#171a18', 'dl-format': '#dc965f', 'dl-vide': '#dbdacf'
  };
  const SANS = 'Arial, Helvetica, sans-serif', SERIF = 'Georgia, Times, serif';
  const etude = t('Droit & santé au travail, étude pilote', 'Occupational health law pilot');
  const url = document.querySelector('link[rel="canonical"]')?.href || location.href.split('#')[0];
  const periode = report.querySelector('.bmt-summary time')?.dateTime;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const propre = s => String(s || '').replace(/​/g, '').replace(/\s+/g, ' ').trim();
  const largeur = (chaine, police) => { mesure.font = police; return mesure.measureText(chaine).width; };
  const texte = (x, y, contenu, style = '', extra = '') => `<text x="${x}" y="${y}" style="${style}" ${extra}>${esc(contenu)}</text>`;
  const couleur = el => COULEURS[[...el.classList].find(c => COULEURS[c])] || GRIS;
  const sansRenvoi = el => propre(el.textContent).replace(/†/g, '').trim();

  // Coupe un texte en lignes qui tiennent dans la largeur donnée.
  function lignes(chaine, police, maximum) {
    const sortie = [''];
    for (const mot of propre(chaine).split(' ')) {
      const essai = (sortie.at(-1) + ' ' + mot).trim();
      if (sortie.at(-1) && largeur(essai, police) > maximum) sortie.push(mot);
      else sortie[sortie.length - 1] = essai;
    }
    return sortie;
  }
  function paragraphe(y, chaine, taille = 13) {
    const police = `400 ${taille}px ${SANS}`;
    const rangs = lignes(chaine, police, L - 2 * MARGE);
    return { h: rangs.map((r, i) => texte(MARGE, y + i * (taille + 6), r, `font: ${police}; fill: ${GRIS}`)).join(''), y: y + rangs.length * (taille + 6) };
  }

  function entete(figure) {
    const contexte = propre(figure.querySelector('.bmt-contexte')?.textContent);
    const titre = propre(figure.querySelector('h3')?.textContent);
    const corps = Math.min(24, Math.floor((L - 2 * MARGE) * 99 / largeur(contexte, `700 100px ${SANS}`)));
    const tailleTitre = Math.min(29, Math.floor((L - 2 * MARGE) * 99 / largeur(titre, `500 100px ${SERIF}`)));
    const y = MARGE + 8;
    return {
      h: texte(MARGE, y, contexte, `font: 700 ${corps}px ${SANS}; fill: ${FORET}`) +
        texte(MARGE, y + 40, titre, `font: 500 ${tailleTitre}px ${SERIF}; fill: ${ENCRE}`),
      y: y + 72
    };
  }
  // Notes sous le tracé (axe, renvoi), puis la source.
  function pied(figure, y) {
    let h = '';
    for (const note of figure.querySelectorAll(':scope > .bmt-axis, :scope > .dl-note')) {
      const bloc = paragraphe(y + 20, sansRenvoi(note).replace(/^/, note.querySelector('sup') ? '† ' : ''));
      h += bloc.h;
      y = bloc.y - 6;
    }
    y += 22;
    const source = ['Source', etude, url, periode].filter(Boolean).join(' · ');
    h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y}" y2="${y}" stroke="${GRILLE}"/>` +
      texte(MARGE, y + 24, source, `font: 400 13px ${SANS}; fill: ${GRIS}`);
    return { h, hauteur: y + 44 };
  }
  const document_svg = (figure, hauteur, contenu) =>
    `<svg xmlns="http://www.w3.org/2000/svg" xml:lang="${en ? 'en' : 'fr'}" role="img" width="${L}" height="${hauteur}" viewBox="0 0 ${L} ${hauteur}">` +
    `<title>${esc(propre(figure.querySelector('h3').textContent))} · ${esc(etude)}</title>` +
    `<desc>${esc(propre(figure.querySelector('.bmt-contexte').textContent))} · ${esc(url)}#${figure.id}</desc>` +
    `<rect width="${L}" height="${hauteur}" fill="#fff"/>${contenu}</svg>`;
  const barre = (x, y, l, h, fond) => l <= 0 ? '' : `<path d="M${x} ${y}h${Math.max(0, l - 2)}a2 2 0 0 1 2 2v${h - 4}a2 2 0 0 1 -2 2h${-Math.max(0, l - 2)}z" fill="${fond}"/>`;

  // 1. Écarts appariés : un point et son intervalle par comparaison.
  function ecarts(figure) {
    const { h: tete, y } = entete(figure);
    const legende = [...figure.querySelectorAll('.bmt-legend li')].map(li => propre(li.textContent));
    const x0 = 420, x1 = L - MARGE - 130, MIN = -5, MAX = 40;
    const x = v => x0 + (x1 - x0) * (v - MIN) / (MAX - MIN);
    let h = tete + `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y - 11}" y2="${y - 11}" stroke="${GRILLE}"/>` +
      `<circle cx="${MARGE + 7}" cy="${y + 9}" r="6.5" fill="${FORET}"/>` + texte(MARGE + 22, y + 14, legende[0], `font: 400 14px ${SANS}; fill: ${GRIS}`) +
      `<rect x="${MARGE + 52 + largeur(legende[0], `400 14px ${SANS}`)}" y="${y + 4}" width="26" height="10" rx="5" fill="#b8bab3"/>` +
      texte(MARGE + 86 + largeur(legende[0], `400 14px ${SANS}`), y + 14, legende[1], `font: 400 14px ${SANS}; fill: ${GRIS}`) +
      `<line x1="${MARGE}" x2="${L - MARGE}" y1="${y + 29}" y2="${y + 29}" stroke="${GRILLE}"/>`;
    let haut = y + 44;
    const debut = haut, pas = 56, zones = [];
    const csv = [[t('Comparaison', 'Comparison'), t('Comparaisons', 'Comparisons'), t('Écart (points)', 'Difference (points)'),
      t('IC 95 % bas', 'Lower 95% CI'), t('IC 95 % haut', 'Upper 95% CI')]];
    let rangs = '';
    for (const el of figure.querySelectorAll('.dl-ecarts > .dl-ecart-rang, .dl-ecarts > .dl-ecart-groupe')) {
      if (el.classList.contains('dl-ecart-groupe')) {
        zones.push([haut, haut + 34]);
        rangs += `<rect x="${MARGE}" y="${haut}" width="${L - 2 * MARGE}" height="34" fill="#f6f3ea"/>` +
          texte(MARGE + 8, haut + 22, propre(el.textContent), `font: 700 14px ${SANS}; fill: ${FORET}`);
        haut += 34;
        continue;
      }
      const trace = el.querySelector('.dl-ecart-trace').style;
      const lire = nom => parseFloat(trace.getPropertyValue(nom));
      const v = lire('--v'), bas = lire('--bas'), hautIc = lire('--haut');
      const nom = el.querySelector('.dl-ecart-nom');
      const cy = haut + pas / 2;
      rangs += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${GRILLE}"/>` +
        texte(MARGE, cy - 2, propre(nom.firstChild.textContent), `font: 700 14.5px ${SANS}; fill: ${ENCRE}`) +
        texte(MARGE, cy + 16, propre(nom.querySelector('small').textContent), `font: 400 12px ${SANS}; fill: ${GRIS}`) +
        `<rect x="${x(bas)}" y="${cy - 5}" width="${x(hautIc) - x(bas)}" height="10" rx="5" fill="#b8bab3"/>` +
        `<circle cx="${x(v)}" cy="${cy}" r="6.5" fill="${FORET}" stroke="#fff" stroke-width="2"/>` +
        texte(L - MARGE, cy + 5, propre(el.querySelector('.dl-ecart-valeur').textContent), `font: 700 14.5px ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"');
      csv.push([propre(nom.firstChild.textContent), +el.dataset.n, v, bas, hautIc]);
      haut += pas;
    }
    // Graduations derrière les lignes, interrompues par l'intertitre.
    let grille = '';
    for (let g = 0; g <= MAX; g += 10) {
      grille += `<line x1="${x(g)}" x2="${x(g)}" y1="${debut}" y2="${haut}" stroke="${g ? GRILLE : '#8c9189'}"/>` +
        texte(x(g), haut + 20, (g ? '+' : '') + g, `font: 400 12.5px ${SANS}; fill: ${GRIS}`, 'text-anchor="middle"');
    }
    h += grille + rangs + `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${FILET}"/>`;
    const fin = pied(figure, haut + 22);
    return { svg: document_svg(figure, fin.hauteur, h + fin.h), csv, nom: t('ecarts', 'differences') };
  }

  // 2. Tableaux à barres : une ligne par modèle ou par domaine, une colonne par condition.
  function tableauBarres(figure) {
    const table = figure.querySelector('table');
    const colonnes = [...table.querySelectorAll('thead th')].slice(1);
    const conditions = colonnes.filter(th => !th.classList.contains('dl-ecart'));
    const ecart = colonnes.find(th => th.classList.contains('dl-ecart'));
    const { h: tete, y } = entete(figure);
    let h = tete, haut = y;
    const legende = [...figure.querySelectorAll('.bmt-legend li')];
    if (legende.length) {
      let xl = MARGE;
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut - 11}" y2="${haut - 11}" stroke="${GRILLE}"/>`;
      legende.forEach((li, i) => {
        h += i ? `<rect x="${xl + .75}" y="${haut + 4.75}" width="20.5" height="8.5" fill="#fff" stroke="#737a72" stroke-width="1.5"/>`
          : `<rect x="${xl}" y="${haut + 4}" width="22" height="10" fill="#737a72"/>`;
        h += texte(xl + 30, haut + 14, propre(li.textContent), `font: 400 14px ${SANS}; fill: ${GRIS}`);
        xl += 30 + largeur(propre(li.textContent), `400 14px ${SANS}`) + 30;
      });
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut + 29}" y2="${haut + 29}" stroke="${GRILLE}"/>`;
      haut += 44;
    }
    const lNom = 300, lEcart = ecart ? 96 : 0;
    const xCol = i => MARGE + lNom + i * (L - 2 * MARGE - lNom - lEcart) / conditions.length;
    const lCol = xCol(1) - xCol(0), lValeur = 58, xBarre = 70, lBarre = lCol - xBarre - 26;
    h += texte(MARGE, haut + 14, propre(table.querySelector('thead th').textContent), `font: 400 13.5px ${SANS}; fill: ${GRIS}`);
    conditions.forEach((th, i) => {
      h += barre(xCol(i), haut + 4, 14, 9, couleur(th.querySelector('.dl-cle'))) +
        texte(xCol(i) + 22, haut + 14, propre(th.textContent), `font: 700 13.5px ${SANS}; fill: ${ENCRE}`);
    });
    if (ecart) h += texte(L - MARGE, haut + 14, propre(ecart.title || ecart.textContent), `font: 400 13.5px ${SANS}; fill: ${GRIS}`, 'text-anchor="end"');
    haut += 26;
    const secondaire = !!table.querySelector('[data-finale]');
    const csv = [[propre(table.querySelector('thead th').textContent),
      ...conditions.flatMap(th => secondaire ? [sansRenvoi(th) + t(' · format strict', ' · strict format'), sansRenvoi(th) + t(' · lecture secondaire', ' · secondary reading')] : [sansRenvoi(th)]),
      ...(ecart ? [propre(ecart.title || ecart.textContent)] : [])]];
    for (const tr of table.querySelectorAll('tbody tr')) {
      const th = tr.querySelector('th'), petit = th.querySelector('small');
      const pas = 46, cy = haut + pas / 2;
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${GRILLE}"/>`;
      if (petit) {
        h += texte(MARGE, cy - 2, propre(th.firstChild.textContent), `font: 700 14.5px ${SANS}; fill: ${ENCRE}`) +
          texte(MARGE, cy + 15, propre(petit.textContent), `font: 400 12px ${SANS}; fill: ${GRIS}`);
      } else h += texte(MARGE, cy + 5, propre(th.textContent), `font: 700 14.5px ${SANS}; fill: ${ENCRE}`);
      const ligne = [propre(th.firstChild.textContent)];
      [...tr.querySelectorAll('td')].forEach((td, i) => {
        if (td.classList.contains('dl-ecart')) {
          h += texte(L - MARGE, cy + 5, propre(td.textContent), `font: 700 14.5px ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"');
          ligne.push(+td.dataset.v);
          return;
        }
        const fond = couleur(td), x0 = xCol(i) + xBarre;
        const plein = parseFloat(td.querySelector('.dl-trace i:not(.dl-creux)').style.width) / 100;
        const creux = td.querySelector('.dl-creux');
        h += texte(xCol(i) + lValeur, cy + 5, propre(td.querySelector('b').textContent), `font: 700 14.5px ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"') +
          `<rect x="${x0}" y="${cy - 5}" width="${lBarre}" height="10" fill="${PISTE}"/>`;
        if (creux) {
          const l = lBarre * parseFloat(creux.style.width) / 100;
          h += `<rect x="${x0 + .75}" y="${cy - 4.25}" width="${l - 1.5}" height="8.5" fill="#fff" stroke="${fond}" stroke-width="1.5"/>`;
        }
        h += barre(x0, cy - 5, Math.max(2, lBarre * plein), 10, fond);
        ligne.push(+td.dataset.v);
        if (secondaire) ligne.push(+(td.dataset.finale ?? td.dataset.v));
      });
      csv.push(ligne);
      haut += pas;
    }
    h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${FILET}"/>`;
    const fin = pied(figure, haut);
    const nom = { 'par-modele': t('par-modele', 'by-model'), 'par-domaine': t('par-domaine', 'by-area'), cout: t('cout', 'cost') }[figure.id];
    return { svg: document_svg(figure, fin.hauteur, h + fin.h), csv, nom };
  }

  // 3. Réponses rendues : quatre effectifs par condition et une barre découpée dans les mêmes proportions.
  function reponses(figure) {
    const table = figure.querySelector('table');
    const colonnes = [...table.querySelectorAll('thead th')].slice(1);
    const { h: tete, y } = entete(figure);
    const lNom = 300, lCol = (L - 2 * MARGE - lNom) / colonnes.length;
    const xFin = i => MARGE + lNom + (i + 1) * lCol;
    let h = tete + texte(MARGE, y + 14, propre(table.querySelector('thead th').textContent), `font: 400 13.5px ${SANS}; fill: ${GRIS}`);
    colonnes.forEach((th, i) => {
      const nom = propre(th.textContent);
      h += texte(xFin(i), y + 14, nom, `font: 700 13.5px ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"') +
        barre(xFin(i) - largeur(nom, `700 13.5px ${SANS}`) - 22, y + 4, 14, 9, couleur(th.querySelector('.dl-cle')));
    });
    let haut = y + 26;
    const csv = [[propre(table.querySelector('thead th').textContent), ...colonnes.map(th => propre(th.textContent))]];
    for (const tr of table.querySelectorAll('tbody tr:not(.dl-pile-rang)')) {
      const nombres = [...tr.querySelectorAll('td')].map(td => propre(td.textContent));
      h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${GRILLE}"/>` +
        texte(MARGE, haut + 27, propre(tr.querySelector('th').textContent), `font: 700 14.5px ${SANS}; fill: ${ENCRE}`);
      nombres.forEach((n, i) => { h += texte(xFin(i), haut + 27, n, `font: 700 14.5px ${SANS}; fill: ${ENCRE}`, 'text-anchor="end"'); });
      const segments = [...tr.nextElementSibling.querySelectorAll('.dl-pile i')];
      const total = segments.reduce((somme, s) => somme + +s.dataset.v, 0);
      const utile = L - 2 * MARGE - 2 * (segments.length - 1);
      let xs = MARGE;
      for (const s of segments) {
        const l = utile * +s.dataset.v / total;
        h += `<rect x="${xs}" y="${haut + 40}" width="${l}" height="10" fill="${couleur(s)}"/>`;
        xs += l + 2;
      }
      csv.push([propre(tr.querySelector('th').textContent), ...nombres.map(Number)]);
      haut += 64;
    }
    h += `<line x1="${MARGE}" x2="${L - MARGE}" y1="${haut}" y2="${haut}" stroke="${FILET}"/>`;
    const fin = pied(figure, haut);
    return { svg: document_svg(figure, fin.hauteur, h + fin.h), csv, nom: t('reponses', 'responses') };
  }

  function fichierCsv(rangs, id) {
    const separateur = en ? ',' : ';';
    const champ = v => typeof v === 'number' ? (en ? String(v) : String(v).replace('.', ','))
      : '"' + String(v).replaceAll('"', '""') + '"';
    const contenu = rangs.map((rang, i) => [...rang, ...(i ? [etude, url + '#' + id] : [t('Étude', 'Study'), 'Source'])]
      .map(champ).join(separateur)).join('\r\n');
    return new Blob(['﻿', contenu], { type: 'text/csv;charset=utf-8' });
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

  const dessins = { ecarts, 'par-modele': tableauBarres, sorties: reponses, 'par-domaine': tableauBarres, cout: tableauBarres };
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
            : await window.iastChartPng(new Blob([graphique.svg], { type: 'image/svg+xml;charset=utf-8' }));
          if (!fichier) throw new Error('PNG');
          enregistrer(fichier, `${t('droit-lean-pilote', 'law-lean-pilot')}-${graphique.nom}-${en ? 'en' : 'fr'}.${format}`);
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
