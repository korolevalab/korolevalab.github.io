// A form that starts something is sent once, also when somebody clicks twice.
(() => {
  const buttons = form => form.querySelectorAll("button[type=submit]");
  document.addEventListener("submit", event => {
    if (event.defaultPrevented || !event.target.matches("form[data-once]")) return;
    if (event.target.dataset.sent) return event.preventDefault();
    event.target.dataset.sent = "yes";
    // A button that is disabled at once would not be sent along.
    setTimeout(() => { for (const button of buttons(event.target)) button.disabled = true; });
  });
  // The browser shows the page as it was when somebody goes back to it.
  window.addEventListener("pageshow", () => {
    for (const form of document.querySelectorAll("form[data-once]")) {
      delete form.dataset.sent;
      for (const button of buttons(form)) button.disabled = false;
    }
  });
})();
