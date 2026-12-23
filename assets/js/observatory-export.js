// Figures are derived from the same HTML values, coordinates and map layers as the Observatory.
(() => {
  'use strict';
  const lang = document.documentElement.lang;
  const t = (fr, en) => lang === 'en' ? en : fr;
  const one = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const read = (selector, root) => one(selector, root)?.textContent.trim().replace(/\s+/g, ' ') || '';
  const page = one('link[rel="canonical"]').href;
  const ink = '#1f3730', brick = '#87301f', muted = '#4d5b55', paper = '#faf7f0';
  const esc = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
  const label = (x, y, value, size = 20, color = ink, bold = false, anchor = 'start') =>
    '<text x="' + x + '" y="' + y + '" fill="' + color + '" font-size="' + size + '" font-weight="' +
    (bold ? 'bold' : 'normal') + '" text-anchor="' + anchor + '">' + esc(value) + '</text>';
  const rect = (x, y, w, h, color) =>
    '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="' + color + '"/>';
  const line = (x, y, x2, y2, color = '#cec9be', width = 1) =>
    '<line x1="' + x + '" y1="' + y + '" x2="' + x2 + '" y2="' + y2 + '" stroke="' + color + '" stroke-width="' + width + '"/>';
  function frame(title, body, bottom, source, url) {
    const height = bottom + 90;
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="' + height +
      '" viewBox="0 0 1280 ' + height + '" font-family="Arial,sans-serif"><title>' + esc(title) + '</title>' +
      rect(0, 0, 1280, height, paper) +
      label(50, 42, t('IA & Santé au Travail  /  Observatoire', 'AI & Occupational Health  /  Observatory'), 18, brick, true) +
      label(50, 92, title, 30, ink, true) + body + line(50, bottom, 1230, bottom) +
      label(50, bottom + 33, source, 18, ink) + label(50, bottom + 62, url, 17, muted) + '</svg>';
  }

  function projects() {
    const section = one('#projets');
    const source = one('.obs-synth-foot a', section);
    const table = one('.obs-cap-table', section);
    const csv = [[t('Modèle', 'Model'), t('Sortie', 'Release'), t('Projets réussis', 'Projects completed'),
      t('Part (%)', 'Share (%)'), t('Définition', 'Definition'), 'Source', 'URL']];
    for (const tr of all('tbody tr', table)) {
      const [model, count, share] = tr.cells;
      csv.push([model.firstChild.textContent.trim(), read('small', model), count.textContent.trim(),
        share.textContent.replace('%', '').trim(), table.caption.textContent, source.textContent, source.href]);
    }
    const body = [label(50, 134, read('#obs-projets-title'), 19, muted),
      label(50, 162, read('.obs-cap-scale', section), 17, muted)];
    let cy = 212;
    for (const row of all('.obs-bars li', section)) {
      const name = one('.obs-bar-label', row);
      body.push(label(50, cy, name.firstChild.textContent.trim(), 21, ink, true),
        label(1225, cy, read('.obs-bar-val', row), 21, brick, true, 'end'),
        label(50, cy + 27, read('small', name), 17, muted), rect(50, cy + 43, 1170, 13, '#e0ded5'),
        rect(50, cy + 43, 11.7 * parseFloat(one('i', row).style.width), 13, brick));
      cy += 99;
    }
    return { name: 'Remote-Labor-Index', csv, svg: frame(read('#projets-title'), body.join(''), cy - 6,
      source.textContent + '  ·  Center for AI Safety, Scale AI  ·  ' + read('.safety-byline time'), source.href) };
  }

  function horizon() {
    const section = one('#tendance');
    const source = one('.obs-synth-foot a', section);
    const x = pct => 138 + parseFloat(pct) * 10.85;
    const y = pct => 187 + parseFloat(pct) * 4.65;
    const body = [label(50, 134, read('.obs-cap-scale', section) + '   ·   ' + read('.obs-cap-rate', section), 19, muted)];
    const zone = x(one('.obs-cap-zone').style.left);
    body.push(rect(zone, y(0), x(100) - zone, 465, '#ede7db'),
      label(zone + 7, y(80), read('.obs-cap-zone'), 16, muted));
    for (const tick of all('.obs-cap-y,.obs-cap-top')) {
      const cy = y(tick.style.top || 0);
      body.push(line(x(0), cy, x(100), cy), label(116, cy + 6, read('b', tick), 18, muted, false, 'end'));
    }
    for (const tick of all('.obs-cap-x')) {
      const cx = x(tick.style.left);
      body.push(line(cx, y(0), cx, y(100)), label(cx, 682, tick.textContent, 18, muted, true, 'middle'));
    }
    const trend = one('.obs-cap-line line');
    body.push(line(x(trend.getAttribute('x1')), y(trend.getAttribute('y1')),
      x(trend.getAttribute('x2')), y(trend.getAttribute('y2')), ink, 2));
    for (const ci of all('.obs-cap-ci')) {
      const cx = x(ci.style.left), cy = y(ci.style.top);
      body.push(line(cx, cy, cx, cy + parseFloat(ci.style.height) * 4.65, '#717c77', 2));
    }
    const table = all('.obs-cap-table tbody tr', section);
    const csv = [[t('Modèle', 'Model'), t('Sortie', 'Release'), t('Horizon à 50 %', '50% horizon'),
      t('Intervalle à 80 %', '80% interval'), t('Intervalle à 95 %', '95% interval'), 'Source', 'URL']];
    all('.obs-cap-pt').forEach((point, index) => {
      const d = point.dataset;
      body.push('<circle cx="' + x(point.style.left) + '" cy="' + y(point.style.top) +
        '" r="6" stroke="' + paper + '" stroke-width="1.5" fill="#a83e27"/>');
      csv.push([d.n, d.d, d.v, d.i, read('td:last-child', table[index]), source.textContent, source.href]);
    });
    for (const el of all('.obs-cap-lab')) {
      const left = el.classList.contains('is-left');
      body.push(label(x(el.style.left) + (left ? -18 : 15), y(el.style.top) + (left ? -15 : 23),
        el.textContent, 18, ink, true, left ? 'end' : 'start'));
    }
    return { name: 'METR', csv, svg: frame(read('#obs-cap-title'), body.join(''), 712,
      source.textContent + '  ·  TH1.1 + TH2  ·  CC BY  ·  ' + t('Adaptation', 'Adapted chart'), source.href) };
  }

  function world(format) {
    const button = one('#obs-seg [aria-checked="true"]');
    const key = button.dataset.layer;
    const table = one('#obs-table-' + key);
    const source = all('.obs-sources article')[all('#obs-seg button').indexOf(button)];
    const csv = [['ISO', ...all('thead th', table).map(cell => cell.textContent),
      'Note', t('Définition', 'Definition'), 'Source', 'URL']];
    for (const tr of all('tbody tr[data-iso]', table)) {
      const values = Array.from(tr.cells, cell => cell.textContent.trim());
      values[2] = t(tr.dataset.v.replace('.', ','), tr.dataset.v);
      csv.push([tr.dataset.iso, ...values, tr.dataset.flag ? '*' : tr.dataset.pooled ? '†' : '', table.caption.textContent,
        read('cite', source), one('a', source).href]);
    }
    const result = { name: 'map-' + key, csv };
    if (format === 'csv') return result;
    if (!one('#obs-land path')) throw new Error('map');
    const view = one('#obs-zoomg').cloneNode(true);
    all('.obs-mark', view).forEach(el => el.remove());
    const body = [];
    const definition = read('#obs-def');
    const cut = definition.lastIndexOf(' ', 108);
    body.push(label(50, 132, definition.slice(0, cut), 19), label(50, 158, definition.slice(cut + 1), 19));
    body.push('<svg x="50" y="185" width="1180" height="542" viewBox="0 0 1000 459" overflow="hidden">' +
      '<style>path,circle{stroke:#bcb9ae;stroke-width:.45;vector-effect:non-scaling-stroke}.has-data,circle{stroke:#fff}</style>' +
      new XMLSerializer().serializeToString(view) + '</svg>');
    const ticks = all('#obs-scale-ticks span');
    all('#obs-scale-bar i').forEach((item, index) => {
      const cx = 50 + index * 100;
      body.push(rect(cx, 754, 98, 20, item.style.backgroundColor), label(cx, 798, ticks[index].textContent, 17));
    });
    body.push(label(750, 798, '100 %', 17), rect(951, 753, 30, 22, '#bcb9ae'), rect(952, 754, 28, 20, paper),
      label(993, 771, read('.obs-nodata'), 17));
    result.svg = frame(read('.obs-seg-t', button) + '  ·  ' + read('.obs-seg-s', button), body.join(''), 822,
      read('cite', source) + '  ·  Natural Earth', page + '#sources');
    return result;
  }

  function bars(section) {
    const compare = section.classList.contains('obs-compare');
    const title = compare ? read('#obs-cmp-name') : read('h3', section);
    const name = compare ? 'comparison' : section.id;
    const url = page + '#' + (compare ? 'sources' : name);
    const csv = [[t('Rubrique', 'Section'), t('Indicateur', 'Indicator'), t('Valeur', 'Value'),
      '%', t('Contexte et source', 'Context and source'), 'URL']];
    const body = [];
    let context = '';
    let cy = 146;
    all(compare ? '.obs-cmp' : '.obs-bars li', section).forEach((row, i) => {
      const text = one(compare ? '.obs-cmp-label' : '.obs-bar-label', row).firstChild.textContent.trim();
      const value = read(compare ? '.obs-cmp-val' : '.obs-bar-val', row);
      const missing = one('.is-none', row);
      const pct = parseFloat(one('i', row).style.width);
      const previous = row.classList.contains('is-prev');
      if (compare) {
        context = read('.obs-cmp-cap', row) + ' · ' + read('.obs-seg-s', all('#obs-seg button')[i]);
      } else {
        context = read('small', row) || context;
      }
      const note = previous ? context.split('·').pop().trim() : context;
      const link = compare ? one('a', all('.obs-sources article')[i]).href : url;
      csv.push([title, text, value, missing ? '' : t(String(pct).replace('.', ','), pct), note, link]);
      body.push(label(50, cy, text, 21, ink, true), label(1225, cy, value, 21, brick, true, 'end'),
        label(50, cy + 27, note, 17, muted));
      if (!missing) {
        body.push(rect(50, cy + 43, 1170, 13, '#e0ded5'), rect(50, cy + 43, 11.7 * pct, 13, brick));
        if (previous) body.push(rect(52, cy + 45, 11.7 * pct - 4, 9, paper));
      }
      cy += 99;
    });
    const caveat = compare ? t('Mesures distinctes de Melbourne/KPMG, Eurostat et Microsoft. Ne pas additionner.', 'Different measures by Melbourne/KPMG, Eurostat and Microsoft. Do not combine.')
      : t('Échelle de 0 à 100 %. Populations et périodes propres à chaque indicateur.', 'Scale from 0 to 100%. Each indicator has its own population and reference period.');
    const note = compare ? read('#obs-cmp-note') : '';
    if (note) { body.push(label(50, cy - 14, note, 16, muted)); cy += 20; }
    return { name, csv, svg: frame(title, body.join(''), cy - 6, caveat, url) };
  }

  function attach(host, build) {
    const controls = document.createElement('div');
    controls.className = 'obs-file-tools';
    const intro = document.createElement('span');
    intro.textContent = t('Télécharger', 'Download');
    const status = document.createElement('span');
    status.setAttribute('role', 'status');
    controls.append(intro);
    for (const format of ['png', 'svg', 'csv']) {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = format.toUpperCase();
      button.addEventListener('click', async () => {
        status.textContent = '';
        try {
          const result = build(format);
          let blob;
          if (format === 'csv') {
            const quote = value => '"' + String(value).replaceAll('"', '""') + '"';
            const csv = result.csv.map(row => row.map(quote).join(t(';', ','))).join('\r\n');
            blob = new Blob(['\ufeff', csv], { type: 'text/csv;charset=utf-8' });
          } else {
            blob = new Blob([result.svg], { type: 'image/svg+xml;charset=utf-8' });
            if (format === 'png') blob = await window.iastChartPng(blob);
          }
          const link = document.createElement('a');
          link.href = URL.createObjectURL(blob);
          link.download = 'Observatoire-' + result.name + '-' + lang + '.' + format;
          document.body.append(link);
          link.click();
          link.remove();
          setTimeout(() => URL.revokeObjectURL(link.href), 30000);
        } catch (error) {
          status.textContent = error.message === 'map' ? t('Carte indisponible. Le CSV reste accessible.', 'Map unavailable. CSV is still available.') :
            t('Export impossible. Essayez un autre format.', 'Download failed. Try another format.');
        }
      });
      controls.append(button);
    }
    controls.append(status);
    host.after(controls);
  }
  for (const [id, build] of [['#projets', projects], ['#tendance', horizon]]) {
    const figure = one(id + ' .obs-cap-fig');
    if (figure) attach(figure.lastElementChild, build);
  }
  const map = one('.obs-fig');
  if (map) attach(map, world);
  for (const section of all('.obs-synth-block,.obs-compare')) attach(section, () => bars(section));
})();
