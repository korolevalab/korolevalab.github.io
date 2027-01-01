// A record's page: the buttons that ask for research open one box, with their goal ticked.
(() => {
  const goals = [...document.querySelectorAll("#research input[name=goal]")];
  document.querySelectorAll("[data-research]").forEach(button => button.addEventListener("click", () => {
    for (const goal of goals) goal.checked = goal.value === button.dataset.research;
  }));

  // The menus and the lists of accounts close with a click elsewhere or Escape.
  const lists = [...document.querySelectorAll(".contact-more, main details.menu")];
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
