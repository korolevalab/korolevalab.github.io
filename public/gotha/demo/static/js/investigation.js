// The findings of an investigation: the button says how many are ticked. The page is replaced when
// the investigation ends, so the events are caught on the document.
(() => {
  const ticks = () => [...document.querySelectorAll("input[name=take]")];
  function count() {
    const chosen = ticks().filter(tick => tick.checked).length;
    const save = document.querySelector("[data-take-save]");
    if (!save) return;
    save.disabled = !chosen;
    save.querySelector("[data-take-count]").textContent = chosen;
  }
  document.addEventListener("change", event => { if (event.target.name === "take") count(); });
  document.addEventListener("click", event => {
    const all = event.target.closest("[data-take-all]");
    if (!all) return;
    for (const tick of ticks()) tick.checked = Boolean(all.dataset.takeAll);
    count();
  });
  // A browser keeps the ticks of a page that is opened again.
  window.addEventListener("pageshow", count);
})();
