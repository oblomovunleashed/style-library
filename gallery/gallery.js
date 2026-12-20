/* The plain script and its data work offline, including from a local file. */
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  };
  function button(text, cls, fn, label) {
    const b = el("button", cls, text);
    b.onclick = fn;
    if (label) b.setAttribute("aria-label", label);
    return b;
  }
  function link(text, href, cls, newTab = false) {
    const a = el("a", cls, text);
    a.href = href;
    if (newTab) {
      a.target = "_blank";
      a.rel = "noopener";
    }
    return a;
  }
  const cap = s => s[0].toUpperCase() + s.slice(1);
  const pin = c => c.id + "@" + c.version;
  const path = c => "styles/" + c.id + "/";
  const studyNames = Object.keys(catalogue[0].studies);
  const byID = new Map(catalogue.map(c => [c.id, c]));
  const covers = Array.from($("families").querySelectorAll("button"));
  const families = covers.map(b => b.dataset.look);
  const looks = c => c.browse.looks.length ? c.browse.looks : [c.medium];
  const primary = c => looks(c)[0];
  const displayName = name => name.replaceAll(" and ", " & ");
  const slug = name => name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-$/, "");
  const techniques = typeof techniqueIndex === "undefined" ? {} : techniqueIndex;
  const techniquesFor = name => techniques[name] || [];
  let family = "", technique = "";
  const assigned = c => c.browse.techniques?.[family] || "";
  const panel = $("panel");
  let scene = "egret", selected = [], matches = [], active, timer;

  function picture(c, key, full = false, lazy = false) {
    const img = el("img");
    img.alt = c.studies[key].alt;
    img.loading = lazy ? "lazy" : "eager";
    img.src = path(c) + (full ? "" : "thumbs/") + c.studies[key].file;
    return img;
  }

  // Give every direction one home in the full grid, and match either family when filtering.
  const arranged = families.flatMap(name => catalogue.filter(c => primary(c) === name));
  const words = s => s.toLowerCase().normalize("NFKD").replace(/\p{M}/gu, "")
    .replaceAll("colour", "color").split(/[^\p{N}\p{L}]+/u).filter(Boolean);
  const index = new Map(catalogue.map(c => [c, words([
    pin(c), c.name, c.medium, ...looks(c), ...Object.values(c.browse.techniques || {}),
    c.browse.collection, c.browse.chapter, c.browse.movement, ...c.browse.colours,
    c.family, ...c.tags, c.tagline, c.suitable
  ].join(" "))]));

  function tile(c, position) {
    const card = el("article");
    const a = link("", "#" + c.id + "/" + scene, "cover");
    const meta = el("div", "meta");
    const title = el("div");
    title.append(el("h2", "", c.name), el("p", "", c.family));
    const swatches = el("div", "swatches");
    for (const p of c.palette) {
      const dot = el("i");
      dot.style.backgroundColor = p.hex;
      dot.title = p.name + " " + p.hex;
      swatches.append(dot);
    }
    meta.append(title, swatches);
    a.append(picture(c, scene, false, position >= 6), meta);
    const mark = button("+", "mark", () => toggle(c));
    mark.dataset.id = c.id;
    card.append(a, mark);
    return card;
  }

  const categories = ["movement", "colours", "collection", "chapter"];
  const reset = () => {
    $("query").value = "";
    for (const k of categories) $(k).value = "";
  };
  const labels = {
    collection:"Any theme",chapter:"All chapters",
    movement:"Any movement",colours:"Any colour"
  };
  const has = (c,k,v) => !v || (Array.isArray(c.browse[k]) ? c.browse[k].includes(v) : c.browse[k] === v);
  const values = Object.fromEntries(categories.map(k => [k,
    [...new Set(catalogue.flatMap(c => c.browse[k]).filter(Boolean))].sort()]));
  for (const key of categories) {
    for (const val of values[key]) $(key).add(new Option(val,val));
    $(key).onchange = () => {
      if (key === "collection") $("chapter").value = "";
      refresh();
    };
  }
  function refine(open) {
    $("facets").hidden = !open;
    $("refine").setAttribute("aria-expanded", open);
    $("refine").querySelector("span").textContent = open ? "−" : "+";
  }
  $("refine").onclick = () => refine($("facets").hidden);
  for (const b of covers) {
    b.onclick = () => {
      family = b.dataset.look;
      technique = "";
      refresh();
      $("back").focus();
    };
  }
  $("back").onclick = () => {
    const previous = covers[families.indexOf(family)];
    family = "";
    technique = "";
    $("index").open = true;
    refresh();
    if (previous.disabled) $("index").querySelector("summary").focus();
    else previous.focus();
  };
  $("backToFamily").onclick = () => {
    const previous = technique;
    technique = "";
    refresh();
    const b = Array.from($("techniques").children).find(tile => tile.dataset.technique === previous);
    (b && !b.disabled ? b : $("back")).focus();
  };
  $("browseAll").onclick = () => {
    $("allInFamily").focus({preventScroll:true});
    $("allInFamily").scrollIntoView({block:"start"});
  };
  function renderTechniques(pool) {
    const list = techniquesFor(family);
    const chosen = list.find(entry => entry.name === technique);
    $("backToFamily").hidden = !chosen;
    $("backToFamily").textContent = displayName(family);
    $("techniqueNote").hidden = !chosen;
    $("techniqueNote").textContent = chosen?.note || "";
    const board = $("techniques");
    board.replaceChildren();
    const members = family ? pool.filter(c => looks(c).includes(family)) : [];
    if (!chosen && members.length) {
      for (const entry of list) {
        const items = members.filter(c => assigned(c) === entry.name);
        const cover = items.find(c => c.id === entry.cover) || items[0] || byID.get(entry.cover);
        if (!cover) continue;
        const b = button("", "", () => {
          technique = entry.name;
          refresh();
          $("backToFamily").focus();
        });
        b.dataset.technique = entry.name;
        b.disabled = !items.length;
        const img = picture(cover, scene);
        img.alt = "";
        const name = el("span", "", displayName(entry.name));
        name.append(el("small", "", String(items.length)));
        b.append(img, name, el("em", "cue", entry.note));
        board.append(b);
      }
    }
    const show = board.children.length > 0;
    $("techniqueShelf").hidden = !show;
    $("allInFamily").hidden = !show;
    if (show) {
      const count = members.length + (members.length === 1 ? " style" : " styles");
      $("browseAll").textContent = "See all " + count + " ↓";
      $("allInFamily").textContent = displayName(family) + " · " + count;
    }
  }
  function renderFamilies(pool) {
    $("index").hidden = !!family;
    $("familyTitle").parentElement.hidden = !family;
    $("familyTitle").textContent = displayName(technique || family);
    $("sort").options[0].textContent = family ? "Primary first" : "By style family";
    renderTechniques(pool);
    if (family) return;
    for (const b of covers) {
      const items = pool.filter(c => looks(c).includes(b.dataset.look));
      const preferred = byID.get(b.dataset.cover);
      const cover = items.includes(preferred) ? preferred : items[0] || preferred;
      const img = b.querySelector("img");
      const src = path(cover) + "thumbs/" + cover.studies[scene].file;
      if (img.getAttribute("src") !== src) img.src = src;
      b.disabled = !items.length;
      b.querySelector("small").textContent = items.length;
    }
  }
  function renderGrid() {
    const grouped = $("sort").value === "family";
    const grid = $("grid");
    grid.replaceChildren();
    let previous;
    for (const [i,c] of matches.entries()) {
      const label = family ? (primary(c) === family ? "" : "Secondary matches") : primary(c);
      if (grouped && label && label !== previous) {
        const heading = el("h2", "division", displayName(label));
        if (!family) {
          const n = matches.filter(v => primary(v) === label).length;
          heading.append(el("small", "", n + (n === 1 ? " primary style" : " primary styles")));
        }
        grid.append(heading);
      }
      previous = label;
      grid.append(tile(c, i));
    }
  }
  function refresh(writeLink = true) {
    const terms = words($("query").value);
    const order = $("sort").value === "az" ? catalogue : arranged;
    const found = order.filter(c => terms.every(t => index.get(c).some(word => word.startsWith(t))));
    const accepts = (c,skip) => categories.every(k => k === skip || (skip === "collection" && k === "chapter") ||
      has(c,k,$(k).value));
    renderFamilies(found.filter(c => accepts(c)));
    const pool = family ? found.filter(c =>
      looks(c).includes(family) && (!technique || assigned(c) === technique)) : found;
    for (const k of categories) {
      const field = $(k), chosen = field.value;
      const available = pool.filter(c => accepts(c,k));
      field.hidden = k === "chapter" && !$("collection").value;
      const options = [new Option(labels[k]+" · "+available.length, "", false, !chosen)];
      for (const val of values[k]) {
        if (k === "chapter" && !catalogue.some(c => has(c,"collection",$("collection").value) && has(c,k,val))) continue;
        const n = available.filter(c => has(c,k,val)).length;
        const opt = new Option(displayName(val)+" · "+n, val, false, val === chosen);
        opt.disabled = !n && val !== chosen;
        options.push(opt);
      }
      field.replaceChildren(...options);
      field.classList.toggle("chosen",!!chosen);
    }
    matches = pool.filter(c => accepts(c));
    if (family && $("sort").value === "family") {
      matches.sort((a,b) => Number(primary(b) === family) - Number(primary(a) === family));
    }
    const count = matches.length;
    const message = count ? count + (count === 1 ? " style" : " styles") : "No matching styles";
    const filters = categories.map(k => $(k).value).filter(Boolean);
    $("refine").classList.toggle("chosen", filters.length > 0);
    $("familyCount").textContent = message;
    $("results").textContent = [...filters.map(displayName), ...(!family ? [message] : [])].join(" · ");
    $("results").parentElement.hidden = !filters.length && !terms.length;
    $("announce").textContent = [family, technique, message].filter(Boolean).join(" · ");
    renderGrid();
    for (const b of $("scenes").children) b.setAttribute("aria-pressed", b.dataset.key === scene);
    renderSelection();
    if (writeLink) syncBrowseLink();
  }
  function toggle(c) {
    selected = selected.includes(c) ? selected.filter(x => x !== c) : [...selected.slice(-1), c];
    renderSelection();
    $("announce").textContent = selected.length ? "Selected " + selected.map(c => c.name).join(" and ") : "Selection cleared";
  }

  function renderSelection() {
    for (const b of document.querySelectorAll(".mark")) {
      const c = byID.get(b.dataset.id);
      const picked = selected.includes(c);
      b.textContent = picked ? "✓" : "+";
      b.setAttribute("aria-pressed", picked);
      b.title = (picked ? "Remove " : "Select ") + c.name + (picked ? " from comparison" : " for comparison");
      b.setAttribute("aria-label", b.title);
    }
    $("count").textContent = selected.length || "";
    $("picked").replaceChildren(...selected.map(c => {
      const b = button(c.name + " ×", "", () => toggle(c), "Remove " + c.name);
      b.prepend(picture(c, scene));
      return b;
    }));
    $("picked").parentElement.hidden = !selected.length;
  }

  function brief(look, motion = look) {
    const rules = obj => Object.entries(obj).map(([k, v]) => cap(k) + " — " + v);
    return [
      "Apply these directions to my own subject. Keep the examples' characters, props and staging out of the new scene.",
      "", "Look — " + look.name + " (" + pin(look) + ")",
      "Suggested palette — " + look.palette.map(p => p.name + " " + p.hex).join(", "),
      ...rules(look.look), "", "Proposed movement — " + motion.name + " (" + pin(motion) + ")",
      ...rules(motion.motion),
      ...(look === motion ? [] : ["Borrow only the action, camera and rhythm from the second style. Use the first style's materials and palette throughout."]),
      "", "Avoid", ...look.avoid.map(a => "- " + a), "", "Style check — " + look.test,
      "Compare the widest view and a close detail. Keep edges, shading, colour accents and texture consistent."
    ].join("\n");
  }

  function feedback(message) {
    clearTimeout(timer);
    $("feedback").textContent = message;
    timer = setTimeout(() => { $("feedback").textContent = ""; }, 2400);
  }

  async function copy(value, message) {
    panel.querySelector(".manual")?.remove();
    try {
      await navigator.clipboard.writeText(value);
      feedback(message);
    } catch {
      const field = el("textarea", "manual");
      field.readOnly = true;
      field.setAttribute("aria-label", "Copy this selection");
      field.value = value;
      $("inside").append(field);
      field.focus();
      field.select();
      feedback("Press ⌘C or Ctrl+C to copy");
    }
  }

  function palette(c) {
    const row = el("div", "palette");
    for (const p of c.palette) {
      const b = button(p.hex, "", () => copy(p.hex, p.hex + " copied"), "Copy " + p.name + " " + p.hex);
      b.title = p.name + " · Copy colour";
      const colour = el("span");
      colour.style.backgroundColor = p.hex;
      b.prepend(colour);
      row.append(b);
    }
    return row;
  }

  function directions(c, info) {
    info.append(el("h3", "", "Palette"), palette(c), el("h3", "", "Best for"), el("p", "", c.suitable));
    for (const [heading, obj] of [["Look", c.look], ["Proposed movement", c.motion]]) {
      info.append(el("h3", "", heading));
      for (const [key, value] of Object.entries(obj)) {
        const p = el("p");
        p.append(el("strong", "", cap(key)), " — ", value);
        info.append(p);
      }
    }
    const avoid = el("ul");
    avoid.append(...c.avoid.map(a => el("li", "", a)));
    info.append(el("h3", "", "Avoid"), avoid, el("h3", "", "Style check"), el("p", "", c.test));
  }

  function show(title, content, card = null, narrow = false) {
    active = card;
    $("modalName").textContent = title;
    $("arrows").hidden = !card || matches.length < 2;
    $("feedback").textContent = "";
    panel.classList.toggle("narrow", narrow);
    $("inside").replaceChildren(content);
    if (!panel.open) panel.showModal();
    panel.scrollTop = 0;
  }
  function updateHash(value = "") {
    if (location.hash.slice(1) === value) return;
    try { history.replaceState(null, "", value ? "#" + value : location.href.split("#")[0]); }
    catch { /* Local viewers may disallow changes to file URLs. */ }
  }
  function syncBrowseLink() {
    const params = new URLSearchParams();
    const games = $("collection").value === "Video Games";
    if (family) params.set("looks", slug(family));
    if (technique) params.set("technique", slug(technique));
    for (const k of categories) {
      if ($(k).value && !(k === "collection" && games)) params.set(k, slug($(k).value));
    }
    if ($("query").value.trim()) params.set("q", $("query").value.trim());
    if ($("sort").value === "az") params.set("sort", "az");
    const route = games ? "games/" + scene : scene === "egret" && !params.size ? "" : scene;
    updateHash(route + (params.size ? "?" + params : ""));
  }
  function detail(c, key) {
    const layout = el("div", "detail");
    const artwork = el("div", "artwork");
    const hero = link("", "", "hero", true);
    const label = el("div", "imageBar");
    const thumbs = el("div", "thumbs");
    function choose(study) {
      hero.href = path(c) + c.studies[study].file;
      hero.replaceChildren(picture(c, study, true));
      label.replaceChildren(el("span", "", cap(study)), link("Full size ↗", hero.href, "", true));
      for (const b of thumbs.children) b.setAttribute("aria-pressed", b.dataset.key === study);
      artwork.dataset.key = study;
      updateHash(c.id + "/" + study);
    }
    for (const study of studyNames) {
      const b = button(cap(study), "thumb", () => choose(study), cap(study));
      b.prepend(picture(c, study));
      b.dataset.key = study;
      thumbs.append(b);
    }
    choose(key);
    artwork.append(hero, label, thumbs);
    const info = el("div", "info");
    const actions = el("div", "actions");
    actions.append(button("Copy brief", "primary", () => copy(brief(c), "Art direction copied")),
      button("Compare", "secondary", () => compare(c, artwork.dataset.key)),
      link("JSON ↗", path(c) + "style.json", "", true));
    info.append(el("div", "kicker", pin(c)), el("h2", "", c.name), el("p", "lead", c.tagline), actions);
    directions(c, info);
    layout.append(artwork, info);
    const context = looks(c).includes(family) ? family : primary(c);
    show([context, c.browse.techniques?.[context], c.family].filter(Boolean).join("  /  "), layout, c);
  }

  function compare(first = selected[0] || matches[0] || arranged[0], key = scene) {
    const others = [...selected, ...matches, ...arranged];
    const pair = [first, others.find(c => c !== first)];
    const container = el("div");
    const bar = el("div", "topline");
    const actions = el("div", "actions");
    const study = el("select");
    study.setAttribute("aria-label", "Compare study");
    for (const s of studyNames) study.add(new Option(cap(s), s));
    study.value = key;
    study.onchange = () => renderPair();
    actions.append(study, button("Swap roles", "secondary", () => {
      pair.reverse();
      renderPair();
    }), button("Copy combined brief", "primary", () => copy(brief(...pair), "Combined brief copied")));
    bar.append(el("h2", "compareTitle", "Side by side"), actions);
    const columns = el("div", "pair");
    function renderPair() {
      columns.replaceChildren(...pair.map((c, i) => {
        const col = el("div", "info");
        const select = el("select");
        const role = i === 0 ? "Look" : "Movement";
        select.setAttribute("aria-label", role + " style");
        for (const item of catalogue) select.add(new Option(item.name, item.id));
        select.value = c.id;
        select.onchange = () => {
          const chosen = byID.get(select.value);
          if (pair.includes(chosen)) pair.reverse();
          else pair[i] = chosen;
          renderPair();
          columns.children[i].querySelector("select").focus({preventScroll:true});
        };
        const image = link("", "#" + c.id + "/" + study.value);
        image.append(picture(c, study.value, true));
        col.append(el("div", "kicker", role + "  /  " + pin(c)), select, image,
          el("p", "lead", c.tagline), button("Copy this style", "secondary", () => copy(brief(c), c.name + " copied")));
        directions(c, col);
        return col;
      }));
      panel.scrollTop = 0;
    }
    container.append(bar, columns);
    renderPair();
    updateHash();
    show("Compare styles", container);
  }

  function guide() {
    const body = el("div", "guide");
    body.append(el("h2", "", "Work with an agent"),
      el("h3", "", "1. Pick a direction"),
      el("p", "", "Choose a style family, then a technique, or scroll down to see the whole family. Switch scenes to compare how each handles a face, a crowd or a change of scale. Filters narrow the selection by movement, colour or theme. Use the + on two images to compare them."),
      el("h3", "", "2. Give it a new subject"),
      el("p", "", "Open a style and choose Copy brief. Paste it into your agent with a description of the new scene. Attach two studies at different scales if it accepts images."),
      el("pre", "", "A conductor hears a wrong note. Show the instant she notices, first from the back row and then in close-up."),
      el("h3", "", "3. Check the result"),
      el("p", "", "Compare both outputs with the studies. Look for changes in line, light, texture and colour. Ask for the smallest correction that restores the match."),
      el("h3", "", "For agents with folder access"),
      el("p", "", "Start with AGENTS.md. Each style has a JSON card, a description and five images. You can also prepare a brief locally with Python."),
      el("pre", "", "python3 library.py brief black-and-bone@v002"),
      link("Agent instructions ↗", "AGENTS.md", "", true), "   ·   ", link("Catalogue ↗", "CATALOG.md", "", true));
    show("Agent guide", body, null, true);
  }

  function step(delta) {
    if (!active || matches.length < 2) return;
    const i = matches.indexOf(active);
    detail(matches[(i + delta + matches.length) % matches.length], panel.querySelector(".artwork").dataset.key);
  }
  function route() {
    const [path, query] = location.hash.slice(1).split("?");
    const [id, key] = path.split("/");
    if (byID.has(id)) {
      detail(byID.get(id), studyNames.includes(key) ? key : scene);
      return;
    }
    if (panel.open) panel.close();
    if (id === "top") return;
    const params = new URLSearchParams(query);
    const study = id === "games" ? key : id;
    scene = studyNames.includes(study) ? study : "egret";
    family = families.find(name => slug(name) === params.get("looks")) || "";
    technique = techniquesFor(family).find(entry => slug(entry.name) === params.get("technique"))?.name || "";
    $("query").value = params.get("q") || "";
    $("sort").value = params.get("sort") === "az" ? "az" : "family";
    for (const k of categories) {
      const chosen = k === "collection" && id === "games" ? "video-games" : params.get(k);
      const value = values[k].find(v => slug(v) === chosen) || "";
      if (k === "chapter" && (!$("collection").value ||
          !catalogue.some(c => c.browse.collection === $("collection").value && c.browse.chapter === value))) {
        $("chapter").value = "";
      } else {
        if (value && !Array.from($(k).options).some(o => o.value === value)) $(k).add(new Option(value,value));
        $(k).value = value;
      }
    }
    const filtered = categories.some(k => $(k).value);
    refine(filtered);
    $("index").open = !filtered && !$("query").value;
    refresh();
  }

  $("ways").textContent = catalogue.length + " ways.";
  $("size").textContent = (catalogue.length * studyNames.length).toLocaleString("en");
  $("summary").textContent = catalogue.length + " styles  ·  " + studyNames.length + " studies each";
  for (const key of studyNames) {
    const b = button(cap(key), "", () => { scene = key; refresh(); });
    b.dataset.key = key;
    $("scenes").append(b);
  }
  $("query").oninput = () => {
    $("index").open = !$("query").value.trim();
    refresh();
  };
  $("sort").onchange = () => refresh();
  $("clear").onclick = () => {
    reset();
    $("index").open = true;
    refresh();
    $("query").focus();
  };
  $("unpick").onclick = () => { selected = []; renderSelection(); };
  $("guide").onclick = guide;
  $("compare").onclick = $("review").onclick = () => compare();
  $("close").onclick = () => panel.close();
  $("prev").onclick = () => step(-1);
  $("next").onclick = () => step(1);
  panel.onkeydown = event => {
    if (event.target.matches("select,input,textarea")) return;
    if (event.key === "ArrowLeft") step(-1);
    if (event.key === "ArrowRight") step(1);
  };
  panel.onclick = event => { if (event.target === panel) panel.close(); };
  panel.onclose = () => {
    active = null;
    if (!panel.open) syncBrowseLink();
  };
  window.addEventListener("hashchange", route);
  if (location.hash === "#top" || byID.has(location.hash.slice(1).split("/")[0])) refresh(false);
  route();
})();
