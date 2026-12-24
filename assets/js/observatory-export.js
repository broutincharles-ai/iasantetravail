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
  // Coupe un texte en lignes de largeur voisine, mesurées dans la police de l’image.
  const ruler = document.createElement('canvas').getContext('2d');
  const measure = (text, size, bold) => {
    ruler.font = (bold ? 'bold ' : '') + size + 'px Arial,sans-serif';
    return ruler.measureText(text).width;
  };
  const lay = (text, width, size, bold) => text.split(' ').reduce((lines, word) => {
    const joined = lines.length ? lines[lines.length - 1] + ' ' + word : word;
    if (lines.length && measure(joined, size, bold) <= width) lines[lines.length - 1] = joined;
    else lines.push(word);
    return lines;
  }, []);
  const wrap = (text, width, size, bold) => {
    let best = lay(text, width, size, bold);
    if (best.length > 1) {
      for (let w = width - 10; w > width / 2; w -= 10) {
        const next = lay(text, w, size, bold);
        if (next.length > best.length) break;
        best = next;
      }
    }
    return best;
  };
  // « title » : une ligne, ou un tableau de lignes
  function frame(title, body, bottom, source, url) {
    const height = bottom + 90;
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="' + height +
      '" viewBox="0 0 1280 ' + height + '" font-family="Arial,sans-serif"><title>' + esc([].concat(title).join(' ')) + '</title>' +
      rect(0, 0, 1280, height, paper) +
      label(50, 42, t('IA & Santé au Travail  /  Observatoire', 'AI & Occupational Health  /  Observatory'), 18, brick, true) +
      [].concat(title).map((text, i) => label(50, 92 + 38 * i, text, 30, ink, true)).join('') + body + line(50, bottom, 1230, bottom) +
      label(50, bottom + 33, source, 18, ink) + label(50, bottom + 62, url, 17, muted) + '</svg>';
  }

  function horizon() {
    const section = one('#tendance');
    const source = one('figcaption a', section);
    const x = pct => 138 + parseFloat(pct) * 10.85;
    const y = pct => 187 + parseFloat(pct) * 4.65;
    const body = [label(50, 130, read('#obs-cap-title'), 19, muted),
      label(50, 158, read('.obs-cap-scale', section) + '   ·   ' + read('.obs-cap-rate', section), 17, muted)];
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
    return { name: 'METR', csv, svg: frame(read('h2', section), body.join(''), 712,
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

  const decimal = value => t(String(value).replace('.', ','), value);
  const percent = value => decimal(value) + t('\u00a0%', '%');

  // Le pays choisi dans les trois sources
  function country() {
    const title = read('#obs-cmp-name');
    const csv = [[t('Pays', 'Country'), 'Source', t('Valeur', 'Value'), '%', t('Qui est compté', 'Who is counted'), 'URL']];
    const body = [];
    let cy = 146;
    all('#obs-seg .obs-seg-btn').forEach((tab, i) => {
      const value = read('.obs-seg-v', tab), missing = one('.obs-seg-v.is-none', tab);
      const pct = parseFloat(one('i', tab).style.width);
      const context = read('.obs-seg-c', tab) + ' · ' + read('.obs-seg-s', tab);
      csv.push([title, read('.obs-seg-t', tab), value, missing ? '' : decimal(pct), context, one('a', all('.obs-sources article')[i]).href]);
      body.push(label(50, cy, read('.obs-seg-t', tab), 21, ink, true), label(1225, cy, value, 21, brick, true, 'end'),
        label(50, cy + 27, context, 17, muted));
      if (!missing) body.push(rect(50, cy + 43, 1170, 13, '#e0ded5'), rect(50, cy + 43, 11.7 * pct, 13, brick));
      cy += 99;
    });
    if (!one('#obs-note').hidden) { body.push(label(50, cy - 14, read('#obs-note'), 16, muted)); cy += 20; }
    return { name: 'comparison', csv, svg: frame(title, body.join(''), cy - 6,
      t('Mesures distinctes de Melbourne/KPMG, Eurostat et Microsoft. Ne pas additionner.', 'Different measures by Melbourne/KPMG, Eurostat and Microsoft. Do not combine.'), page + '#sources') };
  }

  // Figures 2 à 4 : chaque panneau est redessiné à partir des valeurs écrites dans la page.
  const gray = '#b4aea4', track = '#eae3d6', blue = '#3f72a8', past = '#a79f93';
  const dot = (x, y, color, r = 7) => '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + color + '" stroke="' + paper + '" stroke-width="2.5"/>';
  const PAINT = {
    // une barre par ligne, le libellé au-dessus
    bars(panel, x, y, w) {
      const body = [], rows = [];
      for (const row of all('.hb-row', panel)) {
        const key = row.classList.contains('is-key'), pct = parseFloat(one('i', row).style.width);
        body.push(label(x, y + 18, read('.hb-label', row), 18, ink, key), label(x + w, y + 41, read('.hb-value', row), 18, ink, true, 'end'),
          rect(x, y + 27, w - 70, 17, track), rect(x, y + 27, (w - 70) * pct / 100, 17, key ? brick : gray));
        rows.push([read('.hb-label', row), read('.hb-value', row), decimal(pct)]);
        y += 64;
      }
      return { body, rows, bottom: y };
    },
    // 2019 et 2024 sur la même ligne
    pairs(panel, x, y, w) {
      const body = [dot(x + 7, y + 4, past), label(x + 22, y + 10, '2019', 17), dot(x + 87, y + 4, brick), label(x + 102, y + 10, '2024', 17)], rows = [];
      y += 30;
      for (const row of all('.db-row', panel)) {
        const key = row.classList.contains('is-key'), at = pct => x + (w - 110) * pct / 100;
        const [before, after] = ['.is-past', '.is-b'].map(name => { const el = one(name, row); return el && parseFloat(el.style.left); });
        const names = wrap(read('.db-label', row), w, 18, key);
        body.push(...names.map((text, i) => label(x, y + 18 + 22 * i, text, 18, ink, key)));
        y += 22 * (names.length - 1);
        body.push(
          line(x, y + 38, x + w - 110, y + 38),
          label(x + w, y + 44, read('.db-value', row), 18, ink, true, 'end'));
        if (before != null) { body.push(line(at(before), y + 38, at(after), y + 38, brick, 3), dot(at(before), y + 38, past)); rows.push([read('.db-label', row) + ', 2019', percent(before), decimal(before)]); }
        body.push(dot(at(after), y + 38, brick));
        rows.push([read('.db-label', row) + ', 2024', percent(after), decimal(after)]);
        y += 74;
      }
      return { body, rows, bottom: y };
    },
    // colonnes sous la ligne de zéro (recul) ou au-dessus (part)
    columns(panel, x, y, w) {
      const chart = one('.cg', panel), down = chart.classList.contains('is-down'), body = [], rows = [];
      const cols = all('.cg-col', chart), step = w / cols.length, unit = 6, zero = down ? y + 46 : y + 28 * unit + 26;
      cols.forEach((col, i) => {
        const key = col.classList.contains('is-key'), v = parseFloat(col.style.getPropertyValue('--v')), cx = x + step * (i + .5);
        const names = wrap(read('.cg-label', col), step - 14, 16, key), value = read('b', col);
        body.push(rect(cx - 21, down ? zero : zero - v * unit, 42, v * unit, key ? brick : gray),
          label(cx, down ? zero + v * unit + 24 : zero - v * unit - 9, value, 18, ink, true, 'middle'),
          ...names.map((text, n) => label(cx, down ? zero - 12 - 20 * (names.length - 1 - n) : zero + 24 + 20 * n, text, 16, ink, key, 'middle')));
        rows.push([read('.cg-label', col), value, value.startsWith('<') ? '' : decimal(down ? -v : v)]);
      });
      body.push(line(x, zero, x + w, zero, ink, 1.5));
      return { body, rows, bottom: y + 28 * unit + 80 };
    },
    // courbes : mêmes positions, en pourcentages, que dans la page
    lines(panel, x, y, w) {
      const plot = one('.obs-line-plot', panel), body = [], rows = [], colors = { 'is-eu': brick, 'is-fr': blue };
      const left = x + 58, width = w - 58 - 84, top = y + 30, height = 270;
      const px = value => left + width * parseFloat(value) / 100, py = value => top + height * parseFloat(value) / 100;
      const series = {};
      for (const point of all('.obs-line-pt', plot)) {
        const [name, year, value] = point.dataset.tip.split(' · '), kind = point.classList[1];
        (series[kind] ||= { name, points: [] }).points.push([px(point.style.left), py(point.style.top)]);
        rows.push([name + ', ' + year, value, value.replace(/[^\d.,]/g, '')]);
      }
      let lx = x + 7;
      for (const [kind, { name }] of Object.entries(series)) { body.push(dot(lx, y + 4, colors[kind]), label(lx + 15, y + 10, name, 17)); lx += 45 + measure(name, 17); }
      for (const tick of all('.obs-cap-y', plot)) body.push(line(left, py(tick.style.top), px(100), py(tick.style.top)), label(left - 12, py(tick.style.top) + 6, read('b', tick), 16, muted, false, 'end'));
      for (const tick of all('.obs-cap-x', plot)) body.push(label(px(tick.style.left), top + height + 26, tick.textContent.trim(), 16, muted, false, 'middle'));
      for (const [kind, { points }] of Object.entries(series)) {
        points.slice(1).forEach((to, i) => body.push(line(...points[i], ...to, colors[kind], 2.5)));
        points.forEach(at => body.push(dot(...at, colors[kind])));
      }
      for (const el of all('.obs-line-start', plot)) body.push(label(px(el.style.left), py(el.style.top) + (el.classList.contains('is-under') ? 28 : -16), el.textContent, 16, ink, true, 'middle'));
      for (const el of all('.obs-line-end', plot)) body.push(label(px(100) + 14, py(el.style.top) + 6, el.textContent, 18, ink, true));
      return { body, rows, bottom: top + height + 44 };
    }
  };
  function figure(section) {
    // espaces insécables gardées ; un <br> du titre reste une coupure de ligne
    const plain = text => text.trim().replace(/[ \n\t]+/g, ' ');
    const title = Array.from(one('h2', section).childNodes, node => plain(node.textContent)).filter(Boolean).flatMap(text => wrap(text, 1180, 30, true));
    const panels = all('.fig-panel,.ld-col', section), gap = 50, w = (1180 - gap * (panels.length - 1)) / panels.length;
    const csv = [[t('Graphique', 'Chart'), t('Indicateur', 'Indicator'), t('Valeur', 'Value'), '%', t('Ce qui est mesuré', 'What is measured'), 'Source', 'URL']];
    const url = page + '#' + section.id, top = 146 + 38 * (title.length - 1), body = [];
    const subs = panels.map(panel => wrap(read('.fig-sub,.ld-sub', panel), w, 16));
    const start = top + 18 + 21 * Math.max(...subs.map(lines => lines.length)) + 22;
    let bottom = 0;
    panels.forEach((panel, i) => {
      const x = 50 + i * (w + gap), name = read('h3', panel).replace(/\s*↗$/, '');
      body.push(label(x, top, name, 21, ink, true), ...subs[i].map((text, n) => label(x, top + 26 + 21 * n, text, 16, muted)));
      const kind = one('.obs-line-plot', panel) ? 'lines' : one('.cg', panel) ? 'columns' : one('.db', panel) ? 'pairs' : 'bars';
      const drawn = PAINT[kind](panel, x, start, w);
      const note = one('.fig-note', panel);
      const notes = note ? wrap(plain(note.textContent), w, 16) : [];
      body.push(...drawn.body, ...notes.map((text, n) => label(x, drawn.bottom + 20 + 22 * n, text, 16, muted)));
      bottom = Math.max(bottom, drawn.bottom + 22 * notes.length);
      for (const row of drawn.rows) csv.push([name, ...row, read('.fig-sub,.ld-sub', panel), panel.dataset.source, url]);
    });
    return { name: section.id, csv, svg: frame(title, body.join(''), bottom + 8, section.dataset.source, url) };
  }

  // La ligne « Télécharger » d’une figure. « items » : ce qu’on peut y prendre, avec un nom s’il y a plusieurs choix.
  function tools(...items) {
    const controls = document.createElement('div');
    controls.className = 'obs-file-tools';
    const status = document.createElement('span');
    status.setAttribute('role', 'status');
    items.forEach(({ build, name }, position) => {
      const group = document.createElement('span');
      const intro = document.createElement('span');
      intro.textContent = [position ? '' : t('Télécharger', 'Download'), name].filter(Boolean).join(' ');
      group.append(intro);
      for (const format of ['png', 'svg', 'csv']) {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = format.toUpperCase();
        if (name) button.setAttribute('aria-label', t('Télécharger ', 'Download ') + name + ' (' + format.toUpperCase() + ')');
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
        group.append(button);
      }
      controls.append(group);
    });
    controls.append(status);
    return controls;
  }
  const trend = one('#tendance .fig-data');
  if (trend) trend.after(tools({ build: horizon }));
  // Métriques macroéconomiques : à droite de la ligne « Voir le détail », donc placé avant elle dans la page
  const beside = (section, ...items) => {
    const controls = tools(...items);
    controls.classList.add('is-beside');
    one('.fig-data', section).before(controls);
  };
  const map = one('#carte');
  if (map) beside(map, { build: world, name: t('la carte', 'the map') }, { build: country, name: t('le pays choisi', 'the selected country') });
  for (const section of all('.fig[data-source]')) beside(section, { build: () => figure(section) });
})();
