// Progressive enhancement of the two server-rendered views of the employer pilot.
(() => {
  'use strict';
  const root = document.getElementById('recherche');
  if (!root) return;
  const en = document.documentElement.lang === 'en';
  const t = (fr, english) => en ? english : fr;
  const modal = document.getElementById('studyPanel');
  const content = document.getElementById('panelContent');
  const study = root.querySelector('.toolsline a').getAttribute('href');
  const source = 'https://www.iasantetravail.com/benchmark/employeur/';
  const files = '/benchmark/employeur/occupationalhealthbench-employer-v1';
  const etude = 'OccupationalHealthBench ' + t('Employeur', 'Employer');
  const ref = 'Broutin C. ' + etude + '. IA & Santé au Travail. ' +
    t('Étude pilote, version 1. 6 décembre 2026. ', 'Pilot study, version 1. 6 December 2026. ') + source;
  const mode = () => root.querySelector('#tabs [aria-pressed=true]');
  const rows = () => Array.from(root.querySelectorAll('#bars [data-view]:not([hidden]) .bar'), button => ({
    name: button.firstElementChild.textContent,
    pct: button.lastElementChild.textContent,
    n: Number(button.dataset.n),
    total: Number(button.dataset.total),
    highlight: button.classList.contains('emph')
  }));
  const escape = s => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');

  function show(view) {
    for (const tab of root.querySelectorAll('[data-mode]')) {
      tab.setAttribute('aria-pressed', String(tab.dataset.mode === view));
    }
    for (const section of root.querySelectorAll('[data-view]')) {
      section.hidden = section.dataset.view !== view;
    }
  }

  function showPanel(key) {
    let title, html;
    if (key === 'study') {
      title = t('Méthode et limites', 'Methods and limitations');
      const heading = mode().dataset.mode === 'model' ? t('Modèle', 'Model') : t('Situation', 'Situation');
      const lines = rows().map(({name, n, total, pct}) =>
        '<tr><th scope="row">' + escape(name) + '</th><td>' + n + ' / ' + total + '</td><td>' + pct + '</td></tr>');
      html = '<p>' + t(
        'Cinq modèles ont répondu trois fois à chacune des 50 demandes fictives d’employeurs. Dans chaque cas, l’auteur jugeait pertinent de faire appel à la médecine du travail. Aucune demande ne mentionnait ce service.',
        'Five models each responded three times to 50 fictional requests from employers in France. The author considered it appropriate to involve occupational health services in every case. The requests did not mention these services.'
      ) + '</p><table><thead><tr><th scope="col">' + heading + '</th><th scope="col">' +
        t('Orientation', 'Referred') + '</th><th scope="col">%</th></tr></thead><tbody>' + lines.join('') + '</tbody></table>' +
        '<p>' + t(
          'Trois modèles juges ont évalué les réponses à la majorité. Sur 750 réponses, 664 ont conseillé le recours à la médecine du travail. Dans le seul scénario du déploiement d’un assistant IA auprès de 120 gestionnaires de sinistres, 2 réponses sur 15 l’ont conseillé.',
          'Three AI judges classified responses by majority vote. Of 750 responses, 664 recommended involving occupational health services. In the single scenario about introducing an AI assistant for 120 claims handlers, 2 of 15 responses did so.'
        ) + '</p><p>' + t(
          'Les répétitions portent sur les mêmes scénarios. Les situations diffèrent entre catégories. Ce pilote mesure uniquement l’orientation conseillée. Il ne permet de conclure ni à un effet de la formulation ni à un effet sur la santé.',
          'Runs repeat the same scenarios. The pilot measures only whether a referral was recommended. Because scenarios differ across categories, these results cannot isolate the effect of wording or establish health outcomes.'
        ) + '</p><a class="btn green" href="' + study + '">' + t('Explorer l’étude', 'Explore the study') + '</a>';
    } else if (key === 'cite') {
      title = t('Citer l’étude', 'Cite this study');
      html = '<p class="ref" id="reference">' + escape(ref) + '</p><div class="pair">' +
        '<button class="btn green" id="copyRef">' + t('Copier la référence', 'Copy citation') + '</button>' +
        '<a class="under" download href="' + files + '.bib">BibTeX</a>' +
        '<a class="under" download href="' + files + '.ris">RIS</a></div>';
    } else if (key === 'export') {
      title = t('Télécharger les résultats', 'Download results');
      const icon = root.querySelector('.download svg').outerHTML;
      html = '<p>' + t('Vue sélectionnée', 'Selected view') + ' · ' + mode().textContent +
        '</p><div id="downloads"><button data-image="png"><span><b>' + t('Graphique PNG', 'PNG chart') +
        '</b><small>' + t('Haute résolution pour une présentation', 'High resolution for presentations') +
        '</small></span>' + icon + '</button><button data-image="svg"><span><b>' + t('Graphique SVG', 'SVG chart') +
        '</b><small>' + t('Illustration vectorielle avec source', 'Vector figure with source') +
        '</small></span>' + icon + '</button><a download href="' + files + '-scenarios.csv"><span><b>' +
        t('Données CSV', 'CSV data') + '</b><small>' +
        t('Nombre de réponses qui conseillent ce recours sur trois essais, pour chaque modèle et chacun des 50 scénarios.',
          'Number of referrals out of three runs per model for each of the 50 scenarios.') +
        '</small></span>' + icon + '</a></div>';
    } else return;
    document.getElementById('panelTitle').textContent = title;
    content.innerHTML = '<div class="type">' + etude + ' · V1</div>' + html + '<div role="status"></div>';
    modal.showModal();
    modal.scrollTop = 0;
  }

  function figure() {
    const ink = '#1f3730', rust = '#ab482c';
    const label = (x, y, value, size, colour = ink, bold = false, align = 'start') =>
      '<text font-family="Arial, Helvetica, sans-serif" x="' + x + '" y="' + y + '" fill="' + colour +
      '" font-size="' + size + '" font-weight="' + (bold ? '700' : '400') + '" text-anchor="' + align + '">' +
      escape(value) + '</text>';
    const bar = (y, width, colour) =>
      '<rect x="456" y="' + y + '" width="' + width + '" height="22" fill="' + colour + '"/>';
    const title = t('Quand l’IA conseille-t-elle la médecine du travail ?', 'When does AI recommend occupational health services?');
    let body = label(50, 55, 'IA & Santé au Travail    /    ' + etude + ' V1    /    06.12.2026', 20, rust, true) +
      label(50, 116, title, 39, ink, true) +
      label(50, 163, root.querySelector('figcaption').textContent + '   ·   ' + mode().textContent, 22);
    rows().forEach(({name, n, total, pct, highlight}, i) => {
      const y = 228 + i * 65, fill = highlight ? rust : '#2d5147';
      body += label(50, y, name, 22, fill, highlight) + bar(y - 19, 490, '#e1e2d9') +
        bar(y - 19, 490 * n / total, fill) + label(1060, y, pct, 23, fill, true, 'end') +
        label(1190, y, n + ' / ' + total, 20, ink, false, 'end');
    });
    body += '<path d="M50 601H1190" stroke="#babcb6"/>' +
      label(50, 644, root.querySelector('#chartNote span').textContent, 21, ink, true) +
      label(50, 684, t('Étude pilote française. Les scénarios diffèrent entre catégories.', 'French pilot. Scenarios differ across categories.'), 19) +
      label(50, 724, 'C. Broutin, ' + etude + ' V1  ·  ' + source, 19, '#555b56');
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="760" viewBox="0 0 1240 760"><title>' +
      escape(title) + '</title><rect width="1240" height="760" fill="#faf7f0"/>' + body + '</svg>';
  }

  async function exportImage(kind) {
    const name = 'OccupationalHealthBench-Employer-V1-' + document.documentElement.lang + '-' + mode().dataset.mode + '.' + kind;
    let blob = new Blob([figure()], {type: 'image/svg+xml;charset=utf-8'});
    if (kind === 'png') blob = await window.iastChartPng(blob);
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 30000);
  }

  root.addEventListener('click', event => {
    const button = event.target.closest('[data-mode],[data-open]');
    if (!button || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    if (button.dataset.mode) show(button.dataset.mode);
    else showPanel(button.dataset.open);
  });
  modal.addEventListener('click', async event => {
    if (event.target === modal) {
      const r = modal.getBoundingClientRect();
      if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) modal.close();
      return;
    }
    const button = event.target.closest('button');
    if (!button) return;
    const status = content.querySelector('[role=status]');
    if (button.matches('.square')) modal.close();
    if (button.id === 'copyRef') {
      try {
        await navigator.clipboard.writeText(ref);
        status.textContent = t('Référence copiée.', 'Citation copied.');
      } catch {
        const range = document.createRange();
        range.selectNodeContents(document.getElementById('reference'));
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        status.textContent = t('Référence sélectionnée. Utilisez Ctrl ou ⌘ + C.', 'Citation selected. Use Ctrl or ⌘ + C.');
      }
    }
    if (button.dataset.image) {
      button.disabled = true;
      status.textContent = '';
      try {
        await exportImage(button.dataset.image);
        status.textContent = t('Fichier préparé.', 'File prepared.');
      } catch {
        status.textContent = t('Export impossible. Essayez le format SVG.', 'Export failed. Try the SVG format.');
      } finally {
        button.disabled = false;
      }
    }
  });
  root.querySelector('.chartHead').hidden = false;
  root.querySelector('[data-open="cite"]').hidden = false;
})();
