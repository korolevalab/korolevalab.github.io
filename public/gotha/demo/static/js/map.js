// World map of people or organizations at approximate places: a city, or the country when the city
// is unknown. Someone alone in a place shows their face; places close together merge into a circle
// with their number and part again as the map zooms in. The people of one place fan out around it
// on click, without being given invented, address-like positions. Next to the map stands who is in
// view, or the chosen record with lines to where its connections are. Labels are inserted with
// textContent only, so stored data can never inject markup.
(() => {
  const container = document.getElementById("world-map");
  const data = JSON.parse(document.getElementById("map-data").textContent);
  const overview = document.getElementById("map-overview");
  const viewList = document.getElementById("map-view");
  const viewCount = document.getElementById("map-view-count");
  const selection = document.getElementById("map-selection");
  const tooltip = document.getElementById("map-tooltip");
  const unplacedNote = document.getElementById("map-unplaced");
  const TONES = ["constructive", "neutral", "adverse", "known", "public", "organization"];
  const LABELS = {
    constructive: "Constructive relationship", neutral: "Neutral relationship",
    adverse: "Adverse relationship", known: "Known personally, not rated",
  };
  // Where people live: the empty south would take a quarter of the picture.
  const INHABITED = {type: "MultiPoint", coordinates: [[-168, 20], [178, 20], [20, 74], [20, -54]]};
  const MAX_ZOOM = 120;
  const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5));
  const FACE = 15; // radius of a face, in pixels like everything below
  const MERGE = 36; // places nearer than this merge
  const FAN_STEP = 33; // between neighbours around one place
  const FAN_LIMIT = 90;
  const LIST_LIMIT = 80;
  const LETTER = 6.3; // average width of a letter in a label

  let width = 0;
  let height = 0;
  let transform = d3.zoomIdentity;
  let features = new Map();
  let sites = []; // places with their records, the fullest first
  let groups = []; // sites merged for the present zoom
  let grouped = null; // the zoom they were merged for
  let fan = null; // the site whose records are fanned out
  let chosen = null; // {point, targets}: the chosen record and the places of its connections

  const svg = d3.select(container).append("svg");
  svg.append("defs").append("clipPath").attr("id", "round").attr("clipPathUnits", "objectBoundingBox")
    .append("circle").attr("cx", .5).attr("cy", .5).attr("r", .5);
  const projection = d3.geoNaturalEarth1();
  const path = d3.geoPath(projection);
  const world = svg.append("g");
  const lines = world.append("path").datum(d3.geoGraticule10()).attr("class", "grid-lines");
  const land = world.append("g");
  const names = svg.append("g").attr("class", "map-names");
  const arcs = svg.append("g");
  const markers = svg.append("g").attr("class", "map-markers");
  const labels = svg.append("g").attr("class", "map-labels");
  const top = svg.append("g");

  const zoom = d3.zoom().scaleExtent([1, MAX_ZOOM])
    .on("zoom", event => {
      transform = event.transform;
      world.attr("transform", transform);
      tooltip.hidden = true;
      schedule();
    })
    .on("end", listView);
  svg.call(zoom).on("dblclick.zoom", null).on("click", event => {
    if (!event.target.closest(".map-item, .has")) clear();
  });
  document.addEventListener("keydown", event => { if (event.key === "Escape") clear(); });

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function button(text, className, action) {
    const node = element("button", text, className);
    node.type = "button";
    node.addEventListener("click", action);
    return node;
  }

  function noun(count) {
    if (data.kind === "people") return count === 1 ? "person" : "people";
    return count === 1 ? "organization" : "organizations";
  }

  const countryNames = new Map([...document.querySelectorAll("[data-zoom-country]")]
    .map(entry => [entry.dataset.zoomCountry, entry.querySelector("strong").textContent]));
  const countryName = numeric => countryNames.get(numeric) || features.get(numeric)?.properties.name || "";
  const counted = count => `${count} ${noun(count)}`;
  const membersOf = group => group.sites.flatMap(site => site.points);

  // A country's largest polygon: overseas territories must not pull its centre into the sea.
  function mainland(feature) {
    if (feature.geometry.type !== "MultiPolygon") return feature;
    const largest = d3.greatest(feature.geometry.coordinates,
      polygon => d3.geoArea({type: "Polygon", coordinates: polygon}));
    return {type: "Polygon", coordinates: largest};
  }

  function anchor(place) {
    if (place.lat !== null) return [place.lon, place.lat];
    const feature = features.get(place.country);
    return feature ? d3.geoCentroid(mainland(feature)) : null;
  }

  const screen = site => [transform.applyX(site.x), transform.applyY(site.y)];
  const inside = (x, y, margin = 0) => x > -margin && x < width + margin && y > -margin && y < height + margin;

  /* Drawing */

  let pending = false;
  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => { pending = false; render(); });
  }

  // The fullest place takes in its neighbours. This depends on the zoom alone, so that circles
  // stay together while the map is dragged.
  function merge() {
    if (grouped === transform.k) return;
    grouped = transform.k;
    const reach = MERGE / transform.k;
    const tree = d3.quadtree(sites, site => site.x, site => site.y);
    const taken = new Set();
    groups = [];
    for (const site of sites) {
      if (taken.has(site)) continue;
      const near = [];
      tree.visit((node, x0, y0, x1, y1) => {
        if (!node.length) {
          for (let leaf = node; leaf; leaf = leaf.next) {
            const other = leaf.data;
            if (!taken.has(other) && Math.hypot(other.x - site.x, other.y - site.y) <= reach) {
              taken.add(other);
              near.push(other);
            }
          }
        }
        return x0 > site.x + reach || x1 < site.x - reach || y0 > site.y + reach || y1 < site.y - reach;
      });
      near.sort((a, b) => b.points.length - a.points.length);
      groups.push({x: site.x, y: site.y, sites: near, count: d3.sum(near, d => d.points.length),
        key: near.map(d => d.key).join("|")});
    }
    settle();
  }

  const radiusOf = count => (count === 1 ? FACE
    : 13 + Math.min(width < 500 ? 8 : 15, (width < 500 ? 1.4 : 2.2) * Math.sqrt(count)));

  // Circles that would cover each other step aside a little: `dx` and `dy` are pixels on screen.
  function settle() {
    const spots = groups.map(group => ({group, x: group.x * transform.k, y: group.y * transform.k}));
    for (const spot of spots) [spot.fx0, spot.fy0] = [spot.x, spot.y];
    d3.forceSimulation(spots).stop()
      .force("x", d3.forceX(spot => spot.fx0).strength(.25))
      .force("y", d3.forceY(spot => spot.fy0).strength(.25))
      .force("apart", d3.forceCollide(spot => radiusOf(spot.group.count) + 2).strength(.9))
      .tick(spots.length > 400 ? 8 : 40);
    for (const spot of spots) {
      [spot.group.dx, spot.group.dy] = [spot.x - spot.fx0, spot.y - spot.fy0];
    }
  }

  // The largest city of a circle speaks for it, or the country when all of it is there.
  function titleOf(group) {
    const others = group.sites.length - 1;
    const main = group.sites.find(site => site.city) || group.sites[0];
    if (!others) return main.points.length === 1 ? main.points[0].name : main.city || main.place;
    const own = sites.filter(site => site.country === main.country);
    if (others > 1 && own.length === group.sites.length && own.every(site => group.sites.includes(site))) {
      return countryName(main.country);
    }
    return `${main.city || main.place} +${others}`;
  }

  function render() {
    if (!width || !sites.length) return;
    merge();
    // A chosen record has the map to itself, with its connections.
    const shown = (chosen ? [] : groups)
      .filter(group => !fan || group.sites.length > 1 || group.sites[0] !== fan)
      .map(group => {
        const [x, y] = screen(group);
        return {...group, sx: x + group.dx, sy: y + group.dy, r: radiusOf(group.count)};
      })
      .filter(group => inside(group.sx, group.sy, 60));
    markers.classed("behind", Boolean(fan));
    markers.selectAll(":scope > g").data(shown, group => group.key)
      .join(enter => enter.append("g").attr("class", "map-item").each(function (group) {
        const item = d3.select(this);
        if (group.count === 1) drawFace(item, group.sites[0].points[0]);
        else drawCircle(item, group);
      }))
      .attr("transform", group => `translate(${group.sx},${group.sy})`);
    const boxes = shown.map(group => [group.sx - group.r, group.sy - group.r, group.sx + group.r, group.sy + group.r]);
    for (const layer of [top, arcs, labels]) layer.selectAll("*").remove();
    if (fan) drawFan(boxes);
    if (chosen) drawChosen(boxes);
    if (!fan) drawLabels(shown, boxes);
    drawCountryNames(boxes);
  }

  function shape(item, organization, radius) {
    return organization
      ? item.append("rect").attr("x", -radius).attr("y", -radius).attr("width", 2 * radius)
        .attr("height", 2 * radius).attr("rx", radius * .42)
      : item.append("circle").attr("r", radius);
  }

  // The letters stay under the picture, for one that cannot be loaded.
  function drawFace(item, record, radius = FACE) {
    const organization = (record.kind || record.tone) === "organization";
    item.classed("map-face", true);
    shape(item, organization, radius).attr("class", "map-back");
    item.append("text").attr("class", "map-letters").attr("dy", "0.35em")
      .style("font-size", `${radius * .8}px`).text(record.initials);
    if (record.photo) {
      const inner = organization ? radius - 3 : radius;
      if (organization) shape(item, true, radius).attr("class", "map-logo");
      const image = item.append("image").attr("href", record.photo)
        .attr("x", -inner).attr("y", -inner).attr("width", 2 * inner).attr("height", 2 * inner)
        .attr("preserveAspectRatio", organization ? "xMidYMid meet" : "xMidYMin slice")
        .attr("clip-path", organization ? null : "url(#round)");
      image.on("error", () => { item.selectAll(".map-logo").remove(); image.remove(); });
    }
    shape(item, organization, radius)
      .attr("class", `map-rim ${record.tone || ""}${record.lat === null ? " by-country" : ""}`);
    if (record.tone) {
      item.on("click", () => choose(record));
      hover(item, [record.name, record.role, record.place]);
    }
  }

  function drawCircle(item, group) {
    const members = membersOf(group);
    const mix = d3.rollup(members, points => points.length, point => point.tone);
    const slices = d3.pie().sort(null).value(([, value]) => value)(
      TONES.filter(tone => mix.has(tone)).map(tone => [tone, mix.get(tone)]));
    const radius = radiusOf(group.count);
    item.append("circle").attr("r", radius).attr("class", "map-cluster");
    item.selectAll("path").data(slices).join("path")
      .attr("d", d3.arc().innerRadius(radius - 3).outerRadius(radius))
      .attr("class", slice => `map-ring ${slice.data[0]}`);
    item.append("text").attr("class", "map-count").attr("dy", "0.35em").text(group.count);
    item.on("click", () => openGroup(group));
    const places = new Set(group.sites.map(site => site.city || site.place));
    const first = members.slice(0, 4).map(point => point.name).join(", ");
    hover(item, [`${counted(group.count)} · ${[...places].slice(0, 3).join(", ")}${places.size > 3 ? ` and ${places.size - 3} more` : ""}`,
      members.length > 4 ? `${first} and ${members.length - 4} more` : first]);
  }

  // A sunflower around the place, the best connected nearest to it.
  function drawFan(boxes) {
    const [cx, cy] = screen(fan);
    const layer = top.append("g");
    const spots = fan.points.slice(0, FAN_LIMIT).map((point, index) => {
      const radius = FAN_STEP * Math.sqrt(index + .8);
      const angle = index * GOLDEN_ANGLE;
      return {point, x: cx + radius * Math.cos(angle), y: cy + radius * Math.sin(angle)};
    });
    layer.append("circle").attr("class", "map-fan").attr("cx", cx).attr("cy", cy)
      .attr("r", FAN_STEP * Math.sqrt(spots.length) + FACE + 6);
    for (const spot of spots) {
      drawFace(layer.append("g").attr("class", "map-item").attr("transform", `translate(${spot.x},${spot.y})`), spot.point);
      boxes.push([spot.x - FACE, spot.y - FACE, spot.x + FACE, spot.y + FACE]);
    }
  }

  // Lines from the chosen record to the places of its connections.
  function drawChosen(boxes) {
    const [x, y] = screen(chosen.point);
    const layer = top.append("g");
    const targets = nearTogether(chosen.targets)
      .filter(target => Math.hypot(target.sx - x, target.sy - y) >= 2 * FACE);
    boxes.push([x - 20, y - 20, x + 20, y + 20]);
    for (const target of targets) {
      const {sx: tx, sy: ty, links} = target;
      const lift = Math.min(90, Math.hypot(tx - x, ty - y) * .22);
      const past = links.every(link => link.ended) ? " past" : "";
      const through = links.some(link => link.direct) ? "" : " through";
      arcs.append("path").attr("class", `map-arc${past}${through}`)
        .attr("d", `M${x},${y}Q${(x + tx) / 2},${(y + ty) / 2 - lift} ${tx},${ty}`);
      if (!inside(tx, ty, 40)) continue;
      const item = layer.append("g").attr("class", "map-item").attr("transform", `translate(${tx},${ty})`);
      if (links.length === 1) drawFace(item, links[0], 11);
      else {
        item.append("circle").attr("r", 11).attr("class", "map-cluster");
        item.append("text").attr("class", "map-count").attr("dy", "0.35em").text(links.length);
      }
      if (target.places.length > 1) item.on("click", () => show(target.parts, MAX_ZOOM, 120));
      else if (links.length === 1) item.on("click", () => goTo(links[0]));
      hover(item, [target.places.slice(0, 3).join(" · "), links.slice(0, 5).map(link => link.name).join(", ")]);
      boxes.push([tx - 11, ty - 11, tx + 11, ty + 11]);
    }
    const item = layer.append("g").attr("class", "map-item map-chosen").attr("transform", `translate(${x},${y})`);
    drawFace(item, chosen.point, 20);
    label(chosen.point.name, x, y + 31, boxes, "strong", true);
    for (const {sx: tx, sy: ty, links, places, city} of targets) {
      const more = places.length > 1 ? ` +${places.length - 1}` : "";
      const text = links.length === 1 ? links[0].name : `${city || places[0]}${more}`;
      labelNear(text, tx, ty, 11, boxes, "strong");
    }
  }

  // Places of connections that would cover each other at this zoom are one.
  function nearTogether(targets) {
    const found = [];
    for (const target of [...targets].sort((a, b) => b.links.length - a.links.length)) {
      const [sx, sy] = screen(target);
      const near = found.find(other => Math.hypot(other.sx - sx, other.sy - sy) < 26);
      if (near) {
        near.links = [...near.links, ...target.links];
        near.places.push(target.place);
        near.parts.push(target);
      } else found.push({...target, sx, sy, places: [target.place], parts: [target]});
    }
    return found;
  }

  const overlap = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];

  function label(text, x, y, boxes, className = "", always = false) {
    const short = text.length > 26 ? `${text.slice(0, 25)}…` : text;
    const half = short.length * LETTER / 2 + 2;
    const box = [x - half, y - 7, x + half, y + 7];
    if (!always && boxes.some(other => overlap(box, other))) return false;
    boxes.push(box);
    labels.append("text").attr("x", x).attr("y", y).attr("dy", "0.32em").attr("class", className).text(short);
    return true;
  }

  // Under a mark if there is room, else above it or beside it.
  function labelNear(text, x, y, radius, boxes, className) {
    const aside = radius + 6 + Math.min(text.length, 26) * LETTER / 2;
    return [[0, radius + 11], [0, -radius - 11], [aside, 0], [-aside, 0]]
      .some(([dx, dy]) => label(text, x + dx, y + dy, boxes, className));
  }

  function drawLabels(shown, boxes) {
    for (const group of [...shown].sort((a, b) => b.count - a.count)) {
      labelNear(titleOf(group), group.sx, group.sy, group.r, boxes, group.count > 1 ? "strong" : "");
    }
  }

  // Names of countries, once a country is wide enough to hold its own.
  function drawCountryNames(boxes) {
    const wide = [];
    for (const feature of transform.k < 1.7 ? [] : features.values()) {
      const [x, y] = [transform.applyX(feature.cx), transform.applyY(feature.cy)];
      const name = feature.properties.name.toUpperCase();
      const half = name.length * 4.2;
      if (feature.wide * transform.k < 2.2 * half || !inside(x, y)) continue;
      const box = [x - half, y - 7, x + half, y + 7];
      if (!boxes.some(other => overlap(box, other))) wide.push({x, y, name});
    }
    names.selectAll("text").data(wide, d => d.name).join("text")
      .attr("x", d => d.x).attr("y", d => d.y).attr("dy", "0.32em").text(d => d.name);
  }

  /* What a pointer shows */

  function hover(item, words) {
    item.on("mouseenter", event => {
      tooltip.replaceChildren(...words.filter(Boolean).map((text, index) => element("span", text, index ? "muted" : "name")));
      tooltip.hidden = false;
      follow(event);
    }).on("mousemove", follow).on("mouseleave", () => { tooltip.hidden = true; });
  }

  function follow(event) {
    const [x, y] = d3.pointer(event, container);
    const {offsetWidth, offsetHeight} = tooltip;
    tooltip.style.left = `${x + 16 + offsetWidth > width ? Math.max(4, x - 16 - offsetWidth) : x + 16}px`;
    tooltip.style.top = `${y + 16 + offsetHeight > height ? Math.max(4, y - 16 - offsetHeight) : y + 16}px`;
  }

  /* Moving */

  // `most` keeps one place from filling the whole map.
  function show(points, most = MAX_ZOOM, margin = 90) {
    if (!points.length) return;
    const [x0, x1] = d3.extent(points, point => point.x);
    const [y0, y1] = d3.extent(points, point => point.y);
    const room = side => Math.max(side - 2 * Math.min(margin, side / 4), 1);
    const scale = Math.max(1, Math.min(most, room(width) / (x1 - x0 || .01), room(height) / (y1 - y0 || .01)));
    // Next to the whole world, show the whole world.
    move(scale < 1.4 ? d3.zoomIdentity : d3.zoomIdentity.translate(width / 2, height / 2).scale(scale)
      .translate(-(x0 + x1) / 2, -(y0 + y1) / 2));
  }

  let settled = false;
  function move(target) {
    // Straight there at first, and for those who prefer no motion.
    if (!settled || matchMedia("(prefers-reduced-motion: reduce)").matches) svg.call(zoom.transform, target);
    else svg.transition().duration(650).call(zoom.transform, target);
  }

  function clear() {
    if (!fan && !chosen && selection.hidden) return;
    fan = chosen = null;
    side(null);
    schedule();
  }

  container.querySelectorAll("[data-zoom]").forEach(control => control.addEventListener("click", () => {
    if (control.dataset.zoom === "all") { clear(); show(sites, 6); } else {
      svg.transition().duration(300).call(zoom.scaleBy, control.dataset.zoom === "in" ? 2 : .5);
    }
  }));

  // Several places: zoom in until they part. One place: fan its records out around it.
  function openGroup(group) {
    tooltip.hidden = true;
    chosen = null;
    if (group.sites.length > 1) {
      fan = null;
      show(group.sites);
      return;
    }
    openSite(group.sites[0]);
  }

  function openSite(site) {
    chosen = null;
    fan = site.points.length > 1 ? site : null;
    const reach = FAN_STEP * Math.sqrt(Math.min(site.points.length, FAN_LIMIT)) + 30;
    const [x, y] = screen(site);
    if (x < reach || y < reach || x > width - reach || y > height - reach) show([site], transform.k);
    side(listOf(site.points, `${counted(site.points.length)} · ${site.place}`));
    schedule();
  }

  /* Next to the map */

  function side(content) {
    selection.hidden = !content;
    overview.hidden = Boolean(content);
    selection.replaceChildren(...(content || []));
    if (content) selection.prepend(button("‹ Back to the list", "link-button map-return", clear));
    if (content) selection.scrollTop = 0;
  }

  function face(record, className = "small") {
    const kind = (record.kind || record.tone) === "organization" ? " logo" : "";
    if (!record.photo) return element("div", record.initials, `avatar ${className}${kind} placeholder`);
    const image = element("img", undefined, `avatar ${className}${kind}`);
    image.dataset.initials = record.initials;
    image.alt = "";
    image.loading = "lazy";
    image.src = record.photo;
    return image;
  }

  function row(record, words, action, aside = "") {
    const text = element("span", undefined, "row-text");
    text.append(element("strong", record.name), element("span", words, "row-sub"));
    const node = button(undefined, "map-row", action);
    node.append(face(record), text);
    if (aside) node.append(element("span", aside, "muted small"));
    const item = element("li");
    item.append(node);
    return item;
  }

  // The words lead to the name here, as in "Chair at" and "Acme", and the city comes last.
  function connectionRow(other) {
    const item = row(other, other.ended ? `${other.how} (past)` : other.how, () => goTo(other));
    const text = item.querySelector(".row-text");
    if (other.direct) text.prepend(text.lastChild);
    if (other.at?.city) text.append(element("span", other.at.city, "row-sub"));
    return item;
  }

  function listOf(points, heading) {
    const list = element("ul", undefined, "map-rows");
    list.append(...points.slice(0, LIST_LIMIT).map(point =>
      row(point, point.role || point.place, () => choose(point), point.worth_text)));
    const blocks = heading ? [element("h2", heading), list] : [list];
    if (points.length > LIST_LIMIT) {
      blocks.push(element("p", `and ${points.length - LIST_LIMIT} more. Zoom in or use the filters to see them.`, "muted small"));
    }
    return blocks;
  }

  function listView() {
    const points = sites.filter(site => inside(...screen(site))).flatMap(site => site.points)
      .sort((a, b) => a.order - b.order);
    viewCount.textContent = points.length;
    viewList.replaceChildren(...(points.length ? listOf(points)
      : [element("p", "Nothing here. Zoom out or choose Show all.", "muted small")]));
  }

  document.querySelectorAll("[data-tab]").forEach(tab => tab.addEventListener("click", () => {
    document.querySelectorAll("[data-tab]").forEach(other => other.setAttribute("aria-pressed", other === tab));
    viewList.hidden = tab.dataset.tab !== "view";
    document.getElementById("map-countries").hidden = tab.dataset.tab !== "countries";
  }));

  function openCountry(numeric) {
    const own = sites.filter(site => site.country === numeric);
    if (!own.length) return;
    fan = chosen = null;
    const points = own.flatMap(site => site.points).sort((a, b) => a.order - b.order);
    side(listOf(points, `${counted(points.length)} · ${countryName(numeric)}`));
    show(own, 14);
    schedule();
  }

  document.querySelectorAll("[data-zoom-country]").forEach(entry =>
    entry.addEventListener("click", () => openCountry(entry.dataset.zoomCountry)));

  async function choose(point) {
    tooltip.hidden = true;
    fan = null;
    chosen = {point, targets: []};
    const card = element("div", undefined, "map-card");
    const title = element("div", undefined, "row-text");
    const link = element("a", point.name);
    link.href = point.url;
    title.append(element("h2"), element("span", point.place + (point.lat === null ? " (country only)" : ""), "row-sub"));
    title.firstChild.append(link);
    card.append(face(point, "big"), title);
    const facts = [point.role && element("p", point.role)];
    if (point.worth_text) facts.push(element("p", `Net worth ${point.worth_text}`, "muted small"));
    if (LABELS[point.tone]) {
      const line = element("p", undefined, "small tone-line");
      line.append(element("i", undefined, `tone-dot ${point.tone}`), document.createTextNode(LABELS[point.tone]));
      facts.push(line);
    }
    const actions = element("div", undefined, "map-actions");
    for (const [text, href, kind] of [["Open", point.url, ""], ["Network", `/graph?center=${point.id}`, " secondary"]]) {
      const action = element("a", text, `button small${kind}`);
      action.href = href;
      actions.append(action);
    }
    const connections = element("div");
    side([card, ...facts.filter(Boolean), actions, connections]);
    const [x, y] = screen(point);
    if (!inside(x, y, -60)) show([point], Math.max(transform.k, 3));
    schedule();
    const answer = await fetch(`/map/${point.id}/connections.json`).then(response => response.json()).catch(() => null);
    if (!chosen || chosen.point !== point) return;
    if (!answer) { connections.append(element("p", "The connections could not be loaded.", "muted small")); return; }
    const linked = answer.connections;
    chosen.targets = targetsOf(linked);
    if (linked.length) {
      const list = element("ul", undefined, "map-rows");
      list.append(...linked.map(connectionRow));
      connections.append(element("h3", linked.length === 1 ? "One connection" : `${linked.length} connections`), list);
    } else connections.append(element("p", "No connections yet.", "muted small"));
    const away = chosen.targets.filter(target => !inside(...screen(target), -30));
    if (away.length) show([point, ...chosen.targets], Math.max(transform.k, 4));
    schedule();
  }

  // A connected record on this map is chosen in turn; another opens its own page.
  function goTo(other) {
    const point = sites.flatMap(site => site.points).find(candidate => candidate.id === other.id);
    if (point) choose(point);
    else location.href = other.url;
  }

  function targetsOf(linked) {
    const places = d3.group(linked.filter(link => link.at), link => link.at.place);
    return [...places].flatMap(([place, links]) => {
      const at = anchor(links[0].at);
      if (!at) return [];
      const [x, y] = projection(at);
      return [{place, city: links[0].at.city, x, y, links: links.map(link => ({...link, lat: link.at.lat}))}];
    });
  }

  /* Setting up */

  function fit() {
    const wide = container.clientWidth;
    const high = container.clientHeight;
    if (!wide || (wide === width && high === height)) return;
    const centre = width ? projection.invert(transform.invert([width / 2, height / 2])) : null;
    [width, height] = [wide, high];
    svg.attr("viewBox", [0, 0, width, height]);
    projection.fitExtent([[14, 14], [width - 14, height - 14]], INHABITED);
    zoom.extent([[0, 0], [width, height]]).translateExtent([[-width * .1, -height * .1], [width * 1.1, height * 1.1]]);
    lines.attr("d", path);
    land.selectAll("path").attr("d", path);
    for (const feature of features.values()) {
      const main = mainland(feature);
      const [[x0], [x1]] = path.bounds(main);
      feature.wide = x1 - x0;
      [feature.cx, feature.cy] = path.centroid(main);
    }
    place();
    if (centre) {
      const [x, y] = projection(centre);
      settled = false;
      move(d3.zoomIdentity.translate(width / 2, height / 2).scale(transform.k).translate(-x, -y));
      settled = true;
    }
  }

  function place() {
    grouped = null;
    for (const site of sites) {
      [site.x, site.y] = projection(site.at);
      for (const point of site.points) [point.x, point.y] = [site.x, site.y];
    }
    if (chosen) chosen.targets = targetsOf(chosen.targets.flatMap(target => target.links));
  }

  d3.json("/static/data/countries-50m.json").then(atlas => {
    const countries = topojson.feature(atlas, atlas.objects.countries).features;
    features = new Map(countries.filter(feature => feature.id !== "010").map(feature => [feature.id, feature]));
    data.points.forEach((point, order) => { point.order = order; });
    const counts = d3.rollup(data.points, points => points.length, point => point.country);
    const shade = d3.scaleSequentialLog([1, Math.max(2, d3.max(counts.values()) || 2)],
      d3.interpolateRgb("#382c49", "#5f467e"));
    land.selectAll("path").data([...features.values()]).join("path")
      .attr("class", feature => (counts.has(feature.id) ? "land has" : "land"))
      .style("fill", feature => (counts.has(feature.id) ? shade(counts.get(feature.id)) : null))
      .filter(feature => counts.has(feature.id))
      .on("click", (event, feature) => openCountry(feature.id))
      .each(function (feature) { hover(d3.select(this), [countryName(feature.id), counted(counts.get(feature.id))]); });
    const byPlace = d3.group(data.points, point => point.place);
    sites = [...byPlace].flatMap(([name, points]) => {
      const at = anchor(points[0]);
      if (!at) return [];
      const {city, country, lat} = points[0];
      return [{key: name, place: name, city, country, at, lat, points}];
    }).sort((a, b) => b.points.length - a.points.length);
    const missing = data.points.length - d3.sum(sites, site => site.points.length);
    if (missing) {
      unplacedNote.textContent = `${counted(missing)} in countries this map does not draw.`;
      unplacedNote.hidden = false;
    }
    fit();
    show(sites, 6);
    listView();
    settled = true;
    new ResizeObserver(fit).observe(container);
  }).catch(() => container.append(element("p", "Local map data could not be loaded.", "panel")));
})();
