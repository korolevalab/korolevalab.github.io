// Boxes over the page: a button names the one it opens; Cancel, Esc or a click beside it closes it.
(() => {
  document.querySelectorAll("[data-dialog]").forEach(button => button.addEventListener("click", () => {
    document.getElementById(button.dataset.dialog).showModal();
  }));
  document.querySelectorAll("dialog.dialog").forEach(dialog => dialog.addEventListener("click", event => {
    if (event.target === dialog || event.target.closest("[data-close]")) dialog.close();
  }));
})();
