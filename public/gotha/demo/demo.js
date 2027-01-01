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
    if (options?.method === "POST") return new Response("", {status: 404}); // what somebody types stays on the page
    return ask(base + url.pathname, options);
  };

  let toast, timer;
  function say(words, address, label) {
    toast.replaceChildren(Object.assign(document.createElement("span"), {textContent: words}));
    if (address) toast.append(Object.assign(document.createElement("a"), {href: `${base}/${address}`, textContent: label}));
    toast.hidden = false;
    clearTimeout(timer);
    timer = setTimeout(() => { toast.hidden = true; }, address ? 9000 : 5000);
  }
  // What a button of the program would start, and a finished example of it.
  const answers = [
    [/\/investigate$|\/check$|\/research$/, "Gotha would now ask every source it has.", "investigations/20/", "See a finished one"],
    [/^\/research/, "Gotha would now search the web and the registries.", "review/search-1/", "See a finished search"],
    [/^\/lookups/, "Gotha would now ask the open sources.", "lookups/19/", "See a finished check"],
    [/\/reports(\/checks|\/new)?$/, "Gotha would now make the checks and write the report.", "reports/8/", "See a finished report"],
    [/^\/find/, "Gotha would now look for these words in notes, pages and reports."],
    [/\/save$|^\/questions/, "In the program, this goes into your records now."],
    [/^\/updates|^\/links/, "In the program, this is remembered."],
  ];
  document.addEventListener("submit", event => {
    const form = event.target;
    if (form.method === "dialog" || (form.elements.from && form.elements.to)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    form.closest("dialog")?.close();
    if (form.id === "browse") return sift(form);
    const answer = answers.find(([pattern]) => pattern.test(form.getAttribute("action") || ""));
    say(...(answer ? answer.slice(1) : ["The demo keeps nothing."]));
  }, true);
  // The search above a list: rows without the words are hidden.
  function sift(form) {
    const words = (form.querySelector("input[type=search]")?.value || "").trim().toLowerCase();
    const rows = [...document.querySelectorAll("main tr[data-href], main .rows > .row")];
    rows.forEach(row => { row.hidden = !row.textContent.toLowerCase().includes(words); });
    if (!rows.length) say("The search works in the list.", "people/", "Open the list");
    else if (rows.every(row => row.hidden)) { rows.forEach(row => { row.hidden = false; }); say("Nobody of that name is in the demo."); }
  }
  document.addEventListener("click", async event => {
    const link = event.target.closest("a[href]");
    if (!link || link.closest(".demo-bar")) return;
    const address = link.getAttribute("href");
    if (link.closest(".ground-credit")) return; // whose map it is
    if (/^https?:/.test(address)) { event.preventDefault(); say("Sources do not open in the demo."); return; }
    if (/^(mailto|tel):/.test(address)) { event.preventDefault(); say("Contacts do not open in the demo."); return; }
    if (!address.startsWith("/") || address.startsWith(`${base}/`) || address === "/gotha/sources/") return;
    event.preventDefault();
    const page = (await data).pages[address];
    if (page !== undefined) location.href = `${base}/${page}`;
  }, true);
  document.addEventListener("DOMContentLoaded", () => {
    const bar = document.createElement("div");
    bar.className = "demo-bar";
    bar.innerHTML = '<a class="back" href="/gotha/"><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M8 1.5L3.5 6 8 10.5"/></svg>Gotha</a>'
      + '<span>Demo</span><a class="go" href="/sign-in/">Request access</a>';
    document.querySelector(".skip-link")?.after(bar);
    toast = document.createElement("div");
    toast.className = "demo-toast";
    toast.setAttribute("role", "status");
    toast.hidden = true;
    document.body.append(toast);
  });
})();
