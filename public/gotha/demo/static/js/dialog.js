// Boxes over the page: a button names the one it opens; Cancel, Esc or a click beside it closes it.
// One that was refused opens again by itself (data-open), with what was typed in it.
(() => {
  // A refused form answers at an address that only takes forms; loading it again would fail.
  const address = document.querySelector("[data-address]")?.dataset.address;
  if (address) history.replaceState(null, "", address);
  document.querySelectorAll("[data-dialog]").forEach(button => button.addEventListener("click", () => {
    document.getElementById(button.dataset.dialog).showModal();
  }));
  document.querySelectorAll("dialog.dialog").forEach(dialog => dialog.addEventListener("click", event => {
    if (event.target === dialog || event.target.closest("[data-close]")) dialog.close();
  }));
  document.querySelector("dialog[data-open]")?.showModal();
})();
