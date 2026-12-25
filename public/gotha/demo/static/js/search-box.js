// The search box: the hint follows the kind of search, and Enter starts it.
(() => {
  const box = document.querySelector(".ask");
  const words = box.querySelector("textarea");
  box.querySelectorAll("input[name=mode]").forEach(choice => choice.addEventListener("change", () => {
    words.placeholder = choice.dataset.hint;
    // A list from Wikidata is asked for by its details alone.
    if (choice.value === "wikidata") box.querySelector(".ask-details").open = true;
    else words.focus();
  }));
  words.addEventListener("keydown", event => {
    // Enter searches, Shift+Enter starts a new line; pasted text keeps its lines.
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      box.requestSubmit();
    }
  });
})();
