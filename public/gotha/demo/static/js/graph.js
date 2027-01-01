// The network of Records: a click tells about a record, and two records show how they connect.
(() => {
  const data = JSON.parse(document.getElementById("graph-data").textContent);
  const canvas = document.getElementById("graph");
  const info = document.getElementById("node-info");
  const pathForm = document.getElementById("path-form");
  const pathResults = document.getElementById("path-results");
  let erase = () => {};

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function draw(network, marked = {}) {
    erase();
    erase = drawNetwork(canvas, network, {height: canvas.clientHeight || 560, center: network.meta?.center, onSelect: tell, ...marked});
  }

  // The kinds of connection to count stay as the address of the page has them.
  function connections() {
    const params = new URLSearchParams();
    const address = new URLSearchParams(location.search);
    for (const name of ["categories", "current", "possible"]) {
      for (const value of address.getAll(name)) params.append(name, value);
    }
    return params;
  }

  function tell(d) {
    const title = element("h2");
    const link = element("a", d.label);
    link.href = d.url;
    title.append(link);
    const own = element("a", "Put in the center", "link-button");
    const params = connections();
    params.set("center", d.id);
    own.href = `/graph?${params}`;
    const goal = element("button", "Find a way here", "link-button");
    goal.type = "button";
    goal.addEventListener("click", () => {
      pathForm.elements.to.value = `${d.label} [#${d.id}]`;
      pathForm.elements.from.focus({preventScroll: true});
      pathForm.scrollIntoView({block: "nearest"});
    });
    const links = element("p", undefined, "node-ways");
    links.append(own, goal);
    info.replaceChildren(title, element("p", `${d.subtitle || d.kind} · ${d.degree} connection${d.degree === 1 ? "" : "s"}`, "muted small"), links);
    info.hidden = false;
  }

  pathForm.addEventListener("submit", async event => {
    event.preventDefault();
    const params = connections();
    params.set("from", pathForm.elements.from.value);
    params.set("to", pathForm.elements.to.value);
    const response = await fetch(`/graph/path.json?${params}`);
    const result = await response.json();
    if (!response.ok || !result.found) {
      pathResults.replaceChildren(element("p", result.error || "No connection found within six steps.", "muted"));
      return;
    }
    const blocks = [];
    result.paths.forEach((path, index) => {
      blocks.push(element("p", `Way ${index + 1}, ${path.steps.length} step${path.steps.length === 1 ? "" : "s"}`, "muted"));
      const list = element("ol", undefined, "path-steps");
      path.steps.forEach(step => list.append(element("li",
        step.evidence === "possible" ? `${step.from} ⋯ ${step.to} (hidden link, a guess: ${step.title})`
          : `${step.from} → ${step.to} (${step.category}${step.title ? `: ${step.title}` : ""}, ${step.evidence})`)));
      blocks.push(list);
    });
    if (result.common.length) blocks.push(element("p", `Both know: ${result.common.join(", ")}`, "muted"));
    const back = element("button", "Back to the whole network", "link-button");
    back.type = "button";
    back.addEventListener("click", () => {
      pathResults.replaceChildren();
      drawAll();
    });
    pathResults.replaceChildren(...blocks, back);
    info.hidden = true;
    draw(result.graph, {
      ways: result.paths.map(path => path.nodes),
      pathNodes: new Set(result.paths.flatMap(path => path.nodes)),
      pathLinks: new Set(result.paths.flatMap(path => path.links)),
    });
  });

  const drawAll = () => draw(data, data.chosen.length ? {chosen: new Set(data.chosen)} : {});
  drawAll();
})();
