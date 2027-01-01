// The first page of a record: the questions to ask can be copied, and the lists of accounts close
// with a click elsewhere or Escape.
(() => {
  for (const button of document.querySelectorAll("[data-copy]")) {
    const words = button.textContent;
    button.addEventListener("click", async () => {
      const lines = [...document.querySelectorAll(`${button.dataset.copy} li`)];
      const text = lines.map((line, at) => `${at + 1}. ${line.textContent.trim()}`).join("\n");
      const done = await navigator.clipboard.writeText(text).then(() => true, () => false);
      button.textContent = done ? "Copied" : "Select the text to copy it";
      setTimeout(() => { button.textContent = words; }, 2500);
    });
  }
  const lists = [...document.querySelectorAll(".contact-more")];
  document.addEventListener("click", event => {
    for (const list of lists) if (!list.contains(event.target)) list.open = false;
  });
  document.addEventListener("keydown", event => {
    const open = event.key === "Escape" && lists.find(list => list.open);
    if (!open) return;
    open.open = false;
    open.querySelector("summary").focus();
  });
})();
