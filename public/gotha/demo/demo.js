// The pages of this demo are a copy of the program. This file answers for the parts that need the program itself.
(() => {
  const base = "/gotha/demo";
  const data = fetch(`${base}/demo.json`).then(answer => answer.json());
  const ask = window.fetch.bind(window);
  const json = value => new Response(JSON.stringify(value), {headers: {"Content-Type": "application/json"}});
  window.fetch = async (address, options) => {
    const url = new URL(address, location.href);
    if (url.origin !== location.origin || url.pathname.startsWith(`${base}/`)) return ask(address, options);
    const known = await data;
    if (url.pathname === "/entities/suggest") {
      const words = (url.searchParams.get("q") || "").toLowerCase();
      return json(known.records.filter(record => record.name.toLowerCase().includes(words)));
    }
    if (url.pathname === "/graph/path.json") {
      const number = name => { const words = url.searchParams.get(name) || ""; return (words.match(/#?(\d+)\]?$/) || known.records.map(x => [x.name, x.id]).find(x => x[0].toLowerCase() === words.toLowerCase()) || [])[1]; };
      const found = known.paths[`${number("from")}-${number("to")}`];
      return found ? json(found) : new Response("{}", {status: 404});
    }
    if (url.pathname === "/links/count") return json(known.links);
    return ask(base + url.pathname, options);
  };
  let bar, text, timer;
  const usual = "A demo with invented people and companies";
  function say(words) {
    text.textContent = words;
    clearTimeout(timer);
    timer = setTimeout(() => { text.textContent = usual; }, 4000);
  }
  document.addEventListener("submit", event => {
    if (event.target.method === "dialog" || (event.target.elements.from && event.target.elements.to)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    say("The program does this. The demo saves and searches nothing.");
  }, true);
  document.addEventListener("click", async event => {
    const link = event.target.closest("a[href]");
    if (!link) return;
    const address = link.getAttribute("href");
    if (link.hasAttribute("data-off")) { event.preventDefault(); say("This page is not part of the demo."); return; }
    if (!address.startsWith("/") || address.startsWith(`${base}/`) || link.closest(".demo-bar")) {
      if (/^https?:/.test(address)) { event.preventDefault(); say("Links to invented pages lead nowhere."); }
      return;
    }
    event.preventDefault();
    const page = (await data).pages[address];
    if (page === undefined) say("This page is not part of the demo.");
    else location.href = `${base}/${page}`;
  }, true);
  document.addEventListener("DOMContentLoaded", () => {
    bar = document.createElement("div");
    bar.className = "demo-bar";
    text = document.createElement("span");
    text.setAttribute("role", "status");
    text.textContent = usual;
    const back = document.createElement("a");
    back.href = "/gotha/";
    back.textContent = "About Gotha";
    bar.append(text, back);
    document.body.append(bar);
  });
})();
