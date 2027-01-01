// "Go to…": Cmd+K or Ctrl+K opens a box that finds a record by name or a page of the menu.
// Names are inserted with textContent only, so stored data can never inject markup.
(() => {
  const dialog = document.getElementById("jump");
  const input = document.getElementById("jump-query");
  const list = document.getElementById("jump-results");
  const empty = document.getElementById("jump-empty");
  // The last rows take the words themselves: to what is stored here, and to open sources.
  const wide = [...list.querySelectorAll("[data-words]")];
  const pages = [...list.children].filter(item => !wide.includes(item));
  const CASES = 5;
  const mac = /Mac|iPhone|iPad/.test(navigator.platform);
  document.querySelector("[data-jump-key]").textContent = mac ? "⌘K" : "Ctrl K";
  let timer = null;
  let asked = 0;
  // The results lag behind the words; Enter pressed meanwhile opens the first one that comes.
  let waiting = false;
  let openFirst = false;

  const shown = () => [...list.children].filter(item => !item.hidden);

  function choose(item) {
    for (const other of list.children) other.setAttribute("aria-selected", String(other === item));
    [...list.children].forEach((other, index) => { other.id = `jump-${index}`; });
    if (item) {
      input.setAttribute("aria-activedescendant", item.id);
      item.scrollIntoView({block: "nearest"});
    } else {
      input.removeAttribute("aria-activedescendant");
    }
  }

  function follow(item) {
    item?.querySelector("a, button").click();
  }

  function record(item) {
    const row = document.createElement("li");
    const link = document.createElement("a");
    const name = document.createElement("strong");
    const about = document.createElement("span");
    row.setAttribute("role", "option");
    link.href = `/entities/${item.id}`;
    link.tabIndex = -1;
    name.textContent = item.name;
    about.className = "row-sub";
    about.textContent = item.summary || (item.type === "person" ? "Person" : "Organization");
    link.append(name, about);
    row.append(link);
    return row;
  }

  function show(records, query) {
    // Cases come up by their name, a few at most; the pages of the menu are there from the start.
    const words = query.toLowerCase();
    let cases = 0;
    for (const page of pages) {
      const named = "named" in page.dataset;
      const fits = (named ? page.querySelector("strong") : page).textContent.toLowerCase().includes(words);
      page.hidden = !fits || named && (words.length < 2 || ++cases > CASES);
    }
    for (const row of wide) {
      row.hidden = query.length < (row.dataset.words === "find" ? 2 : 3);
      row.querySelector("input").value = query;
      row.querySelector("strong > span").textContent = query;
    }
    list.replaceChildren(...records.map(record), ...pages, ...wide);
    empty.hidden = shown().length > 0;
    choose(shown()[0]);
    waiting = false;
    if (openFirst) follow(shown()[0]);
    openFirst = false;
  }

  async function search() {
    const query = input.value.trim();
    const turn = ++asked;
    if (query.length < 2) return show([], query);
    const response = await fetch(`/entities/suggest?${new URLSearchParams({q: query})}`).catch(() => null);
    const records = response?.ok ? await response.json() : [];
    // A slow answer to an earlier query must not replace the present one.
    if (turn === asked) show(records.slice(0, 8), query);
  }

  function open() {
    if (dialog.open) return;
    clearTimeout(timer);
    input.value = "";
    asked += 1;
    openFirst = false;
    show([], "");
    dialog.showModal();
    input.focus();
  }

  document.querySelectorAll("[data-jump]").forEach(button => button.addEventListener("click", open));
  document.addEventListener("keydown", event => {
    if ((event.metaKey || event.ctrlKey) && !event.shiftKey && !event.altKey && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (dialog.open) dialog.close();
      else open();
    }
  });
  dialog.addEventListener("click", event => {
    if (event.target === dialog) dialog.close();
  });
  input.addEventListener("input", () => {
    clearTimeout(timer);
    waiting = true;
    openFirst = false;
    timer = setTimeout(search, 120);
  });
  input.addEventListener("keydown", event => {
    const items = shown();
    const at = items.findIndex(item => item.getAttribute("aria-selected") === "true");
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      if (items.length) choose(items[(at + (event.key === "ArrowDown" ? 1 : -1) + items.length) % items.length]);
    } else if (event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      if (waiting) openFirst = true;
      else follow(items[at]);
    }
  });
})();
