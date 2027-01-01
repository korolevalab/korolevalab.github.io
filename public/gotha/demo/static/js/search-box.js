// The search box: it says what it takes the words or a file for while they are typed, shows the
// records that the words lead to, and takes a file that is dropped on it or pasted into it.
// Everything is inserted with textContent, so stored names can never inject markup.
(() => {
  const box = document.querySelector(".ask");
  const words = box.querySelector("textarea");
  const says = box.querySelector(".ask-says");
  const told = box.querySelector("input[name=told]");
  const file = box.querySelector("input[type=file]");
  const chosen = box.querySelector(".ask-file");
  const PAUSE = 250;
  let timer = null;
  let asked = 0;

  const isAuto = () => box.querySelector("input[name=mode]:checked").value === "auto";

  function element(name, text, className = "") {
    const made = document.createElement(name);
    made.textContent = text;
    made.className = className;
    return made;
  }

  function show(answer) {
    told.value = answer.mode;
    const line = document.createElement("p");
    if (answer.label) line.append(element("strong", `${answer.label}.`), " ");
    line.append(answer.says);
    const parts = [line];
    if (answer.instead.length) {
      const others = element("p", "Or: ");
      answer.instead.forEach((other, at) => {
        const button = element("button", other.label, "link-button");
        button.name = "instead";
        button.value = other.mode;
        others.append(at ? " · " : "", button);
      });
      parts.push(others);
    }
    if (answer.records.length) {
      const known = element("p", "In your records: ", "ask-known");
      answer.records.forEach((record, at) => {
        const link = element("a", record.name);
        link.href = record.href;
        link.title = record.about;
        known.append(at ? ", " : "", link);
      });
      parts.push(known);
    }
    says.replaceChildren(...parts);
  }

  async function ask() {
    const turn = ++asked;
    const about = file.files[0] ? {file: file.files[0].name} : {text: words.value.trim()};
    const response = await fetch(box.dataset.understand, {method: "POST", body: new URLSearchParams(about)}).catch(() => null);
    // A slow answer to earlier words must not stand under the present ones.
    if (response?.ok && turn === asked) show(await response.json());
  }

  function changed() {
    clearTimeout(timer);
    asked += 1;
    told.value = "";
    const picked = file.files[0];
    chosen.hidden = !picked;
    if (picked) chosen.querySelector("strong").textContent = picked.name;
    // The line about the earlier words stays until the next one is there, so nothing jumps.
    if (isAuto() && (picked || words.value.trim().length > 1)) timer = setTimeout(ask, picked ? 0 : PAUSE);
    else says.replaceChildren(element("p", says.dataset.hint, "muted"));
  }

  function take(files) {
    if (!files.length) return;
    const one = new DataTransfer();
    one.items.add(files[0]);
    file.files = one.files;
    const mode = box.querySelector("input[name=mode]:checked");
    if (!["auto", "document"].includes(mode.value)) box.querySelector("input[name=mode][value=auto]").click();
    changed();
  }

  box.querySelectorAll("input[name=mode]").forEach(choice => choice.addEventListener("change", () => {
    words.placeholder = choice.dataset.hint;
    if (choice.value !== "wikidata") words.focus();
    changed();
  }));
  words.addEventListener("input", changed);
  file.addEventListener("change", changed);
  chosen.querySelector("button").addEventListener("click", () => {
    file.value = "";
    changed();
    words.focus();
  });
  words.addEventListener("keydown", event => {
    // Enter searches, Shift+Enter starts a new line; pasted text keeps its lines.
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      box.requestSubmit(box.querySelector(".ask-actions button"));
    }
  });
  words.addEventListener("paste", event => {
    if (!event.clipboardData.files.length) return;
    event.preventDefault();
    take(event.clipboardData.files);
  });
  for (const name of ["dragover", "dragleave", "drop"]) {
    box.addEventListener(name, event => {
      if (!event.dataTransfer?.types.includes("Files")) return;
      event.preventDefault();
      box.classList.toggle("dropping", name === "dragover");
      if (name === "drop") take(event.dataTransfer.files);
    });
  }
  // The words of an earlier try are there already, also after the browser went back.
  if (words.value.trim() && !told.value) changed();
})();
