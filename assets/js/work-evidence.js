// The localised, static HTML is the record of each study. Filters and CSV read that same content.
(() => {
  'use strict';
  const form = document.getElementById('evidence-filters');
  if (!form) return;
  const lang = document.documentElement.lang;
  const t = (fr, en) => lang === 'en' ? en : fr;
  const normalise = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const selectors = Array.from(form.querySelectorAll('select'));
  const search = form.querySelector('input[type="search"]');
  const more = form.querySelector('.evidence-more');
  const output = document.getElementById('evidence-count');
  const download = document.getElementById('evidence-export');
  const empty = document.getElementById('evidence-empty');
  const records = Array.from(document.querySelectorAll('.evidence-study'), el => {
    const fields = {};
    for (const field of el.querySelectorAll('[data-field]')) {
      fields[field.dataset.field] = new Map(Array.from(field.querySelectorAll('[data-code]'),
        choice => [choice.dataset.code, choice.textContent]));
    }
    return { el, fields, text: normalise(el.textContent + ' ' + el.querySelector('.evidence-source').href) };
  });
  const params = new URLSearchParams(location.search);
  for (const select of selectors) {
    const options = new Map();
    for (const record of records) {
      for (const [value, label] of record.fields[select.name]) options.set(value, label);
    }
    for (const [value, label] of [...options].sort((a, b) => a[1].localeCompare(b[1], lang))) {
      select.add(new Option(label, value));
    }
    if (options.has(params.get(select.name))) {
      select.value = params.get(select.name);
      if (more.contains(select)) more.open = true;
    }
  }

  function applyFilters() {
    const terms = normalise(search.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const { el, fields, text } of records) {
      el.hidden = !terms.every(term => text.includes(term)) ||
        selectors.some(select => select.value && !fields[select.name].has(select.value));
      if (!el.hidden) count++;
    }
    empty.hidden = count > 0;
    download.disabled = !count;
    output.textContent = t(count + ' sur ' + records.length + ' études',
      count + ' of ' + records.length + ' studies');

    // Keep filters shareable across languages. Never put free-text input in URLs or analytics.
    const url = new URL(location.href);
    const filters = new URLSearchParams();
    for (const { name, value } of selectors) {
      if (value) filters.set(name, value);
      url.searchParams.delete(name);
    }
    filters.forEach((value, key) => url.searchParams.set(key, value));
    if (url.href !== location.href && location.protocol !== 'file:') {
      history.replaceState(history.state, '', url);
    }
    document.querySelectorAll('.system-language-switch, .system-footer-legal a[hreflang], #site-language-suggestion a[hreflang]').forEach(link => {
      const other = new URL(link.href);
      other.search = filters.toString();
      link.href = other.href;
    });
  }

  form.addEventListener('submit', event => { event.preventDefault(); applyFilters(); });
  form.addEventListener('reset', () => queueMicrotask(applyFilters));
  form.addEventListener('input', applyFilters);
  form.hidden = false;
  applyFilters();
  // Site navigation and the language suggestion may initialise after this script.
  window.addEventListener('pageshow', applyFilters);

  download.addEventListener('click', () => {
    const selection = records.filter(record => !record.el.hidden);
    if (!selection.length) return;
    const table = [[
      t('Auteurs', 'Authors'), t('Année', 'Year'), t('Publication', 'Publication'), 'URL',
      ...selectors.map(select => select.labels[0].querySelector('span').textContent),
      t('Situation', 'Workplace example'), t('Résultat', 'Finding'), t('Limite', 'Limitation'),
      ...Array.from(selection[0].el.querySelectorAll('.evidence-example dt'),
        el => t('Hypothèse · ', 'Hypothesis · ') + el.textContent),
      t('Fiche', 'Record')
    ]];
    for (const { el, fields } of selection) {
      const text = selector => el.querySelector(selector).textContent.trim();
      table.push([text('[data-credit]'), text('time'), text('cite'), el.querySelector('.evidence-source').href,
        ...selectors.map(({ name }) => [...fields[name].values()].join(' | ')),
        text('h3'), text('[data-result]'), text('.evidence-limit span'),
        ...Array.from(el.querySelectorAll('.evidence-example dd'), dd => dd.textContent),
        document.querySelector('link[rel="canonical"]').href + '#' + el.id]);
    }
    const quote = value => '"' + value.replaceAll('"', '""') + '"';
    const csv = table.map(row => row.map(quote).join(t(';', ','))).join('\r\n');
    const blob = new Blob(['\ufeff', csv], { type: 'text/csv;charset=utf-8' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'IA-travail-evidence-' + lang + '.csv';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  });
})();
