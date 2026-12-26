// Prompts remain selectable and answer keys use native <details> if JS is unavailable.
(() => {
  const en = document.documentElement.lang === "en";
  for (const button of document.querySelectorAll(".wb-controls button")) {
    const prompt = document.getElementById(button.dataset.prompt);
    const status = button.nextElementSibling;
    if (!prompt || !status) continue;
    button.hidden = false;
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(prompt.textContent.trim());
        status.textContent = en ? "Copied" : "Copié";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(prompt);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        status.textContent = en ? "Text selected. Use Copy." : "Texte sélectionné. Utilisez Copier.";
      }
    });
  }
})();
