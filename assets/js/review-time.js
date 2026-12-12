// Compare equal volumes of work. Times are integers in hundredths of a minute.
// No input is stored, sent to a server, or included in the shareable URL.
(() => {
  const panel = document.querySelector("[data-review-time]");
  if (!panel) return;
  const en = document.documentElement.lang.startsWith("en");
  const tr = (fr, eng) => en ? eng : fr;
  const fmt = new Intl.NumberFormat(en ? "en-GB" : "fr-FR", { maximumFractionDigits: 2 });
  const num = n => fmt.format(n);
  const time = value => num(value / 100) + "\u00a0min";
  const get = name => panel.querySelector("[data-" + name + "]");
  const fields = [...panel.querySelectorAll("input")];
  const initial = fields.map(input => input.defaultValue);
  const counts = new Set([0, 3]);
  const calculate = () => {
    const values = fields.map((field, index) => {
      const raw = field.value.trim().replace(",", ".");
      const count = counts.has(index);
      const n = Number(raw);
      const valid = (count ? /^\d+$/ : /^\d+(?:\.\d{1,2})?$/).test(raw)
        && n >= (index === 0 ? 1 : 0) && n <= 1000000;
      field.setAttribute("aria-invalid", String(!valid));
      return valid ? (count ? n : Math.round(100 * n)) : null;
    });
    const [volume, before, review, revised, extra] = values;
    let message = "";
    if (values.includes(null)) {
      message = tr("Entrez un volume entier positif et un nombre entier de reprises. Utilisez des durées positives ou nulles, avec deux décimales au plus. Maximum par champ\u00a0: 1\u00a0000\u00a0000.",
        "Enter a positive whole number of tasks and a whole number of revisions. Use non-negative times with up to two decimal places. Each value may be at most 1,000,000.");
    } else if (revised > volume) {
      fields[3].setAttribute("aria-invalid", "true");
      message = tr("Le nombre de dossiers à reprendre dépasse le nombre de dossiers traités.",
        "The number of tasks needing corrections exceeds the total number of tasks.");
    }
    get("error").textContent = message;
    get("error").hidden = !message;
    get("results").hidden = !!message;
    get("export").disabled = !!message;
    if (message) return null;
    const original = before * volume;
    const first = review * volume;
    const rework = revised * extra;
    const total = first + rework;
    const delta = total - original;
    const peak = Math.max(original, total, 1);
    const change = delta === 0 ? tr("Temps identique", "Same total time")
      : time(Math.abs(delta)) + (delta > 0 ? tr(" en plus", " longer") : tr(" de moins", " saved"));
    get("change").textContent = change;
    get("without").textContent = time(original);
    get("with").textContent = time(total);
    get("detail").textContent = time(first) + tr(" avec relecture", " with review")
      + " + " + time(rework) + tr(" de correction", " for corrections");
    [original, first, rework].forEach((value, i) => {
      get("bar-" + i).style.width = (100 * value / peak) + "%";
    });
    // Count all tasks needing one or more additional passes once, with the
    // average total extra time for such tasks. Do not double-count review.
    const available = original - first;
    let threshold;
    if (available < 0) {
      threshold = tr("Même sans correction, la première passe avec l’IA prend plus de temps.",
        "Even without corrections the first pass with AI takes longer.");
    } else if (extra === 0) {
      threshold = tr("Les corrections ne prennent aucun temps supplémentaire dans ce scénario.",
        "Corrections add no time in this scenario.");
    } else if (available > extra * volume) {
      threshold = tr("Même si tous les dossiers sont repris, l’équipe gagne du temps.",
        "The team saves time even if every task needs corrections.");
    } else {
      const last = Math.floor(available / extra);
      if (available % extra === 0) {
        const rate = 100 * last / volume;
        const percent = (rate > 0 && rate < 0.01) ? tr("< 0,01", "< 0.01")
          : (rate < 100 && rate > 99.99) ? tr("> 99,99", "> 99.99") : num(rate);
        threshold = tr("Temps identique si " + num(last) + " sur " + num(volume) + " nécessitent une correction (" + percent + "\u00a0%).",
          "The times are equal when " + num(last) + " of " + num(volume) + " need corrections (" + percent + "%).");
      } else {
        threshold = tr("L’équipe gagne du temps jusqu’à " + num(last) + (last > 1 ? " dossiers repris." : " dossier repris."),
          "The team saves time if at most " + num(last) + (last === 1 ? " task needs corrections." : " tasks need corrections."));
      }
      if (last < volume) threshold += tr(" Le surcroît de temps commence à " + num(last + 1) + (last ? " dossiers repris." : " dossier repris."),
        " From " + num(last + 1) + (last ? " revisions" : " revision") + " onwards, the work takes longer.");
    }
    get("threshold").textContent = threshold;
    return { volume, before, review, revised, extra, original, first, rework, total, delta, threshold };
  };

  fields.forEach(input => input.addEventListener("input", calculate));
  get("reset").addEventListener("click", () => {
    fields.forEach((field, index) => { field.value = initial[index]; });
    calculate();
  });
  get("export").addEventListener("click", () => {
    const v = calculate();
    if (!v) return;
    const rows = [
      [tr("Mesure", "Measure"), tr("Valeur", "Value")],
      [tr("Dossiers comparables", "Comparable tasks"), v.volume],
      [tr("Sans IA par dossier (min)", "Without AI per task (min)"), v.before / 100],
      [tr("Avec IA et relecture par dossier (min)", "With AI and review per task (min)"), v.review / 100],
      [tr("Dossiers repris", "Tasks needing corrections"), v.revised],
      [tr("Correction par dossier repris (min)", "Correction per revised task (min)"), v.extra / 100],
      [tr("Total sans IA (min)", "Total without AI (min)"), v.original / 100],
      [tr("Avec IA avant corrections (min)", "With AI before corrections (min)"), v.first / 100],
      [tr("Temps de correction (min)", "Correction time (min)"), v.rework / 100],
      [tr("Total avec IA (min)", "Total with AI (min)"), v.total / 100],
      [tr("Écart avec IA moins sans IA (min)", "Difference with minus without AI (min)"), v.delta / 100],
      [tr("Seuil", "Threshold"), v.threshold],
      [tr("Portée", "Scope"), tr("Simulation à volume constant. La durée ne mesure pas à elle seule la charge de travail.",
        "Fixed-volume scenario. Time alone does not measure workload.")],
      ["Source", document.querySelector('link[rel="canonical"]').href + "#" + panel.id]
    ];
    const quote = x => typeof x === "number" ? String(x).replace(".", en ? "." : ",")
      : '"' + x.replace(/"/g, '""') + '"';
    const csv = rows.map(r => r.map(quote).join(en ? "," : ";")).join("\r\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(["\ufeff", csv, "\r\n"], { type: "text/csv;charset=utf-8" }));
    a.download = tr("temps-avec-et-sans-ia.csv", "time-with-and-without-ai.csv");
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  });
  calculate();
  get("interactive").hidden = false;
})();
