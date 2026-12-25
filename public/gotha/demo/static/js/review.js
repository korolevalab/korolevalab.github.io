// Review: counts what is chosen, lets a second click take a choice back, and offers shortcuts.
// Without this script the page still works: every choice is a plain radio button.
(() => {
  const form = document.querySelector("form.decide");
  if (!form) return;
  const save = form.querySelector("[data-save]");
  const left = form.querySelector("[data-left]");
  const groups = new Map();
  form.querySelectorAll(".choices").forEach(box => {
    const name = box.querySelector("input[type=radio]").name;
    groups.set(name, [...form.elements].filter(input => input.type === "radio" && input.name === name));
  });
  // People of one name. When one person was searched for, choosing one turns the others down,
  // and only a second choice asks whether both are the same person.
  const crowds = [...form.querySelectorAll(".namesakes")].map(box => ({
    one: "one" in box.dataset,
    together: box.querySelector("[data-together]"),
    names: [...box.querySelectorAll(".choices")].map(choices => choices.querySelector("input[type=radio]").name),
  }));
  const picked = name => groups.get(name).find(input => input.checked);
  function settle(name) {
    for (const crowd of crowds) {
      if (crowd.one && crowd.names.includes(name) && picked(name) && picked(name).value !== "reject") {
        crowd.names.filter(other => !picked(other)).forEach(other => {
          groups.get(other).find(input => input.value === "reject").checked = true;
        });
      }
    }
  }
  // An answer about a page settles what rests on it: nothing from a page about somebody else can
  // stay, and a fact whose only open question was the page is clear once it is the same person.
  const about = new Map();
  const optional = new Set();
  const dependents = [];
  form.querySelectorAll(".choices").forEach(box => {
    const name = box.querySelector("input[type=radio]").name;
    if ("optional" in box.dataset) optional.add(name);
    if (name.startsWith("about:")) about.set(name.split(":")[2], name);
    if (box.dataset.pages) {
      dependents.push({
        name,
        pages: box.dataset.pages.split(" "),
        any: "any" in box.dataset,
        unclear: "unclear" in box.dataset,
        first: picked(name),
        followed: "",
      });
    }
  });
  function follow() {
    const said = page => about.has(page) && picked(about.get(page))?.value;
    for (const item of dependents) {
      const strange = item.pages.filter(page => said(page) === "other");
      const asked = item.pages.filter(page => about.has(page) && !optional.has(about.get(page)));
      let wanted = "";
      if (item.any ? strange.length : strange.length === item.pages.length) wanted = "reject";
      else if (item.unclear && asked.every(page => said(page) === "same")) wanted = "accept";
      if (wanted === item.followed) continue;
      item.followed = wanted;
      groups.get(item.name).forEach(input => {
        input.checked = wanted ? input.value === wanted : input === item.first;
      });
    }
  }
  // What came up only through a company goes with it when the company is turned down, and comes
  // back as it was when that is taken back.
  const beyond = [...form.querySelectorAll("[data-beyond]")].map(box => ({
    box,
    through: box.dataset.beyond,
    names: [...box.querySelectorAll(".choices")].map(choices => choices.querySelector("input[type=radio]").name),
  }));
  const before = new Map();
  function goAlong() {
    const gone = new Set();
    for (const { box, through, names } of beyond) {
      const own = before.has(through) ? before.get(through) : picked(through);
      const off = gone.has(through) || own?.value === "reject";
      if (off) names.forEach(name => gone.add(name));
      box.classList.toggle("off", off);
    }
    for (const name of new Set(beyond.flatMap(item => item.names))) {
      if (gone.has(name) === before.has(name)) continue;
      if (gone.has(name)) before.set(name, picked(name));
      groups.get(name).forEach(input => {
        input.checked = gone.has(name) ? input.value === "reject" : input === before.get(name);
        input.disabled = gone.has(name);
      });
      if (!gone.has(name)) before.delete(name);
    }
  }
  const chosen = new Map();
  const remember = () => groups.forEach((inputs, name) => chosen.set(name, inputs.find(input => input.checked)));

  function count() {
    const made = [...groups.values()].filter(inputs => inputs.some(input => input.checked)).length;
    const open = [...groups.keys()].filter(name => !picked(name) && !optional.has(name)).length;
    save.textContent = made ? `Save ${made} decision${made === 1 ? "" : "s"}` : "Save";
    save.disabled = !made;
    left.textContent = open ? `${open} without a decision` : "Everything is decided";
    for (const { names, together } of crowds) {
      together.hidden = names.filter(name => picked(name) && picked(name).value !== "reject").length < 2;
    }
  }

  form.addEventListener("click", event => {
    const input = event.target;
    if (input.type === "radio") {
      if (chosen.get(input.name) === input) input.checked = false;
      settle(input.name);
      if (input.name.startsWith("about:")) follow();
      // Choosing one of several pictures is accepting it.
      if (input.name.startsWith("photo:")) {
        const accept = groups.get(`fact:${input.name.split(":")[1]}:photo_url`)?.find(other => other.value === "accept");
        if (accept) accept.checked = true;
      }
    } else if (input.dataset?.all) {
      dependents.forEach(item => { item.followed = ""; });
      if (input.dataset.all === "none") before.forEach((_, name) => before.set(name, undefined));
      for (const inputs of groups.values()) {
        if (input.dataset.all === "none") inputs.forEach(other => { other.checked = false; });
        else if (!inputs.some(other => other.checked) || input.dataset.all === "reject") {
          const pick = inputs.find(other => (input.dataset.all === "reject" ? other.value === "reject" : "ready" in other.dataset));
          if (pick) pick.checked = true;
        }
      }
    } else return;
    goAlong();
    remember();
    count();
  });
  // Naming another record is choosing it.
  form.addEventListener("input", event => {
    if (!event.target.dataset.entityPicker || !event.target.value) return;
    const name = event.target.name.replace("other:", "row:");
    form.elements[name].value = "other";
    settle(name);
    goAlong();
    remember();
    count();
  });
  form.querySelector(".decide-all").hidden = false;
  remember();
  count();
})();
