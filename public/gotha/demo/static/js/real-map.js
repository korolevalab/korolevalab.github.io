// A real map: the streets of OpenStreetMap or pictures from above, put together from squares that
// come through Gotha itself (/tiles). `under` lays it below a map that moves by itself, `create`
// makes a whole one that can be dragged and zoomed, and every `.place-map` of a page becomes one.
// Without the internet the outlines of the countries stay.
window.RealMap = (() => {
  const SIZE = 256; // of a square, in pixels
  const AT_ONCE = 4; // squares that are fetched at the same time
  const KEY = "gotha-map"; // what was chosen last, on this computer only
  const LAYERS = {satellite: "Satellite", streets: "Map"};
  const ATLAS = 1000; // the width of the world in which the borders are drawn
  const SVG = "http://www.w3.org/2000/svg";
  // The world as a square with the side 1, west and north at 0.
  const unit = d3.geoMercator().scale(1 / (2 * Math.PI)).translate([.5, .5]);
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const read = name => fetch(name).then(response => response.json());

  let atlas = null;
  let cities = null;

  // The countries, each with the box and the middle of its mainland for the name.
  function countries() {
    atlas ||= read("/static/data/countries-50m.json").then(world => {
      const features = topojson.feature(world, world.objects.countries).features
        .filter(feature => feature.id !== "010").map(feature => {
          const {type, coordinates} = feature.geometry;
          const parts = type === "MultiPolygon" ? coordinates : [coordinates];
          // With its islands overseas, France would lie in the Atlantic.
          const main = {type: "Polygon",
            coordinates: d3.greatest(parts, part => d3.geoArea({type: "Polygon", coordinates: part}))};
          const middle = d3.geoCentroid(main);
          const [[west], [east]] = d3.geoBounds(main);
          return {...feature, middle, wide: Math.abs(east - west) / 360, at: unit(middle)};
        });
      // Where two countries meet: the coasts are on the picture itself.
      features.borders = topojson.mesh(world, world.objects.countries, (one, other) => one !== other);
      return features;
    });
    return atlas;
  }

  function node(tag, className, text) {
    const made = document.createElement(tag);
    if (className) made.className = className;
    if (text) made.textContent = text;
    return made;
  }

  function remembered() {
    try { return localStorage.getItem(KEY); } catch { return null; }
  }

  // A few squares at a time and none before the page is there: a browser opens only six connections
  // to one address, and a click on a link must not wait for the map.
  function createQueue() {
    const line = [];
    let running = 0;
    const next = () => {
      while (running < AT_ONCE && line.length && document.readyState === "complete") {
        const start = line.shift();
        if (start(() => { running--; next(); })) running++;
      }
    };
    if (document.readyState !== "complete") addEventListener("load", () => setTimeout(next));
    return {add: start => { line.push(start); }, next};
  }

  // `avoid` gives the boxes that names keep clear of, `named` says whether countries get names.
  function under(box, {avoid = () => [], named = true, controls = null} = {}) {
    const sources = JSON.parse(document.getElementById("map-sources").textContent);
    const holder = node("div", "ground");
    const names = document.createElementNS(SVG, "svg");
    names.setAttribute("class", "ground-names");
    const shape = name => {
      const path = names.appendChild(document.createElementNS(SVG, "path"));
      path.setAttribute("class", name);
      return path;
    };
    const drawn = [shape("ground-land"), shape("ground-borders")];
    const words = names.appendChild(document.createElementNS(SVG, "g"));
    const credit = node("p", "ground-credit");
    for (const part of [holder, names]) part.setAttribute("aria-hidden", "true");
    box.prepend(holder, names);
    box.append(credit);
    box.classList.add("has-tiles");

    const squares = new Map(); // by "source/z/x/y"
    const queue = createQueue();
    let layer = remembered() in LAYERS ? remembered() : box.dataset.layer || "satellite";
    let view = null; // where the world lies: {left, top, size}
    let waiting = 0;
    let labels = [];
    let lands = [];

    const choice = node("div", "ground-layers");
    choice.setAttribute("role", "group");
    choice.setAttribute("aria-label", "Kind of map");
    for (const [name, label] of Object.entries(LAYERS)) {
      const button = node("button", "small secondary", label);
      button.type = "button";
      button.dataset.layer = name;
      button.addEventListener("click", () => {
        layer = name;
        try { localStorage.setItem(KEY, name); } catch { /* only this page, then */ }
        dress();
        refresh();
      });
      choice.append(button);
    }
    (controls || box).append(choice);

    function dress() {
      box.classList.toggle("is-streets", layer === "streets");
      for (const button of choice.children) {
        button.setAttribute("aria-pressed", button.dataset.layer === layer);
      }
    }

    // Each edge is rounded by itself, so that no lines show between the squares.
    function put({image, z, x, y}) {
      const side = view.size / 2 ** z;
      const [left, top] = [Math.round(view.left + x * side), Math.round(view.top + y * side)];
      image.style.transform = `translate(${left}px, ${top}px)`;
      image.style.width = `${Math.round(view.left + (x + 1) * side) - left}px`;
      image.style.height = `${Math.round(view.top + (y + 1) * side) - top}px`;
    }

    const latitude = v => unit.invert([.5, v])[1];

    // The squares of one source that lie in view.
    function* cover(name, level) {
      const {from, to, boxes} = sources[name];
      const z = Math.max(from, Math.min(to, level));
      const count = 2 ** z, side = view.size / count;
      const first = offset => Math.max(0, Math.floor(-offset / side));
      const last = (offset, room) => Math.min(count - 1, Math.floor((room - offset) / side));
      for (let y = first(view.top); y <= last(view.top, box.clientHeight); y++) {
        const [north, south] = [latitude(y / count), latitude((y + 1) / count)];
        for (let x = first(view.left); x <= last(view.left, box.clientWidth); x++) {
          const [west, east] = [x / count * 360 - 180, (x + 1) / count * 360 - 180];
          const inside = !boxes.length || boxes.some(([w, s, e, n]) =>
            west < e && east > w && south < n && north > s);
          if (inside) yield {name, z, x, y};
        }
      }
    }

    function refresh() {
      waiting = 0;
      if (!view || !box.clientWidth) return;
      const sharp = Math.min(1, Math.log2(devicePixelRatio || 1)) * (layer === "streets" ? .5 : .8);
      const level = Math.round(Math.log2(view.size / SIZE) + sharp);
      const wanted = new Map();
      const want = (name, at = level) => {
        for (const square of cover(name, at)) {
          wanted.set(`${square.name}/${square.z}/${square.x}/${square.y}`, square);
        }
      };
      // A rough picture first: it is there at once and fills what is still to come.
      if (level > 2) want(layer, Math.max(1, level - 3));
      want(layer);
      if (layer === "satellite") {
        for (const [name, {boxes, from}] of Object.entries(sources)) {
          if (boxes.length && level >= from) want(name);
        }
      }
      // The rough ones first, then from the middle outwards.
      const far = ({z, x, y}) => Math.hypot(view.left + (x + .5) / 2 ** z * view.size - box.clientWidth / 2,
        view.top + (y + .5) / 2 ** z * view.size - box.clientHeight / 2);
      const missing = [...wanted].filter(([key]) => !squares.has(key));
      const rough = square => square.z < level - 2 && !sources[square.name].boxes.length;
      missing.sort(([, one], [, other]) => rough(other) - rough(one) || far(one) - far(other));
      for (const [key, square] of missing) load(key, square);
      for (const [key, square] of squares) square.wanted = wanted.has(key);
      queue.next();
      tidy();
      choose(level);
      place();
    }

    function load(key, square) {
      const image = new Image();
      Object.assign(square, {image, state: "loading"});
      squares.set(key, square);
      image.alt = "";
      image.draggable = false;
      image.decoding = "async";
      // Pictures from aeroplanes lie on top; where two countries meet, the later one of the list.
      const over = sources[square.name].boxes.length;
      image.style.zIndex = square.z + (over ? 20 * (1 + Object.keys(sources).indexOf(square.name)) : 0);
      let done = () => {};
      image.addEventListener("load", () => {
        done();
        square.state = "there";
        image.classList.add("is-there");
        box.classList.add("has-ground");
        tidy();
      });
      image.addEventListener("error", () => {
        done();
        square.state = "missing";
        image.remove();
        tidy();
      });
      put(square);
      holder.append(image);
      queue.add(finished => {
        if (squares.get(key) !== square) return false; // moved away in the meantime
        done = () => { done = () => {}; finished(); };
        square.stop = () => { image.src = ""; done(); };
        image.src = "/gotha/demo/tiles/" + key + ".jpg";
        return true;
      });
    }

    // What is no longer in view stays until everything that is has come.
    function tidy() {
      const all = [...squares];
      const busy = all.some(([, square]) => square.wanted && square.state === "loading");
      for (const [key, square] of all) {
        const other = !square.wanted && (!busy || square.state === "loading"
          || (square.name === "streets") !== (layer === "streets"));
        if (!other) continue;
        square.image.remove();
        squares.delete(key);
        if (square.state === "loading") square.stop?.();
      }
      const shown = new Set([...squares.values()]
        .filter(square => square.state === "there" && square.wanted).map(square => square.name));
      // The one that shows most detail first: a narrow map cuts the line off.
      const near = name => sources[name].boxes.length;
      const links = [...shown].sort((one, other) => near(other) - near(one)).map(name => {
        const link = node("a", "", sources[name].credit);
        Object.assign(link, {href: sources[name].href, title: sources[name].credit, target: "_blank", rel: "noopener noreferrer"});
        return link;
      });
      credit.replaceChildren(...links);
    }

    // Which names a picture from above gets: countries first, then the largest cities.
    function choose(level) {
      labels = [];
      names.classList.toggle("is-near", level > 8);
      if (layer === "streets" && box.classList.contains("has-ground")) return;
      if (named && level < 8) {
        for (const land of lands) {
          const text = land.properties.name;
          if (land.wide * view.size > text.length * 9) labels.push({at: land.at, text, land: true});
        }
      }
      const most = level < 4 ? 0 : level < 6 ? 2 : level < 7 ? 6 : level < 8 ? 20 : Infinity;
      for (const [text, lat, lon, rank] of most ? cities || [] : []) {
        if (rank >= most) break;
        labels.push({at: unit([lon, lat]), text});
      }
    }

    function place() {
      if (!view) return;
      for (const square of squares.values()) put(square);
      for (const path of drawn) {
        path.setAttribute("transform", `translate(${view.left} ${view.top}) scale(${view.size / ATLAS})`);
      }
      const taken = avoid().slice();
      const shown = [];
      for (const {at, text, land} of labels) {
        const [x, y] = [view.left + at[0] * view.size, view.top + at[1] * view.size];
        if (x < 0 || y < 12 || x > box.clientWidth || y > box.clientHeight - 26) continue;
        const half = text.length * (land ? 4.4 : 3.5) + 6;
        if (x < half || x + half > box.clientWidth) continue;
        // The name of a city may move aside for the mark of a place in it.
        for (const aside of land ? [0] : [0, 19, -19]) {
          const own = [x - half, y + aside - 10, x + half, y + aside + 10];
          if (taken.some(one => own[0] < one[2] && own[2] > one[0] && own[1] < one[3] && own[3] > one[1])) continue;
          taken.push(own);
          shown.push({x, y: y + aside, text, land});
          break;
        }
      }
      d3.select(words).selectAll("text").data(shown, one => `${one.text}|${one.land}`).join("text")
        .attr("class", one => (one.land ? "is-land" : null))
        .attr("x", one => one.x).attr("y", one => one.y).attr("dy", ".32em").text(one => one.text);
    }

    dress();
    countries().then(features => {
      lands = features.slice().sort((one, other) => other.wide - one.wide);
      const path = d3.geoPath(d3.geoMercator().scale(ATLAS / (2 * Math.PI)).translate([ATLAS / 2, ATLAS / 2]));
      drawn[0].setAttribute("d", path({type: "FeatureCollection", features}));
      drawn[1].setAttribute("d", path(features.borders));
      refresh();
    });
    cities ||= [];
    if (!cities.length) read("/map/cities.json").then(all => { cities = all; refresh(); });

    return {
      // The world lies here now. Squares come a moment later, so that a quick move asks for few.
      draw(left, top, size) {
        const first = !view;
        view = {left, top, size};
        place();
        if (first) refresh();
        else waiting ||= setTimeout(refresh, 120);
      },
      names: () => place(),
      // How near a place can be shown sharply. Streets are sharp everywhere, and with nothing
      // chosen yet they come where there is no picture from so near.
      reach([lon, lat], zoom) {
        const seen = Object.values(sources).some(({boxes, to}) => to >= zoom && boxes.some(
          ([west, south, east, north]) => lon > west && lon < east && lat > south && lat < north));
        if (zoom <= sources.satellite.to + 1 || seen) return zoom;
        if (!remembered()) { layer = "streets"; dress(); }
        return layer === "streets" ? zoom : sources.satellite.to + 1;
      },
    };
  }

  // A map of its own. `paint` draws on it whenever it moves, with `map.at` for the places.
  function create(box, paint, {avoid, back = "Show all"} = {}) {
    let view = d3.zoomIdentity;
    let [width, height] = [0, 0];
    let entered = false; // the wheel scrolls the page until the map was clicked
    let first = null; // what "Show all" goes back to

    const controls = node("div", "ground-controls");
    const steps = node("div", "ground-steps");
    const button = (text, label, action) => {
      const made = node("button", "small secondary", text);
      made.type = "button";
      made.setAttribute("aria-label", label);
      made.addEventListener("click", action);
      steps.append(made);
    };
    controls.append(steps);
    box.append(controls);
    const ground = under(box, {avoid, controls});
    const chosen = d3.select(box);
    const zoom = d3.zoom()
      .filter(event => {
        if (event.target.closest(".ground-controls, .ground-credit")) return false;
        if (event.type === "wheel") return entered || event.ctrlKey || event.metaKey;
        if (event.type === "touchstart") return event.touches.length > 1;
        return !event.ctrlKey && !event.button;
      })
      .on("zoom", event => { view = event.transform; draw(); });
    chosen.call(zoom);
    box.addEventListener("pointerdown", () => { entered = true; });
    box.addEventListener("pointerleave", () => { entered = false; });
    const by = factor => (still.matches ? chosen : chosen.transition().duration(260)).call(zoom.scaleBy, factor);
    button("+", "Zoom in", () => by(2));
    button("−", "Zoom out", () => by(.5));
    button(back, back, () => { if (first) map.fit(...first); });

    function draw() {
      ground.draw(view.x, view.y, view.k * width);
      paint(map);
      ground.names();
    }

    function measure() {
      const [wide, high] = [box.clientWidth, box.clientHeight];
      if (!wide || (wide === width && high === height)) return;
      [width, height] = [wide, high];
      zoom.extent([[0, 0], [width, height]]).translateExtent([[0, 0], [width, width]])
        .scaleExtent([Math.max(1, height / width), SIZE * 2 ** 18 / width]);
      if (first) map.fit(...first);
    }

    const map = {
      reach: ground.reach,
      get width() { return width; },
      get height() { return height; },
      at(place) {
        const [x, y] = unit(place);
        return [view.applyX(x * width), view.applyY(y * width)];
      },
      // Shows all these places, never nearer than the zoom `most` of a square.
      fit(places, {most = 5, sides = [60, 60, 60, 60]} = {}) {
        first = [places, {most, sides}];
        if (!width || !places.length) return;
        const [top, right, bottom, left] = sides;
        const spots = places.map(place => unit(place).map(value => value * width));
        const [[x0, x1], [y0, y1]] = [d3.extent(spots, spot => spot[0]), d3.extent(spots, spot => spot[1])];
        const [least, limit] = zoom.scaleExtent();
        const scale = Math.max(least, Math.min(limit, SIZE * 2 ** most / width,
          (width - left - right) / (x1 - x0 || 1e-9), (height - top - bottom) / (y1 - y0 || 1e-9)));
        const target = d3.zoomIdentity
          .translate((width + left - right) / 2, (height + top - bottom) / 2)
          .scale(scale).translate(-(x0 + x1) / 2, -(y0 + y1) / 2);
        chosen.call(zoom.transform, zoom.constrain()(target, zoom.extent()(), zoom.translateExtent()));
      },
    };
    measure();
    new ResizeObserver(measure).observe(box);
    return map;
  }

  // One place with a dot, such as where a photo was taken. `box.show(lat, lon, zoom)` moves it.
  function single(box) {
    const dot = box.appendChild(node("i", "place-dot"));
    let spot = null;
    let own = [];
    const map = create(box, now => {
      if (!spot) return;
      const [x, y] = now.at(spot);
      dot.style.transform = `translate(${x}px, ${y}px)`;
      own = [[x - 9, y - 9, x + 9, y + 9]];
    }, {avoid: () => own, back: "Reset"});
    box.show = (lat, lon, zoom) => {
      spot = [Number(lon), Number(lat)];
      map.fit([spot], {most: map.reach(spot, Number(zoom))});
    };
    const {lat, lon, country} = box.dataset;
    if (lat) box.show(lat, lon, box.dataset.zoom || 11);
    else if (country) {
      dot.hidden = true;
      countries().then(all => {
        const found = all.find(one => one.id === country);
        if (found) map.fit([found.middle], {most: 5.5});
      });
    }
  }

  return {countries, create, single, under, unit};
})();
// At once, because the scripts after this one use these maps.
for (const box of document.querySelectorAll(".place-map")) RealMap.single(box);
