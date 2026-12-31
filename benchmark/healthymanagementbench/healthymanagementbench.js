// Tous les résultats sont dans le HTML. Ce script ajuste la phrase de contexte et affiche le détail au survol,
// comme sur les pages OccupationalHealthBench.
(() => {
  const report = document.querySelector('.bmt-results');
  if (!report) return;
  let activeTip = null;
  let frame = 0;

  // La phrase de contexte occupe toute la largeur de la figure dès qu'elle tient sur une ligne lisible.
  const contextes = [...report.querySelectorAll('.bmt-contexte')];
  const mesure = document.createElement('canvas').getContext('2d');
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

  function closeTip() {
    if (activeTip) activeTip.hidden = true;
    activeTip = null;
  }
  function showTip(target, x, y) {
    closeTip();
    const details = target.dataset.bmtHeat || document.getElementById(target.dataset.model)?.dataset.description;
    const tip = target.closest('.bmt-figure')?.querySelector('.bmt-inspect');
    if (!details || !tip) return;
    tip.textContent = details;
    tip.hidden = false;
    activeTip = tip;
    const box = tip.getBoundingClientRect();
    const left = Math.max(8, Math.min(innerWidth - box.width - 8, x - box.width / 2));
    const top = y > box.height + 18 ? y - box.height - 12 : Math.min(innerHeight - box.height - 8, y + 18);
    tip.style.left = left + 'px';
    tip.style.top = Math.max(8, top) + 'px';
  }

  const selector = '[data-model], [data-bmt-heat]';
  // Le détail s'affiche dans l'encart de la page : retirer l'infobulle native, qui ferait doublon.
  report.querySelectorAll('[data-bmt-heat][title]').forEach(cell => cell.removeAttribute('title'));
  report.addEventListener('pointermove', event => {
    if (event.pointerType === 'touch') return;
    const target = event.target.closest(selector);
    if (target) showTip(target, event.clientX, event.clientY);
    else closeTip();
  });
  report.addEventListener('pointerleave', closeTip);
  report.addEventListener('focusin', event => {
    const target = event.target.closest(selector);
    if (!target) return;
    const box = target.getBoundingClientRect();
    showTip(target, box.left + box.width / 2, box.top);
  });
  report.addEventListener('focusout', closeTip);
  document.addEventListener('click', event => {
    const target = event.target.closest?.(selector);
    if (target && report.contains(target)) {
      const box = target.getBoundingClientRect();
      showTip(target, event.clientX || box.left + box.width / 2, event.clientY || box.top);
    } else closeTip();
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeTip(); });
  window.addEventListener('scroll', closeTip, { passive: true });
})();
