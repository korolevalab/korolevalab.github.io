// Records and other tables: the search and the filters keep the address short, the order applies
// as soon as it changes, and a click anywhere on a row opens it.
(() => {
  const form = document.getElementById("browse");
  if (form) {
    // Leave empty fields out of the address, so a shared link names only the filters in force.
    form.addEventListener("submit", event => {
      event.preventDefault();
      const params = new URLSearchParams();
      for (const [name, value] of new FormData(form)) {
        if (String(value).trim() !== "") params.append(name, String(value).trim());
      }
      const query = params.toString();
      window.location.assign(form.getAttribute("action") + (query ? `?${query}` : ""));
    });
    document.querySelector("[data-autosubmit]")?.addEventListener("change", () => form.requestSubmit());
    // The filters lie over the results: a click beside them or Esc puts them away.
    const filters = form.querySelector(".filters");
    document.addEventListener("click", event => {
      if (!filters.contains(event.target)) filters.open = false;
    });
    filters.addEventListener("keydown", event => {
      if (event.key !== "Escape") return;
      filters.open = false;
      filters.querySelector("summary").focus();
    });
  }

  document.querySelectorAll("tr[data-href]").forEach(row => {
    row.addEventListener("click", event => {
      // Links inside the row keep their own target; a selection is not a click.
      if (event.target.closest("a, button, input, select, label")) return;
      if (String(window.getSelection())) return;
      const link = row.querySelector("a.row-link");
      if (event.metaKey || event.ctrlKey) window.open(link.href, "_blank", "noopener");
      else link.click();
    });
  });
})();
