// Hidden links: Home says how many there are, the button under a list how many are chosen, and
// the field above the lists leaves those with a name.
(() => {
  const strip = document.querySelector("[data-links-count]");
  if (strip) {
    fetch(strip.dataset.linksCount).then(response => response.json()).then(({count}) => {
      strip.querySelector("strong").textContent = `${count} hidden link${count === 1 ? "" : "s"}`;
      strip.hidden = !count;
    }).catch(() => {});
  }

  document.querySelectorAll("form[data-choices]").forEach(form => {
    const button = form.querySelector("button[data-many]");
    const every = form.querySelector("button[data-choose]");
    // Rows that the field above has put away are not chosen with the others.
    const boxes = () => [...form.querySelectorAll("input[name=pair]")].filter(box => !box.closest(".row").hidden);
    const count = () => {
      const chosen = form.querySelectorAll("input[name=pair]:checked").length;
      const all = boxes();
      button.textContent = chosen
        ? (chosen === 1 ? button.dataset.one : button.dataset.many).replace("{n}", chosen)
        : "Connect the chosen";
      form.querySelectorAll("button[type=submit]").forEach(each => { each.disabled = !chosen; });
      every.hidden = all.length < 2;
      every.textContent = all.every(box => box.checked) ? "Choose none" : "Choose all";
    };
    every.addEventListener("click", () => {
      const all = boxes(), wanted = !all.every(box => box.checked);
      all.forEach(box => { box.checked = wanted; });
      count();
    });
    form.addEventListener("change", count);
    form.addEventListener("filtered", count);
    count();
  });

  const field = document.querySelector("[data-filter]");
  const named = [...document.querySelectorAll("[data-names]")];
  if (field && named.length > 6) {
    const plain = text => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
    const names = new Map(named.map(each => [each, plain(each.dataset.names)]));
    field.hidden = false;
    field.addEventListener("input", () => {
      const words = plain(field.value).split(/\s+/).filter(Boolean);
      let shown = 0;
      names.forEach((name, each) => {
        each.hidden = !words.every(word => name.includes(word));
        shown += !each.hidden;
      });
      document.querySelectorAll("form[data-choices]").forEach(form => {
        form.hidden = !form.querySelector(".row:not([hidden])");
        form.dispatchEvent(new Event("filtered"));
      });
      document.querySelectorAll(".circles").forEach(list => {
        list.parentElement.hidden = !list.querySelector(".circle:not([hidden])");
      });
      document.querySelector("[data-filter-empty]").hidden = shown > 0;
    });
  }
})();
