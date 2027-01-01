// Draws records and their connections. People are circles, organizations are squares with soft
// corners, and whoever has a picture shows it. With a record in the centre everybody stands on a
// ring around it, one ring for each step away; a way between two records goes from left to right;
// and without either the records find their places by themselves. Labels are inserted with textContent only, so stored data can never inject markup.
function drawNetwork(canvas, data, {height, onSelect, center = null, chosen = null, pathNodes = new Set(), pathLinks = new Set(), ways = null, still = false}) {
  const width = canvas.clientWidth || 900;
  const svg = d3.select(canvas).append("svg").attr("viewBox", [0, 0, width, height]);
  const nodes = data.nodes.map(node => ({...node}));
  const byId = new Map(nodes.map(node => [node.id, node]));
  const links = data.links.map(link => ({...link, source: byId.get(link.source), target: byId.get(link.target)}))
    .filter(link => link.source && link.target);
  const middle = byId.get(center);
  const crowd = nodes.length > 60;
  // On a phone names stand under the records and are cut sooner.
  const tight = width < 520, longest = tight ? 17 : 28;
  for (const d of nodes) {
    const weight = Math.sqrt(d.degree || 1);
    d.r = crowd ? 4 + Math.min(9, weight * 1.5) : d.photo ? 18 + Math.min(7, weight * 1.6) : 7.5 + Math.min(6.5, weight * 1.5);
    if (d === middle) d.r = d.photo ? 30 : 16;
    d.short = d.label.length > longest ? `${d.label.slice(0, longest - 1).trimEnd()}…` : d.label;
    d.wide = Network.measure(d.short, d === middle);
  }
  // Two records can be connected more than once; each connection has a line of its own.
  for (const same of d3.group(links, d => [d.source.id, d.target.id].sort((a, b) => a - b).join()).values()) {
    same.forEach((d, at) => { d.beside = (at - (same.length - 1) / 2) * (d.source.id < d.target.id ? 1 : -1); });
  }

  const rings = middle ? Network.around(middle, nodes, links, {width, height, still, tight})
    : ways ? Network.along(ways.map(way => way.map(id => byId.get(id))), {width, height}) : Network.apart(nodes, links, {width, height, still});
  Network.name(nodes, links, {middle, wanted: pathNodes});

  const defs = svg.append("defs");
  for (const kind of new Set(links.map(d => d.category))) {
    defs.append("marker").attr("id", `arrow-${kind}`).attr("viewBox", "0 -4 9 8").attr("refX", 8).attr("markerWidth", 8)
      .attr("markerHeight", 7).attr("orient", "auto").attr("markerUnits", "userSpaceOnUse")
      .append("path").attr("d", "M0,-3.6L9,0L0,3.6L1.6,0Z").attr("class", `graph-arrow category-${kind}`);
  }
  const layer = svg.append("g");
  if (middle) {
    const glow = defs.append("radialGradient").attr("id", "graph-glow");
    for (const [offset, opacity] of [[0, 1], [.5, .55], [1, 0]]) {
      glow.append("stop").attr("class", "graph-glow").attr("offset", offset).attr("stop-opacity", opacity);
    }
    const ground = layer.append("g").attr("class", "graph-ground");
    ground.append("ellipse").attr("cx", middle.x).attr("cy", middle.y).attr("rx", rings.at(-1)[0]).attr("ry", rings.at(-1)[1])
      .attr("fill", "url(#graph-glow)");
    ground.selectAll(".graph-ring").data(rings).join("ellipse").attr("class", "graph-ring")
      .attr("cx", middle.x).attr("cy", middle.y).attr("rx", d => d[0]).attr("ry", d => d[1]);
  }

  const link = layer.append("g").selectAll("g").data(links).join("g")
    .attr("class", d => ["graph-tie", `category-${d.category}`].join(" "));
  const line = link.append("path")
    .attr("class", d => ["graph-link", d.evidence, d.ended ? "ended" : "", pathLinks.has(d.id) ? "on-path" : ""].join(" "))
    .attr("marker-end", d => (d.directed ? `url(#arrow-${d.category})` : null));
  // The line is thin; what the pointer has to meet is not.
  const touch = link.append("path").attr("class", "graph-touch");
  touch.append("title").text(d => d.evidence === "possible" ? `Hidden link, a guess: ${d.title}` : `${d.category}${d.title ? `: ${d.title}` : ""} · ${d.evidence}${d.ended ? " · ended" : ""}`);

  const node = layer.append("g").selectAll("g").data(nodes).join("g")
    .attr("class", d => ["graph-node", d.kind, d === middle ? "center" : "", d.quiet ? "quiet" : "", chosen && !chosen.has(d.id) ? "beside" : ""].join(" "));
  node.append("title").text(d => [d.label, d.subtitle].filter(Boolean).join("\n"));
  const corner = d => (d.kind === "person" ? 1 : .34);
  const shape = (marks, name, more) => marks.append("rect").attr("class", name)
    .attr("x", d => -d.r - more).attr("y", d => -d.r - more).attr("width", d => (d.r + more) * 2).attr("height", d => (d.r + more) * 2)
    .attr("rx", d => (d.r + more) * corner(d));
  const own = node.filter(d => d === middle);
  shape(own, "halo", 15);
  shape(own, "halo", 7);
  shape(node, "shape", 0);
  const pictured = node.filter(d => d.photo && !crowd);
  pictured.append("clipPath").attr("id", d => `face-${d.id}`).append("rect")
    .attr("x", d => 2 - d.r).attr("y", d => 2 - d.r).attr("rx", d => (d.r - 2) * corner(d))
    .attr("width", d => d.r * 2 - 4).attr("height", d => d.r * 2 - 4);
  pictured.append("image").attr("href", d => d.photo).attr("clip-path", d => `url(#face-${d.id})`)
    .attr("preserveAspectRatio", d => (d.kind === "person" ? "xMidYMin slice" : "xMidYMid slice"))
    .attr("x", d => -d.r).attr("y", d => -d.r).attr("width", d => d.r * 2).attr("height", d => d.r * 2)
    .on("error", function () { this.remove(); });
  node.append("text").attr("class", "name").text(d => d.short)
    .attr("text-anchor", d => ({right: "start", left: "end"}[d.side] || "middle"))
    .attr("x", d => Network.at(d)[0]).attr("y", d => Network.at(d)[1]);

  // The chosen record and those it is connected to stay bright; the pointer shows the same for a moment.
  let pinned = null;
  function focus(one) {
    const near = new Set([one?.id]);
    for (const l of links) {
      if (l.source === one) near.add(l.target.id);
      if (l.target === one) near.add(l.source.id);
    }
    layer.classed("focus", Boolean(one));
    node.classed("near", d => near.has(d.id));
    link.classed("near", d => d.source === one || d.target === one);
  }
  node.on("click", (event, d) => {
    event.stopPropagation();
    if (!still) focus(pinned = d);
    onSelect(d);
  }).on("pointerenter", (event, d) => { if (event.pointerType === "mouse") focus(d); })
    .on("pointerleave", () => focus(pinned));

  const place = () => {
    for (const d of links) d.drawn = Network.path(d, middle);
    line.attr("d", d => d.drawn);
    touch.attr("d", d => d.drawn);
    node.attr("transform", d => `translate(${d.x},${d.y})`);
  };
  place();

  const boxes = nodes.flatMap(d => (d.quiet ? [] : [Network.box(d)]).concat([[d.x - d.r, d.y - d.r, d.x + d.r, d.y + d.r]]));
  const [x0, x1] = [d3.min(boxes, b => b[0]) - 16, d3.max(boxes, b => b[2]) + 16];
  const [y0, y1] = [d3.min(boxes, b => b[1]) - 16, d3.max(boxes, b => b[3]) + 16];
  const scale = Math.max(still || middle ? 1 : .8, (x1 - x0) / width, (y1 - y0) / height);
  const fits = middle && x0 >= 0 && y0 >= 0 && x1 <= width && y1 <= height;
  if (fits) {
    // The centre of the rings is the centre of the picture.
  } else if (still) {
    // The whole picture stays in sight: there is no zoom to find what left it.
    svg.attr("viewBox", [(x0 + x1 - width * scale) / 2, (y0 + y1 - height * scale) / 2, width * scale, height * scale]);
  }
  if (!still) {
    const zoom = d3.zoom().scaleExtent([.2, 4]).on("zoom", event => layer.attr("transform", event.transform));
    svg.call(zoom).on("click", () => focus(pinned = null));
    if (!fits) svg.call(zoom.transform, d3.zoomIdentity.translate(width / 2, height / 2).scale(1 / scale)
      .translate(-(x0 + x1) / 2, -(y0 + y1) / 2));
    // A dragged record stays where it is put; the picture does not rearrange itself.
    node.call(d3.drag().on("drag", (event, d) => { d.x = event.x; d.y = event.y; place(); }));
  }
  return () => svg.remove();
}

// Where everything goes. A picture is the same every time it is drawn from the same records.
const Network = (() => {
  const LINE = 17; // the height of a name
  const GAP = 6; // between a record and its name, and between a record and the end of a line
  const pen = document.createElement("canvas").getContext("2d");

  function measure(words, large) {
    pen.font = `${large ? "650 15.5px" : "500 12.5px"} Inter, ui-sans-serif, -apple-system, system-ui, sans-serif`;
    return pen.measureText(words).width;
  }

  // Where the name begins, seen from the record.
  function at(d) {
    const off = d.r + GAP + (d.halo || 0);
    return {right: [off, 4.5], left: [-off, 4.5], up: [0, -off - 2], down: [0, off + 10]}[d.side];
  }

  function box(d, side = d.side) {
    const off = d.r + GAP + (d.halo || 0);
    if (side === "right") return [d.x + off, d.y - LINE / 2, d.x + off + d.wide, d.y + LINE / 2];
    if (side === "left") return [d.x - off - d.wide, d.y - LINE / 2, d.x - off, d.y + LINE / 2];
    const top = side === "up" ? d.y - off - LINE + 2 : d.y + off - 2;
    return [d.x - d.wide / 2, top, d.x + d.wide / 2, top + LINE];
  }

  const over = (a, b, by = 0) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0]) + by) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]) + by);
  const mark = d => [d.x - d.r, d.y - d.r, d.x + d.r, d.y + d.r];

  // The point that pulls a line aside. Around a centre a line follows the rings and leaves the middle
  // free; elsewhere it is bent a little.
  function bend(link, middle) {
    const {source: a, target: b, beside} = link;
    const [x, y] = [(a.x + b.x) / 2, (a.y + b.y) / 2];
    const [dx, dy] = [b.x - a.x, b.y - a.y];
    const aside = beside * .3;
    if (!middle || a === middle || b === middle) {
      const by = aside || (middle ? 0 : .09);
      return [x - dy * by, y + dx * by];
    }
    const {rx, ry} = middle.room;
    const polar = d => [Math.atan2((d.y - middle.y) / ry, (d.x - middle.x) / rx), Math.hypot((d.x - middle.x) / rx, (d.y - middle.y) / ry)];
    const [[u, far], [v, wide]] = [polar(a), polar(b)];
    let turn = v - u;
    if (turn > Math.PI) turn -= 2 * Math.PI;
    if (turn < -Math.PI) turn += 2 * Math.PI;
    const [angle, off] = [u + turn / 2, (far + wide) / 2];
    return [2 * (middle.x + rx * off * Math.cos(angle)) - x - dy * aside, 2 * (middle.y + ry * off * Math.sin(angle)) - y + dx * aside];
  }

  const on = (a, c, b, t) => [
    (1 - t) ** 2 * a.x + 2 * t * (1 - t) * c[0] + t * t * b.x,
    (1 - t) ** 2 * a.y + 2 * t * (1 - t) * c[1] + t * t * b.y,
  ];

  // A line begins and ends a little before the records, so that both the arrow and the record stay clear.
  function path(link, middle) {
    const {source: a, target: b} = link;
    const c = bend(link, middle);
    const until = (d, near, far) => {
      const free = d.r + GAP - 1 + (d.halo || 0);
      for (let step = 0; step < 18; step += 1) {
        const t = (near + far) / 2, [x, y] = on(a, c, b, t);
        if (Math.hypot(x - d.x, y - d.y) < free) near = t; else far = t;
      }
      return far;
    };
    const [from, to] = [until(a, 0, .5), until(b, 1, .5)];
    const [p, q] = [on(a, c, b, from), on(a, c, b, to)];
    const pull = axis => {
      const [s, m, e] = [[a.x, a.y][axis], c[axis], [b.x, b.y][axis]];
      return (1 - from) * (1 - to) * s + (from * (1 - to) + to * (1 - from)) * m + from * to * e;
    };
    return `M${p.map(n => n.toFixed(1))}Q${pull(0).toFixed(1)},${pull(1).toFixed(1)} ${q.map(n => n.toFixed(1))}`;
  }

  const sideOf = angle => (Math.abs(Math.cos(angle)) > .3 ? (Math.cos(angle) > 0 ? "right" : "left") : Math.sin(angle) > 0 ? "down" : "up");

  // Everybody on a ring around the record in the centre, one for each step away.
  function around(middle, nodes, links, {width, height, still, tight}) {
    const near = new Map(nodes.map(d => [d, []]));
    for (const l of links) { near.get(l.source).push(l.target); near.get(l.target).push(l.source); }
    middle.step = 0;
    middle.halo = 15;
    const levels = [[middle]];
    const seen = new Set([middle]);
    while (levels.at(-1).length) {
      const next = [];
      for (const d of levels.at(-1)) for (const other of near.get(d)) {
        if (seen.has(other)) continue;
        seen.add(other);
        Object.assign(other, {step: levels.length, parent: d});
        next.push(other);
      }
      levels.push(next);
    }
    levels.pop();
    const lost = nodes.filter(d => !seen.has(d));
    if (lost.length) { for (const d of lost) Object.assign(d, {step: levels.length, parent: middle}); levels.push(lost); }
    const last = levels.length - 1;
    const share = step => (step / Math.max(1, last)) ** .82;

    // As large as the page allows; with many records larger, and then seen from farther away.
    const names = d3.max(nodes, d => d.wide) || 0;
    let ry = height / 2 - 40, rx = Math.min(ry * (still ? 1.7 : 1.3), width / 2 - (tight ? names / 2 : names) - 34);
    rx = Math.max(rx, Math.min(ry, 150));
    // A narrow picture is made smaller to fit its width: the rings take the height that this leaves.
    if (tight) ry = Math.max(ry, Math.min(rx * 1.7, ry * (2 * rx + names * 1.5 + 32) / width));
    const full = d3.max(levels.slice(1), (ring, at) => ring.length * 30 / (4 * ry * share(at + 1))) || 0;
    if (full > 1) { rx *= full; ry *= full; }
    Object.assign(middle, {x: width / 2, y: height / 2, room: {rx, ry}});
    const put = (d, angle) => {
      d.angle = angle;
      d.x = middle.x + rx * share(d.step) * Math.cos(angle);
      d.y = middle.y + ry * share(d.step) * Math.sin(angle);
      d.side = tight ? "down" : sideOf(angle);
    };

    // First a slice for each family, as wide as the number of those who hang on it.
    const size = new Map();
    for (const ring of [...levels].reverse()) for (const d of ring) {
      size.set(d, (size.get(d) || 0) + 1);
      if (d.parent) size.set(d.parent, (size.get(d.parent) || 0) + size.get(d));
    }
    const slice = (d, from, to) => {
      const children = nodes.filter(child => child.parent === d);
      const whole = d3.sum(children, child => size.get(child));
      let here = from;
      for (const child of children) {
        const there = here + (to - from) * size.get(child) / whole;
        put(child, (here + there) / 2);
        slice(child, here, there);
        here = there;
      }
    };
    slice(middle, -Math.PI / 2, Math.PI * 1.5);
    const others = nodes.filter(d => d !== middle);
    if (others.length > 1 && others.length <= 60) settle(others, links, middle, put, still || tight ? null : [0, 0, 262, 128]);
    return levels.slice(1).map((ring, at) => [rx * share(at + 1), ry * share(at + 1)]);
  }

  // Then everybody moves along the own ring, until no line crosses another and no name lies on
  // anything, as far as that can be had.
  function settle(others, links, middle, put, taken) {
    let seed = 7;
    const chance = () => {
      seed = (seed + 0x6D2B79F5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const unit = Math.min(middle.room.rx, middle.room.ry);
    const STEPS = [0, .2, .4, .6, .8, 1];
    const crossed = (p, q, r, s) => {
      const turn = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
      return turn(p, q, r) * turn(p, q, s) < 0 && turn(r, s, p) * turn(r, s, q) < 0;
    };
    // Whether a piece of a line runs through a box.
    const through = (p, q, [x0, y0, x1, y1]) => {
      if (Math.max(p[0], q[0]) < x0 || Math.min(p[0], q[0]) > x1 || Math.max(p[1], q[1]) < y0 || Math.min(p[1], q[1]) > y1) return false;
      const sign = (x, y) => Math.sign((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]));
      return Math.abs(sign(x0, y0) + sign(x1, y0) + sign(x0, y1) + sign(x1, y1)) < 4;
    };
    const wider = (b, by) => [b[0] - by, b[1] - by, b[2] + by, b[3] + by];
    const own = ["right", "left"].map(side => wider(box(middle, side), 3));
    const cost = () => {
      let sum = 0;
      const names = new Map(others.map(d => [d, wider(box(d), 3)]));
      // The name of the centre needs one side without a line.
      const covered = [0, 0];
      const lines = links.map(l => {
        const c = bend(l, middle);
        return {l, points: STEPS.map(t => on(l.source, c, l.target, t))};
      });
      for (const {l, points} of lines) {
        sum += Math.hypot(l.source.x - l.target.x, l.source.y - l.target.y) / unit * 9;
        for (const d of others) {
          if (d === l.source || d === l.target) continue;
          for (const [x, y] of points) {
            const off = Math.hypot(x - d.x, y - d.y);
            if (off < d.r + 16) sum += 14 * (1 - off / (d.r + 16));
          }
        }
        for (let at = 1; at < points.length; at += 1) {
          const [p, q] = [points[at - 1], points[at]];
          for (const name of names.values()) if (through(p, q, name)) sum += 9;
          own.forEach((name, side) => { if (through(p, q, name)) covered[side] += 1; });
        }
      }
      for (let i = 0; i < lines.length; i += 1) for (let j = i + 1; j < lines.length; j += 1) {
        const [one, two] = [lines[i], lines[j]];
        if (one.l.source === two.l.source || one.l.target === two.l.target || one.l.source === two.l.target || one.l.target === two.l.source) continue;
        for (let a = 1; a < STEPS.length; a += 1) for (let b = 1; b < STEPS.length; b += 1) {
          if (crossed(one.points[a - 1], one.points[a], two.points[b - 1], two.points[b])) sum += 24;
        }
      }
      for (let i = 0; i < others.length; i += 1) {
        const d = others[i], name = names.get(d);
        own.forEach((place, side) => { covered[side] += over(name, place) / 60; });
        if (taken) sum += over(name, taken) / 40 + over(mark(d), taken) / 20;
        for (let j = i + 1; j < others.length; j += 1) {
          const e = others[j], other = names.get(e);
          sum += Math.min(60, over(name, other, 1) / 9) + Math.min(60, over(name, mark(e), 4) / 9) + Math.min(60, over(other, mark(d), 4) / 9);
          // Those on one ring share it evenly.
          const off = Math.hypot(d.x - e.x, d.y - e.y) / unit;
          sum += (d.step === e.step ? 1.1 : .35) / Math.max(.05, off);
        }
      }
      return sum + Math.min(...covered) * 12;
    };
    const rounds = Math.round(Math.max(500, Math.min(3600, 4.5e7 / (links.length ** 2 * 12 + links.length * others.length * 9 + 1))));
    let now = cost();
    let best = now, kept = others.map(d => d.angle);
    for (let round = 0; round < rounds; round += 1) {
      const heat = 16 * (1 - round / rounds) ** 2 + .01;
      const d = others[Math.floor(chance() * others.length)];
      const way = chance();
      const before = d.angle;
      let e = null, after = 0;
      if (way < .3) {
        const ring = others.filter(other => other.step === d.step && other !== d);
        if (!ring.length) continue;
        e = ring[Math.floor(chance() * ring.length)];
        after = e.angle;
        put(d, after);
        put(e, before);
      } else put(d, way < .45 ? chance() * 2 * Math.PI : before + (chance() - .5) * (.15 + 1.1 * (1 - round / rounds)));
      const then = cost();
      if (then < now || chance() < Math.exp((now - then) / heat)) {
        now = then;
        if (now < best) { best = now; kept = others.map(other => other.angle); }
      } else {
        put(d, before);
        if (e) put(e, after);
      }
    }
    others.forEach((d, i) => put(d, kept[i]));
  }

  // The ways from one record to another, each record as many steps from the left as it is from the first.
  function along(ways, {width, height}) {
    const columns = [];
    for (const way of ways) way.forEach((d, step) => { d.step = Math.min(d.step ?? step, step); });
    for (const d of new Set(ways.flat())) (columns[d.step] ||= []).push(d);
    // Both ends stand alone in the middle, wherever the longest way puts them.
    const goal = ways[0].at(-1);
    columns[goal.step] = columns[goal.step].filter(d => d !== goal);
    const filled = [...columns.filter(column => column.length), [goal]];
    const room = Math.min(210, (width - 150) / Math.max(1, filled.length - 1));
    filled.forEach((column, x) => column.forEach((d, y) => {
      d.x = width / 2 + (x - (filled.length - 1) / 2) * room;
      d.y = height / 2 + (y - (column.length - 1) / 2) * Math.min(110, (height - 90) / column.length);
      d.side = "down";
    }));
    return [];
  }

  // Nobody in the centre: records push each other away and connections hold them together.
  function apart(nodes, links, {width, height, still}) {
    const crowd = nodes.length > 60;
    const pairs = links.map(l => ({source: l.source, target: l.target, evidence: l.evidence}));
    const simulation = d3.forceSimulation(nodes)
      .force("link", d3.forceLink(pairs).distance(d => (d.evidence === "confirmed" ? 84 : 108) * (crowd ? .8 : 1)))
      .force("charge", d3.forceManyBody().strength(crowd ? -460 : -560))
      // Towards the middle one by one, so that groups without a link between them stay in sight.
      .force("x", d3.forceX(width / 2).strength(.1))
      .force("y", d3.forceY(height / 2).strength(.13))
      .force("collide", d3.forceCollide(d => d.r + 26));
    // Settled before it is shown, then shaped like the canvas, so that it fills it.
    simulation.stop();
    simulation.tick(300);
    const stretch = Math.max(.7, Math.min(1.5, width / height));
    const named = crowd ? nodes.map(d => d.degree).sort((a, b) => b - a)[40] : 0;
    for (const d of nodes) {
      d.x = width / 2 + (d.x - width / 2) * stretch;
      d.side = "down";
      // In a crowd only the best connected are named; the pointer names the others.
      d.quiet = d.degree < named;
    }
    const rooms = nodes.map(d => ({d, up: d.r, down: d.r + LINE + GAP, side: d.quiet ? d.r : Math.max(d.r, d.wide / 2)}));
    if (still) spread(rooms, width, height);
    separate(rooms);
    return [];
  }

  // A name goes to the side of its record where no other name is and the fewest lines are. One that
  // finds no such side is shown by the pointer only.
  function name(nodes, links, {middle, wanted}) {
    const lines = links.flatMap(l => {
      const c = bend(l, middle);
      return d3.range(.03, 1, .03).map(t => on(l.source, c, l.target, t));
    });
    const inside = ([x0, y0, x1, y1]) => lines.filter(([x, y]) => x > x0 - 3 && x < x1 + 3 && y > y0 - 1 && y < y1 + 1).length;
    const SIDES = ["down", "right", "left", "up"];
    if (middle) {
      middle.side = d3.least(SIDES, side => inside(box(middle, side)) * 30
        + d3.sum(nodes, d => (d === middle ? 0 : over(box(middle, side), box(d), 4) + over(box(middle, side), mark(d), 4))));
    }
    const order = nodes.filter(d => d !== middle && !d.quiet)
      .sort((a, b) => wanted.has(b.id) - wanted.has(a.id) || (a.step || 0) - (b.step || 0) || b.degree - a.degree);
    const set = nodes.map(d => [mark(d), d]);
    if (middle) set.push([box(middle), middle]);
    // Those that are still to be named keep their present place, unless it cannot be had.
    for (const [at, d] of order.entries()) {
      const later = order.slice(at + 1);
      const sides = SIDES.filter(side => !set.some(([taken, owner]) => owner !== d && over(box(d, side), taken, -1) > 0));
      const best = d3.least(sides, side => inside(box(d, side)) * 2 + (side === d.side ? 0 : 1.5)
        + d3.sum(later, other => over(box(d, side), box(other), 2)) / 30);
      d.quiet = !best;
      if (best) { d.side = best; set.push([box(d), d]); }
    }
  }

  // Lays the records out over the whole canvas, each with room for its name.
  function spread(rooms, width, height) {
    const side = d3.max(rooms, b => b.side) + 12, up = d3.max(rooms, b => b.up) + 12, down = d3.max(rooms, b => b.down) + 12;
    for (const [axis, from, to] of [["x", side, width - side], ["y", up, height - down]]) {
      const [low, high] = d3.extent(rooms, b => b.d[axis]);
      if (high - low < 1) continue;
      for (const {d} of rooms) d[axis] = from + (d[axis] - low) / (high - low) * Math.max(1, to - from);
    }
  }

  // Moves records apart until none covers the name of another, each time the shorter way.
  function separate(rooms) {
    for (let pass = 0, moved = true; moved && pass < 60; pass += 1) {
      moved = false;
      for (let i = 0; i < rooms.length; i += 1) {
        for (let j = i + 1; j < rooms.length; j += 1) {
          const [a, b] = [rooms[i], rooms[j]];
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

  return {around, along, apart, name, path, box, at, measure};
})();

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
