// Draws records and their connections. People are circles, organizations are squares with soft
// corners, both with their picture or their initials as long as there is room for it. Labels are inserted with textContent only, so stored data can never inject markup.
function drawNetwork(canvas, data, {height, onSelect, center = null, chosen = null, pathNodes = new Set(), pathLinks = new Set(), still = false}) {
  const width = canvas.clientWidth || 900;
  const svg = d3.select(canvas).append("svg").attr("viewBox", [0, 0, width, height]);
  svg.append("defs").append("marker")
    .attr("id", "arrow").attr("viewBox", "0 -4 8 8").attr("refX", 8).attr("markerWidth", 9)
    .attr("markerHeight", 9).attr("orient", "auto").attr("markerUnits", "userSpaceOnUse")
    .append("path").attr("d", "M0,-4L8,0L0,4").attr("class", "graph-arrow");
  const layer = svg.append("g");
  const nodes = data.nodes.map(node => ({...node}));
  const links = data.links.map(link => ({...link}));
  const faces = nodes.length <= 60;
  const radius = node => faces ? 19 + Math.min(17, Math.sqrt(node.degree || 1) * 4)
    : 6 + Math.min(14, Math.sqrt(node.degree || 1) * 2);
  const corner = node => (node.kind === "person" ? radius(node) : radius(node) * 0.45);
  const short = name => (name.length > 28 ? `${name.slice(0, 27)}…` : name);
  // In a crowd only the best connected are named; the pointer names the others.
  const named = nodes.length > 60 ? nodes.map(node => node.degree).sort((a, b) => b - a)[40] : 0;
  const quiet = node => node.degree < named && node.id !== center && !pathNodes.has(node.id);

  const link = layer.append("g").selectAll("line").data(links).join("line")
    .attr("class", d => ["graph-link", `category-${d.category}`, d.evidence, d.ended ? "ended" : "", pathLinks.has(d.id) ? "on-path" : ""].join(" "))
    .attr("marker-end", d => (d.directed ? "url(#arrow)" : null));
  link.append("title").text(d => d.evidence === "possible" ? `Hidden link, a guess: ${d.title}` : `${d.category}${d.title ? `: ${d.title}` : ""} · ${d.evidence}${d.ended ? " · ended" : ""}`);
  const node = layer.append("g").selectAll("g").data(nodes).join("g")
    .attr("class", d => ["graph-node", d.kind, d.id === center ? "center" : "", quiet(d) ? "quiet" : "", chosen && !chosen.has(d.id) ? "beside" : "", pathNodes.has(d.id) ? "on-path" : ""].join(" "));
  node.append("title").text(d => [d.label, d.subtitle].filter(Boolean).join("\n"));
  node.append("rect").attr("class", "shape").attr("x", d => -radius(d)).attr("y", d => -radius(d))
    .attr("width", d => radius(d) * 2).attr("height", d => radius(d) * 2)
    .attr("rx", corner);
  if (faces) {
    node.append("text").attr("class", "letters").attr("text-anchor", "middle").attr("dy", ".36em")
      .text(d => (d.photo ? "" : letters(d.label)));
    const pictured = node.filter(d => d.photo);
    pictured.append("clipPath").attr("id", d => `face-${d.id}`).append("rect")
      .attr("x", d => 2 - radius(d)).attr("y", d => 2 - radius(d)).attr("rx", d => corner(d) - 2)
      .attr("width", d => radius(d) * 2 - 4).attr("height", d => radius(d) * 2 - 4);
    pictured.append("image").attr("href", d => d.photo).attr("clip-path", d => `url(#face-${d.id})`)
      .attr("preserveAspectRatio", d => (d.kind === "person" ? "xMidYMin slice" : "xMidYMid slice"))
      .attr("x", d => -radius(d)).attr("y", d => -radius(d))
      .attr("width", d => radius(d) * 2).attr("height", d => radius(d) * 2)
      .on("error", function (event, d) { d3.select(this.parentNode).select(".letters").text(letters(d.label)); this.remove(); });
  }
  node.append("text").attr("class", "name").text(d => short(d.label)).attr("text-anchor", "middle").attr("y", d => radius(d) + 15);

  // The chosen record and those it is connected to stay bright.
  function focus(chosenNode) {
    const near = new Set([chosenNode?.id]);
    for (const l of links) {
      if (l.source === chosenNode) near.add(l.target.id);
      if (l.target === chosenNode) near.add(l.source.id);
    }
    layer.classed("focus", Boolean(chosenNode));
    node.classed("near", d => near.has(d.id));
    link.classed("near", d => d.source === chosenNode || d.target === chosenNode);
  }
  node.on("click", (event, d) => {
    event.stopPropagation();
    if (!still) focus(d);
    onSelect(d);
  });

  const place = () => {
    // A line ends at the edge of a picture, so that its arrow can be seen.
    const end = d => {
      const [x, y] = [d.target.x - d.source.x, d.target.y - d.source.y];
      const far = Math.hypot(x, y) || 1, left = Math.max(0, far - radius(d.target) - 3) / far;
      return [d.source.x + x * left, d.source.y + y * left];
    };
    link.attr("x1", d => d.source.x).attr("y1", d => d.source.y).attr("x2", d => end(d)[0]).attr("y2", d => end(d)[1]);
    node.attr("transform", d => `translate(${d.x},${d.y})`);
  };
  const simulation = d3.forceSimulation(nodes)
    .force("link", d3.forceLink(links).id(d => d.id).distance(d => (d.evidence === "confirmed" ? 70 : 95) * (faces ? 1.45 : 1)))
    .force("charge", d3.forceManyBody().strength(faces ? -900 : -520))
    // Towards the middle one by one, so that groups without a link between them stay in sight.
    .force("x", d3.forceX(width / 2).strength(0.06))
    .force("y", d3.forceY(height / 2).strength(0.09))
    .force("collide", d3.forceCollide(d => radius(d) + 30));
  // Settled before it is shown, then shaped like the canvas, so that it fills it.
  simulation.stop();
  const middle = nodes.find(d => d.id === center);
  if (middle) Object.assign(middle, {fx: width / 2, fy: height / 2});
  simulation.tick(300);
  const stretch = Math.max(0.7, Math.min(1.8, width / height));
  for (const d of nodes) d.x = width / 2 + (d.x - width / 2) * stretch;
  const boxes = nodes.map(d => ({
    d, up: radius(d), down: radius(d) + 18, side: quiet(d) ? radius(d) : Math.max(radius(d), short(d.label).length * 3.4),
  }));
  if (still) spread(boxes, width, height);
  separate(boxes);
  place();
  if (still) {
    // The whole picture stays in sight: there is no zoom to find what left it.
    const [x0, x1] = [d3.min(boxes, b => b.d.x - b.side) - 10, d3.max(boxes, b => b.d.x + b.side) + 10];
    const [y0, y1] = [d3.min(boxes, b => b.d.y - b.up) - 10, d3.max(boxes, b => b.d.y + b.down) + 10];
    const scale = Math.max(1, (x1 - x0) / width, (y1 - y0) / height);
    svg.attr("viewBox", [(x0 + x1 - width * scale) / 2, (y0 + y1 - height * scale) / 2, width * scale, height * scale]);
  } else {
    if (middle) Object.assign(middle, {fx: null, fy: null});
    const zoom = d3.zoom().scaleExtent([0.2, 4]).on("zoom", event => layer.attr("transform", event.transform));
    svg.call(zoom).on("click", () => focus(null));
    const [x0, x1] = d3.extent(nodes, d => d.x);
    const [y0, y1] = d3.extent(nodes, d => d.y);
    const scale = Math.min(1.25, (width - 160) / (x1 - x0 || 1), (height - 90) / (y1 - y0 || 1));
    svg.call(zoom.transform, d3.zoomIdentity.translate(width / 2, height / 2).scale(scale)
      .translate(-(x0 + x1) / 2, -(y0 + y1) / 2));
    // A dragged record stays where it is put; the picture does not rearrange itself.
    node.call(d3.drag().on("drag", (event, d) => { d.x = event.x; d.y = event.y; place(); }));
  }
  return () => svg.remove();
}

function letters(name) {
  const words = name.split(/\s+/).filter(Boolean);
  return (words[0]?.[0] || "") + (words.length > 1 ? words.at(-1)[0] : "");
}

// Lays the records out over the whole canvas, each with room for its name.
function spread(boxes, width, height) {
  const side = d3.max(boxes, b => b.side) + 12, up = d3.max(boxes, b => b.up) + 12, down = d3.max(boxes, b => b.down) + 12;
  for (const [axis, from, to] of [["x", side, width - side], ["y", up, height - down]]) {
    const [low, high] = d3.extent(boxes, b => b.d[axis]);
    if (high - low < 1) continue;
    for (const {d} of boxes) d[axis] = from + (d[axis] - low) / (high - low) * Math.max(1, to - from);
  }
}

// Moves records apart until none covers the name of another, each time the shorter way.
function separate(boxes) {
  for (let pass = 0, moved = true; moved && pass < 60; pass += 1) {
    moved = false;
    for (let i = 0; i < boxes.length; i += 1) {
      for (let j = i + 1; j < boxes.length; j += 1) {
        const [a, b] = [boxes[i], boxes[j]];
        const [high, low] = a.d.y <= b.d.y ? [a, b] : [b, a];
        const [left, right] = a.d.x <= b.d.x ? [a, b] : [b, a];
        const y = high.d.y + high.down - (low.d.y - low.up);
        const x = left.d.x + left.side + 6 - (right.d.x - right.side);
        if (x <= 0 || y <= 0) continue;
        moved = true;
        if (y < x) { high.d.y -= y / 2; low.d.y += y / 2; } else { left.d.x -= x / 2; right.d.x += x / 2; }
      }
    }
  }
}

// The picture on a page: a neighbourhood, drawn once; a click opens the record. A part of a page
// that is fetched again while something runs brings an empty canvas with it.
function drawPicture() {
  const source = document.getElementById("network-data");
  const canvas = document.getElementById("network");
  if (!source || !canvas || canvas.firstElementChild) return;
  const data = JSON.parse(source.textContent);
  drawNetwork(canvas, data, {
    height: Number(canvas.dataset.height) || 420, still: true, center: data.meta.center,
    chosen: data.chosen && new Set(data.chosen), onSelect: d => { location.href = d.url; },
  });
}
drawPicture();
document.addEventListener("gotha:refreshed", drawPicture);
