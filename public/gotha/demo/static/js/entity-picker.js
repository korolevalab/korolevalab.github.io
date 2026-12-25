// Autocomplete for inputs marked with data-entity-picker. Suggestions are labelled
// "Name — role [#id]"; the server reads the id from the trailing [#id].
(() => {
  document.querySelectorAll("input[data-entity-picker]").forEach((input, index) => {
    const list = document.createElement("datalist");
    list.id = `entity-picker-${index}`;
    input.setAttribute("list", list.id);
    input.after(list);
    let timer = null;
    input.addEventListener("input", () => {
      clearTimeout(timer);
      const query = input.value.trim();
      if (query.length < 2 || /\[#\d+\]$/.test(query)) return;
      timer = setTimeout(async () => {
        const params = new URLSearchParams({q: query});
        if (input.dataset.entityPicker) params.set("type", input.dataset.entityPicker);
        const response = await fetch(`/entities/suggest?${params}`);
        if (!response.ok) return;
        list.replaceChildren(...(await response.json()).map(item => {
          const option = document.createElement("option");
          option.value = item.label;
          return option;
        }));
      }, 200);
    });
  });
})();
