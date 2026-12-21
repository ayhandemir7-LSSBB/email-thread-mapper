// UI shared by the local app and Render. User-provided strings go through esc().
const art = {
  split:
    '<path d="M12 3v6m0 0H4v7m8-7h8v7m-8-7v7"/><circle cx="4" cy="18" r="2"/><circle cx="12" cy="18" r="2"/><circle cx="20" cy="18" r="2"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
  queue: '<path d="m4 6 2 2 3-4m-5 9 2 2 3-4m3-5h8m-8 7h8M5 20h15"/>',
  owner: '<circle cx="12" cy="7" r="3.7"/><path d="M4.5 21v-2a7.5 6 0 0 1 15 0v2"/>',
  blocked: '<path d="M8 3h8l5 5v8l-5 5H8l-5-5V8Z M8 12h8"/>',
  waiting: '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
  decided: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
  unknown: '<circle cx="12" cy="12" r="9"/><path d="M9 10a3 3 0 1 1 4.3 2.7Q12 13 12 14m0 3h.01"/>',
  search: '<circle cx="10.5" cy="10.5" r="6.8"/><path d="m16 16 5 5"/>',
  heart:
    '<path d="M20 5.8a5.3 5.3 0 0 0-8 .5 5.3 5.3 0 0 0-8-.5c-4.1 4.1.1 9.6 8 15 7.9-5.4 12.1-10.9 8-15Z"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  right: '<path d="M5 12h14m-6-6 6 6-6 6"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  book: '<path d="M4 5c4-1 6-.6 8 1 2-1.6 4-2 8-1v14c-4-1-6-.6-8 1-2-1.6-4-2-8-1Zm8 1v14"/>',
  pin: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>',
  arrow: '<path d="m10 5-7 7 7 7m-7-7h17"/>',
  more: '<path d="M5 12h.2M12 12h.2M19 12h.2" stroke-width="4"/>',
};
function icon(name, size = 18) {
  return (
    '<svg class="glyph" width="' +
    size +
    '" height="' +
    size +
    '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.85" aria-hidden="true">' +
    art[name] +
    "</svg>"
  );
}
const smallerMotion = () =>
  !window.matchMedia || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const caseTitles = { harbour: "Harbour Road", quay: "North Quay", cedar: "Cedar Depot" };
const exampleKey = () => {
  const key = publicDemo && new URLSearchParams(window.location.search).get("example");
  return Object.hasOwn(caseTitles, key) ? key : null;
};
let stopLoading = null,
  activeView = "flow",
  scrollCleanup = null,
  actionOrigin = null;
let favourites = new Set(),
  onlySaved = false,
  openOnly = false,
  searchText = "";
function resetView() {
  observer?.disconnect();
  stopLoading?.();
  scrollCleanup?.();
  favourites = new Set();
  onlySaved = openOnly = false;
  searchText = "";
  activeView = "flow";
  actionOrigin = null;
  stage.hidden = false;
}
function loader(payload, token) {
  const mapping = payload.op !== "preview";
  const first =
    payload.op === "analyse"
      ? "Waiting for OpenAI and checking source quotes"
      : payload.op === "demo"
        ? "Opening the hand-mapped example"
        : payload.op === "example"
          ? "Loading the fictional conversation"
          : payload.op === "quick"
            ? "Reading the reviewed timeline"
            : payload.kind === "sample"
              ? "Reading the sample PDF and ordering replies"
              : payload.kind === "text"
                ? "Separating replies and sorting dates"
                : "Reading the file and sorting messages";
  const steps = mapping
    ? [
        [first, "mail"],
        ["Drawing topic branches", "split"],
        ["Marking blockers and decisions", "blocked"],
        ["Linking owners to evidence", "owner"],
        ["Scoring impact and urgency", "queue"],
      ]
    : [
        [first, "mail"],
        ["Preparing the timeline for review", "queue"],
      ];
  const started = Date.now();
  const origin = actionOrigin;
  actionOrigin = null;
  stage.hidden = true;
  notice.hidden = false;
  notice.className = "building";
  notice.innerHTML =
    '<div class="work-head"><b>' +
    (mapping ? "Building your map" : "Reading the thread") +
    '</b><span role="timer" aria-live="off">0s</span></div><div class="sketch" aria-hidden="true"></div><ol>' +
    steps
      .map(
        ([name, shape]) =>
          "<li><span>" + icon(shape) + "</span><div>" + name + "<small></small></div></li>",
      )
      .join("") +
    '</ol><div class="meter"><i></i></div>';
  if (window.scrollY > 10) window.scrollTo(0, 0);
  const items = Array.from(notice.querySelectorAll("li")),
    sketch = notice.querySelector(".sketch");
  const timer = notice.querySelector("[role=timer]");
  const clock = setInterval(() => {
    timer.textContent = Math.floor((Date.now() - started) / 1000) + "s";
  }, 1000);
  function close() {
    clearInterval(clock);
    if (stopLoading !== close) return;

    notice.hidden = true;
    notice.className = "";
    notice.replaceChildren();
    stage.hidden = false;
    stopLoading = null;
  }
  stopLoading = close;
  function paint(step, detail = "", rows = []) {
    if (token !== generation) return;
    items.forEach((item, i) => {
      item.className = i < step ? "finished" : i === step ? "current" : "";
      if (i < step) item.firstChild.innerHTML = icon("check");
    });
    items[step].querySelector("small").textContent = detail;
    notice.querySelector(".meter i").style.transform = "scaleX(" + (step + 1) / steps.length + ")";
    const n = step && mapping ? Math.min(6, rows.length) : 0;
    let diagram =
      '<rect x="115" y="3" width="70" height="26" rx="9" fill="#163875"/><path d="M133 12h34m-25 7h16" stroke="white" stroke-width="2.6" stroke-linecap="round"/>';
    const inks = { Blocked: "#c63449", Waiting: "#b66905", Decided: "#058166", Unknown: "#7887a1" };
    if (!n)
      diagram +=
        '<path d="M150 31v51" stroke="#7996C4" stroke-width="3"/>' +
        [44, 64, 84]
          .map(
            (y) =>
              '<circle cx="150" cy="' +
              y +
              '" r="6" fill="white" stroke="#3373d5" stroke-width="3"/>',
          )
          .join("");
    for (let i = 0; i < n; i++) {
      const x = ((i + 0.5) * 300) / n,
        color = step > 1 ? inks[rows[i].status] : "#407bd7";
      diagram +=
        '<path d="M150 29 V36 C150 52 ' +
        x +
        " 33 " +
        x +
        ' 56 V68" fill="none" stroke="' +
        color +
        '" stroke-width="2.7"/><circle r="6" cx="' +
        x +
        '" cy="67" fill="' +
        color +
        '"/>';
      if (step > 2 && rows[i].owner)
        diagram +=
          '<circle cx="' +
          x +
          '" cy="83" r="3.5" fill="#244069"/><path d="M' +
          (x - 6) +
          ' 94q6 -10 12 0" stroke="#244069" stroke-width="2.5" fill="none"/>';
    }
    sketch.innerHTML = '<svg viewBox="0 0 300 98">' + diagram + "</svg>";
  }
  paint(0);
  if (origin && !smallerMotion() && notice.animate) {
    const meter = notice.querySelector(".meter");
    const rect = meter.getBoundingClientRect();
    meter.animate(
      [
        {
          transform:
            "translate(" +
            (origin.x - rect.x) +
            "px," +
            (origin.y - rect.y) +
            "px) scale(" +
            origin.width / rect.width +
            ",5)",
          background: "#174e94",
        },
        { transform: "none" },
      ],
      { duration: 270, easing: "ease-out" },
    );
  }
  return {
    close,
    async phase(index, detail, rows) {
      if (token !== generation) throw new Error("cancelled");
      paint(index, detail, rows);
      if (!smallerMotion() && sketch.animate && !document.hidden) {
        const motion = sketch.animate(
          [
            { opacity: 0.64, transform: "translateY(3px)" },
            { opacity: 1, transform: "none" },
          ],
          { duration: mapping ? 270 : 145, easing: "ease-out" },
        );
        await motion.finished.catch(() => {});
      }
      if (token !== generation) throw new Error("cancelled");
    },
  };
}

async function prepareMap(data, activity) {
  const { thread } = data;
  const quick = !data.brief;
  const groups = quick ? topicGroups(thread) : null;
  const branches = quick ? groups.slice(1) : data.brief.branches;
  await activity.phase(
    1,
    thread.messages.length + " emails · " + branches.length + " branches",
    branches,
  );
  const findings = quick ? groups.map(topicSignal) : null;
  const { decisions, handovers, fromLog } = quick
    ? quickActions(thread, findings)
    : { decisions: data.brief.decisions, handovers: [] };
  const tracks = quick ? findings.slice(1).map((f) => f.track) : branches;
  await activity.phase(
    2,
    tracks.filter((t) => t.status === "Blocked").length + " blocked branches",
    tracks,
  );
  await activity.phase(
    3,
    decisions.filter((d) => d.owner).length + " of " + decisions.length + " decisions with owners",
    tracks,
  );
  const brief = quick ? assembleDraft(thread, findings, decisions) : data.brief;
  const ranked = plan(brief, thread);
  await activity.phase(
    4,
    ranked.open.length + " priorities · " + ranked.done.length + " decided",
    tracks,
  );
  return { ...data, brief, quick, handovers, fromLog };
}

function mapNode(t, index, open) {
  const n = t.message_ids.length;
  const word = t.status.toLowerCase();
  const actions = open.filter((d) => d.track_id === t.id);
  const owner =
    t.owner ||
    (actions.length === 1 && actions[0].owner ? "Action · " + actions[0].owner : "Unassigned");
  return (
    '<button class="branch-node route-' +
    word +
    '" data-branch="' +
    index +
    '" aria-label="' +
    esc([t.title, t.status, owner, n + " emails"].join(", ")) +
    '">' +
    '<span class="stop-symbol">' +
    icon(word, 21) +
    "</span><strong>" +
    esc(t.title) +
    '</strong><span class="node-owner">' +
    esc(owner) +
    '</span><span class="node-state">' +
    esc(t.status) +
    '</span><span class="node-total">' +
    n +
    " email" +
    (n === 1 ? "" : "s") +
    "</span></button>"
  );
}

function treeMarkup(brief, ranked) {
  const { main, branches } = brief,
    { blockers } = ranked;
  const state = blockers.length ? "Blocked" : main.status;
  const title = brief.title === main.title ? "Main conversation" : main.title;
  const results = blockers.length
    ? "Waiting on " + blockers.map((t) => t.title).join(" and ")
    : state === "Blocked"
      ? "Main line blocked"
      : state === "Decided"
        ? "Main decision recorded"
        : "Check remaining decisions";
  return (
    '<section class="tree-card" aria-label="Branching thread map">' +
    '<div class="tree-head"><h2>Thread map</h2>' +
    pill(state) +
    "</div>" +
    '<div class="tree"><svg class="connectors" aria-hidden="true"></svg>' +
    '<button class="main-node" data-branch="0">' +
    icon("split", 21) +
    "<span><b>" +
    esc(title) +
    "</b><small>" +
    main.message_ids.length +
    " main · " +
    branches.length +
    " branches</small></span>" +
    icon("right") +
    "</button>" +
    (branches.length
      ? '<div class="branch-grid" data-count="' +
        branches.length +
        '">' +
        branches.map((t, i) => mapNode(t, i + 1, ranked.open)).join("") +
        "</div>"
      : '<p class="solo">No distinct side topics found. Tap the main conversation to inspect the messages.</p>') +
    '<button class="terminus route-' +
    state.toLowerCase() +
    '" data-branch="0">' +
    icon(state.toLowerCase(), 19) +
    "<b>" +
    esc(results) +
    "</b></button></div>" +
    '<p class="tree-note">' +
    icon("pin", 16) +
    "Tap a branch to see its emails and evidence.</p></section>"
  );
}

// Measure the actual grid after wrapping. A left trunk reaches every row.
// Only unresolved dependencies join the lower collector.
function connectTree() {
  const tree = q(".tree");
  if (!tree || !tree.offsetWidth) return;
  const svg = tree.querySelector("svg.connectors"),
    box = tree.getBoundingClientRect();
  const xy = (node) => {
    const b = node.getBoundingClientRect();
    return { x: b.x - box.x + b.width / 2, top: b.top - box.top, bottom: b.bottom - box.top };
  };
  const top = xy(q(".main-node")),
    end = xy(q(".terminus"));
  const nodes = Array.from(tree.querySelectorAll(".branch-node"), (el, i) => ({
    ...xy(el),
    el,
    t: session.brief.branches[i],
  }));
  const rows = [...new Set(nodes.map((n) => n.top))];
  const multi = rows.length > 1;
  let d = "";
  function path(line, color = "#7994b6", dash = false) {
    d +=
      '<path d="' +
      line +
      '" stroke="' +
      color +
      '" ' +
      (dash ? 'stroke-dasharray="4 4"' : "") +
      "/>";
  }
  if (multi) {
    path("M" + top.x + " " + top.bottom + "v10H6V" + (rows[rows.length - 1] - 16));
  }
  for (const node of nodes) {
    const { x, t } = node;
    const c = window.getComputedStyle(node.el).getPropertyValue("--ink").trim() || "#42658c";

    const y = node.top - 16,
      origin = multi ? 6 : top.x;
    const direction = x > origin ? 1 : -1;
    const r = Math.min(Math.abs(x - origin), 10);
    if (!multi) path("M" + origin + " " + top.bottom + " V" + y);
    if (multi) path("M" + origin + " " + y + " H" + (x - direction * r), "#6580a6");
    path(
      "M" +
        (multi ? x - direction * r : origin) +
        " " +
        y +
        " H" +
        (x - direction * r) +
        " Q" +
        x +
        " " +
        y +
        " " +
        x +
        " " +
        (y + r) +
        " V" +
        (node.top + 3),
      c,
    );
    d +=
      '<circle cx="' +
      x +
      '" cy="' +
      (node.top - 5) +
      '" r="3.2" stroke="' +
      c +
      '" fill="white"/>';
    if (!t.gates_main || t.status === "Decided") continue;
    const target = multi ? box.width - 6 : end.x;
    const below = node.bottom + 13;
    path(
      "M" +
        x +
        " " +
        (node.bottom - 1) +
        " V" +
        (below - 6) +
        " Q" +
        x +
        " " +
        below +
        " " +
        (x + Math.sign(target - x) * 6) +
        " " +
        below +
        " H" +
        target,
      c,
      true,
    );
    if (multi)
      path("M" + target + " " + below + " V" + (end.top - 15) + " H" + end.x, "#8b5361", true);
    path("M" + end.x + " " + (multi ? end.top - 15 : below) + " V" + end.top, c, true);
    if (t.status === "Blocked") path("M" + (x - 4) + " " + (node.bottom + 6) + " h8", c);
  }
  if (!nodes.length) path("M" + top.x + " " + top.bottom + " V" + end.top);
  svg.setAttribute("viewBox", "0 0 " + box.width + " " + box.height);
  if (svg.innerHTML !== d) svg.innerHTML = d;
}
let observer;
function watchTree() {
  observer?.disconnect();
  const tree = q(".tree");
  if (!tree) return;
  if (window.ResizeObserver) {
    observer = new window.ResizeObserver(connectTree);
    observer.observe(tree);
    tree.querySelectorAll("button").forEach((el) => observer.observe(el));
  }
  connectTree();
}
function openSheet(title, content, origin, back = null) {
  if (modal.open) modal.close();
  modal.setAttribute("aria-label", title);
  modal.innerHTML =
    '<header class="sheet-head">' +
    (back ? '<button class="toolbtn" aria-label="Back">' + icon("arrow") + "</button>" : "") +
    "<b>" +
    esc(title) +
    '</b><button class="toolbtn" aria-label="Close">' +
    icon("close") +
    "</button></header>" +
    content;
  modal.querySelector('[aria-label="Close"]').onclick = () => modal.close();
  if (back) modal.querySelector('[aria-label="Back"]').onclick = back;
  if (origin) {
    const r = origin.getBoundingClientRect();
    modal.style.transformOrigin =
      (r.x + r.width / 2 < window.innerWidth / 2 ? "left" : "right") +
      " " +
      (r.y < window.innerHeight / 2 ? "top" : "bottom");
  }
  modal.showModal();
  modal.scrollTop = 0;
}
function showCases(origin) {
  const cases = { main: "Main St crossing", ...caseTitles };
  openSheet(
    "Fictional threads",
    '<p class="fine">Open an example or download it to test the workspace. These examples use no AI.</p>' +
      Object.entries(cases)
        .map(([key, title]) => {
          const main = key === "main";
          return (
            '<div class="case-row"><a href="' +
            (main ? "/" : "/?example=" + key) +
            '"><b>' +
            title +
            "</b><small>" +
            (main ? "8 emails · hand-mapped" : "24 emails · quick map") +
            '</small></a><a class="save-file" download href="/assets/' +
            (main ? "main-st.pdf" : key + ".eml") +
            '">' +
            (main ? "PDF" : "EML") +
            " ↓</a></div>"
          );
        })
        .join(""),
    origin,
  );
}
function showBranch(index, origin) {
  const { brief } = session;
  const { tracks } = plan(brief),
    t = tracks[index];
  const { open, done } = plan(brief, session.thread);
  const linked = [...open, ...done].filter((d) => d.track_id === t.id);
  const items = t.message_ids.map((id) => session.thread.messages[Number(id.slice(1)) - 1]);
  openSheet(
    t.title,
    '<div class="branch-detail route-' +
      t.status.toLowerCase() +
      '">' +
      pill(t.status) +
      "<p>" +
      esc(t.reason) +
      "</p><b>" +
      esc(t.owner || "Owner unknown") +
      '</b><div class="meta">' +
      esc(t.basis) +
      " " +
      sourceButtons(t) +
      trackControl(index) +
      "</div></div>" +
      (linked.length
        ? "<h3>Decisions</h3>" + linked.map((d, i) => decisionRow(d, i, true)).join("")
        : "") +
      "<h3>Source emails · " +
      items.length +
      "</h3>" +
      items
        .map(
          (m) =>
            '<button class="station" data-source="' +
            esc(m.id) +
            '"><small>' +
            messageLabel(m) +
            "</small><b>" +
            esc(m.sender || "Unknown sender") +
            "</b><span>" +
            esc(m.body.slice(0, 170)) +
            (m.body.length > 170 ? "…" : "") +
            "</span></button>",
        )
        .join(""),
    origin,
  );
  modal
    .querySelectorAll("[data-source]")
    .forEach(
      (b) =>
        (b.onclick = () =>
          showSource(b.dataset.source, b.title, b, () => showBranch(index, origin))),
    );
  bindEditors(modal);
}
function showSource(id, quote, origin, back) {
  const m = session.thread.messages.find((m) => m.id === id);
  if (!m) return;
  openSheet(
    "Original email · " + id,
    '<div class="source-body">' +
      heart(m.id) +
      (quote ? "<blockquote>" + esc(quote) + "</blockquote>" : "") +
      messageCard(m) +
      "</div>",
    origin,
    back,
  );
  bindHearts(modal);
}
function heart(id) {
  const on = favourites.has(id);
  return (
    '<button class="heart toolbtn" aria-label="Save ' +
    esc(id) +
    ' in this tab" aria-pressed="' +
    on +
    '" data-heart="' +
    esc(id) +
    '">' +
    icon("heart", 20) +
    "</button>"
  );
}
function bindHearts(parent) {
  parent.querySelectorAll("[data-heart]").forEach(
    (b) =>
      (b.onclick = () => {
        const id = b.dataset.heart;
        if (favourites.has(id)) favourites.delete(id);
        else favourites.add(id);
        b.setAttribute("aria-pressed", String(favourites.has(id)));
        if ((parent === modal && activeView === "inbox") || onlySaved) drawInbox();
      }),
  );
}
function scoreTag(r) {
  return `<span class="rank-tag tone-${r.urgency.toLowerCase()}">${r.urgency} <strong>${r.score}/100</strong></span>`;
}

function scoreDetail(d, r) {
  const source = d.priorityEdited
    ? "Reviewer"
    : session.demo
      ? "Example"
      : d.priority
        ? "AI estimate"
        : "Text rules";
  const label =
    d.urgency && d.urgency !== r.computed ? "Urgency override · calculated " + r.computed : source;
  const price = d.cost
    ? "Estimate " + d.cost
    : r.quoted_cost
      ? "Quoted " + r.quoted_cost
      : "Cost unknown";
  return `<div class="priority-info">
    <div class="rating-line">${scoreTag(r)}<small>${esc(label)} · ${esc(r.confidence)} confidence${r.known < 4 ? " · Provisional" : ""}</small></div>
    <p class="why">${esc(r.reason)}</p>
    <div class="estimates"><span>${esc(price)}</span><span>Effort ${esc(r.effort || "unknown")}</span></div>
    <details class="score-breakdown"><summary>Score breakdown · ${r.known}/4 factors rated</summary>
      ${factors.map(([key, title, weight]) => `<div><span>${title} · ${weight}%</span><strong>${r[key] == null ? "Unknown" : r[key] + "/4"}</strong></div>`).join("")}
      ${r.known < 4 ? "<p>Unknown factors contribute a neutral 2/4. Check this provisional score.</p>" : ""}
      ${d.cost && r.quoted_cost ? "<p>Original quoted price · " + esc(r.quoted_cost) + "</p>" : ""}
    </details></div>`;
}

function priorityMatrix(open, ratings) {
  if (!open.length) return "";
  const items = [...ratings.values()];
  const columns = ["High", "Medium", "Low"];
  if (items.some((r) => r.impactBand === "Unclear")) columns.push("Unclear");
  return `<div class="matrix">
    <div class="matrix-title"><h3>Priority matrix</h3><span>${open.length} open</span></div>
    <p>Business impact across the top. Tap a count to filter.</p>
    <table aria-label="Open decisions by urgency and business impact">
      <thead><tr><th scope="col">Urgency</th>${columns.map((h) => '<th scope="col">' + h + "</th>").join("")}</tr></thead>
      <tbody>${bands
        .map(
          (u) => `<tr class="tone-${u.toLowerCase()}">
        <th scope="row"><i></i>${u}</th>${columns
          .map((impact) => {
            const count = items.filter((r) => r.urgency === u && r.impactBand === impact).length;
            return (
              "<td>" +
              (count
                ? `<button data-cell="${u}-${impact}" aria-pressed="false" aria-label="${count} open, ${u} urgency, ${impact} impact">${count}</button>`
                : '<span aria-label="0">·</span>') +
              "</td>"
            );
          })
          .join("")}</tr>`,
        )
        .join("")}</tbody>
    </table>
    <div class="matrix-filter" hidden><span role="status"></span><button class="inline-link" type="button">Show all</button></div>
    <details class="score-key"><summary>How scores work</summary>
    <p>Business impact 30% · Deadline proximity 25% · Blocking dependencies 25% · Risk of delay 20%.</p>
    <p>Each factor runs from 0 to 4. Missing evidence counts as 2 and makes the result provisional. Timing refers to the latest dated email. Check whether it still applies.</p>
    <p>Critical 85–100 · High 65–84 · Medium 40–64 · Low 0–39. Manual urgency takes precedence. Ties favour blockers, then lower cost bands. Effort is separate from cost.</p>
    </details>
  </div>`;
}

function bindMatrix() {
  const matrix = q(".matrix");
  if (!matrix) return;
  const buttons = matrix.querySelectorAll("[data-cell]");
  const filter = matrix.querySelector(".matrix-filter");
  const apply = (key) => {
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.cell === key)));
    stage
      .querySelectorAll("[data-rating]")
      .forEach((row) => (row.hidden = !!key && row.dataset.rating !== key));
    filter.hidden = !key;
    filter.querySelector("span").textContent = key
      ? key.replace("-", " urgency · ") + " impact"
      : "";
    q("#done").hidden = !!key || openOnly;
  };
  buttons.forEach(
    (b) =>
      (b.onclick = () => apply(b.getAttribute("aria-pressed") === "true" ? "" : b.dataset.cell)),
  );
  filter.querySelector("button").onclick = () => {
    const active = matrix.querySelector('[aria-pressed="true"]');
    apply("");
    active?.focus();
  };
  return () => apply("");
}

function decisionRow(d, i, compact = false) {
  const { brief, thread } = session;
  const track = [brief.main, ...brief.branches].find((t) => t.id === d.track_id);
  const rating = d.state === "Open" ? priorityFor(d, track, thread) : null;
  const grouping =
    rating && !compact ? ` data-rating="${rating.urgency}-${rating.impactBand}"` : "";
  return `<article class="decision"${grouping}>
    <span class="number">${rating ? i + 1 : "✓"}</span><div>
    <small>${esc(compact ? d.state : track.title)} · ${esc(d.basis)}</small>
    <b>${esc(d.action)}</b><p>${esc(d.owner || "Owner unknown")}</p>
    ${rating ? scoreDetail(d, rating) : ""}
    <div class="meta">${sourceButtons(d)}${decisionControl(brief.decisions.indexOf(d))}</div>
    </div></article>`;
}
function switchButton(id, label, on) {
  return (
    '<button class="toggle" role="switch" aria-checked="' +
    on +
    '" id="' +
    id +
    '">' +
    label +
    "<i></i></button>"
  );
}
function setView(name) {
  activeView = name;
  const tabs = Array.from(stage.querySelectorAll("[data-view]"));
  tabs.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === name)));
  q(".seg").style.setProperty(
    "--tab",
    tabs.findIndex((b) => b.dataset.view === name),
  );
  stage.querySelectorAll("[data-panel]").forEach((p) => (p.hidden = p.dataset.panel !== name));
  if (name === "flow") connectTree();
  if (name === "inbox") drawInbox();
}
function drawInbox() {
  const target = q(".mail-list");
  if (!target) return;
  const term = searchText.trim().toLowerCase();
  const messages = session.thread.messages.filter(
    (m) =>
      (!onlySaved || favourites.has(m.id)) &&
      [
        m.sender,
        m.body,
        m.id,
        m.date,
        m.printed?.subject,
        m.printed?.reference,
        m.printed?.branch,
      ].some((t) => t?.toLowerCase().includes(term)),
  );
  q("#hits").textContent = messages.length + " of " + session.thread.messages.length;
  target.innerHTML =
    messages
      .map(
        (m) =>
          '<div class="email-tile">' +
          heart(m.id) +
          '<button data-source="' +
          esc(m.id) +
          '"><small>' +
          messageLabel(m) +
          "</small><b>" +
          esc(m.sender || "Unknown sender") +
          "</b><span>" +
          esc(m.body.slice(0, 220)) +
          "</span></button></div>",
      )
      .join("") ||
    '<p class="empty-note">No matching emails. Try a different search or show all.</p>';
  bindHearts(target);
  target
    .querySelectorAll("[data-source]")
    .forEach((b) => (b.onclick = () => showSource(b.dataset.source, "", b)));
}
function bindToggle(b, change) {
  b.onclick = () => {
    const on = b.getAttribute("aria-checked") !== "true";
    b.setAttribute("aria-checked", String(on));
    change(on);
  };
}
function bindInbox() {
  bindToggle(q("#saved"), (v) => {
    onlySaved = v;
    drawInbox();
  });
  const search = q("#filter");
  q("#find").onclick = () => {
    search.hidden = !search.hidden;
    q("#find").setAttribute("aria-expanded", String(!search.hidden));
    if (search.hidden) {
      search.value = searchText = "";
      drawInbox();
    } else search.focus();
  };
  search.oninput = () => {
    searchText = search.value;
    drawInbox();
  };
  let last = window.scrollY,
    then = Date.now(),
    timer;
  const list = q(".mail-list");
  function velocity() {
    if (activeView !== "inbox" || smallerMotion()) return;
    const now = Date.now(),
      speed = (window.scrollY - last) / Math.max(15, now - then);
    last = window.scrollY;
    then = now;
    list.style.setProperty("--drift", Math.max(-3, Math.min(3, speed)) + "px");
    clearTimeout(timer);
    timer = setTimeout(() => list.style.setProperty("--drift", "0px"), 85);
  }
  window.addEventListener("scroll", velocity, { passive: true });
  scrollCleanup = () => {
    clearTimeout(timer);
    window.removeEventListener("scroll", velocity);
  };
}
function bindEditors(parent) {
  for (const field of ["track", "decision"])
    parent.querySelectorAll("[data-" + field + "]").forEach(
      (b) =>
        (b.onclick = () => {
          const r = b.getBoundingClientRect();
          if (modal.open) modal.close();
          modal.setAttribute("aria-label", "Reviewer correction");
          modal.style.transformOrigin =
            r.x < window.innerWidth / 2 ? "bottom left" : "bottom right";
          edit(field, Number(b.dataset[field]));
        }),
    );
}
function magnetic(b) {
  if (!b || smallerMotion() || !window.matchMedia("(hover:hover) and (pointer:fine)").matches)
    return;
  b.onpointermove = (e) => {
    const r = b.getBoundingClientRect();
    b.style.translate =
      ((e.clientX - r.left) / r.width - 0.5) * 5 +
      "px " +
      ((e.clientY - r.top) / r.height - 0.5) * 4 +
      "px";
  };
  b.onpointerleave = () => (b.style.translate = "");
}
function bindConfirmation() {
  const button = q("#confirm");
  if (reviewed) return;
  let hold = null,
    completed = false;
  const commit = () => {
    if (!button.isConnected || !session) return;
    reviewed = true;
    completed = true;
    if (modal.open) modal.close();
    renderMap();
    status("Brief confirmed in this tab. Editing it will reopen the draft.");
    q("#confirm").scrollIntoView?.({ block: "nearest" });
  };
  function reset() {
    clearTimeout(hold);
    button.classList.remove("holding");
  }
  button.onpointerdown = (e) => {
    if (e.button !== 0 || !e.isPrimary) return;
    reset();
    button.classList.add("holding");
    button.setPointerCapture?.(e.pointerId);
    hold = setTimeout(commit, 750);
  };
  button.onpointerup = button.onpointercancel = button.onlostpointercapture = reset;
  button.onpointermove = (e) => {
    const r = button.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
      reset();
  };
  button.onclick = () => {
    if (completed) return;
    reset();
    openSheet(
      "Confirm this brief?",
      '<p>Check the decisions and owners. This confirmation stays in this tab.</p><button class="primary wide" id="accept">Confirm brief ' +
        icon("check") +
        "</button>",
      button,
    );
    q("#accept").onclick = commit;
  };
  button.oncontextmenu = (e) => e.preventDefault();
}
function renderMap() {
  const { thread, brief, demo, quick, fictional, handovers = [] } = session;
  const ranked = plan(brief, thread);
  const { blockers, open, next, done, ratings } = ranked;
  scrollCleanup?.();
  const type = demo
    ? "Hand-mapped example"
    : quick
      ? fictional
        ? "Fictional quick map"
        : "Quick map"
      : "AI-assisted brief";
  q("#mode").textContent = publicDemo ? "Public demo" : "Session only";
  const nav = [
    ["flow", "split", "Flow"],
    ["actions", "queue", "Decisions"],
    ["inbox", "mail", "Emails"],
  ];
  const fallback = blockers.length
    ? "Check the unresolved branches."
    : "Check the source emails for any missing decisions.";
  const summary =
    '<section class="next-card summary"><div><small>Suggested next step</small><h2>' +
    esc(next) +
    "</h2><p>" +
    esc(open[0]?.action || fallback) +
    '</p></div><button id="review-actions"><span class="count"><b>' +
    open.length +
    '</b> open</span><span class="count"><b>' +
    done.length +
    "</b> decided</span>" +
    icon("right") +
    "</button></section>";
  stage.innerHTML =
    '<div class="brief-head"><div class="brief-line"><div class="eyebrow">' +
    (reviewed ? "Confirmed" : "Draft") +
    " · " +
    type +
    " · " +
    thread.messages.length +
    " emails</div>" +
    (publicDemo ? '<button id="cases">Examples ' + icon("down", 15) + "</button>" : "") +
    "</div><h1>" +
    esc(brief.title) +
    "</h1></div>" +
    '<nav aria-label="Brief view" class="seg">' +
    nav
      .map(
        ([key, glyph, label]) =>
          '<button data-view="' + key + '">' + icon(glyph, 17) + label + "</button>",
      )
      .join("") +
    "</nav>" +
    '<div class="map-body" data-panel="flow">' +
    treeMarkup(brief, ranked) +
    "<aside>" +
    summary +
    (quick
      ? '<div class="rule-note"><b>Quick map · check against the emails</b><p>' +
        (session.fromLog
          ? "Decisions and open items come from the last email’s lists. Check earlier messages for missing details."
          : "Topics and decisions are suggested by text patterns. Missing headings and indirect replies can cause mistakes.") +
        " No AI was used.</p></div>"
      : "") +
    '<section class="mini-actions"><div class="line"><h2>Open decisions</h2><button class="inline-link" id="all-actions">See all ' +
    icon("right", 16) +
    "</button></div>" +
    (open
      .slice(0, 3)
      .map(
        (d, i) =>
          '<button data-jump="' +
          i +
          '"><span class="number">' +
          (i + 1) +
          "</span><span><b>" +
          esc(d.action) +
          "</b><small>" +
          esc(d.owner || "Owner unknown") +
          " · " +
          ratings.get(d).urgency +
          " " +
          ratings.get(d).score +
          "/100" +
          "</small></span></button>",
      )
      .join("") || '<p class="fine">No open decisions identified.</p>') +
    "</section>" +
    (publicDemo
      ? '<button class="wide ghost" id="other-examples">Try another fictional thread ' +
        icon("book") +
        "</button>"
      : "") +
    (demo ? "" : warnings()) +
    "</aside></div>" +
    '<section data-panel="actions" class="card decisions" hidden><div class="line"><h2>Decisions</h2>' +
    switchButton("open-only", "Open only", openOnly) +
    "</div>" +
    priorityMatrix(open, ratings) +
    (open.map((d, i) => decisionRow(d, i)).join("") || "<p>No open decisions identified.</p>") +
    '<div id="done" ' +
    (openOnly ? "hidden" : "") +
    "><h3>Decided · " +
    done.length +
    "</h3>" +
    (done.map((d, i) => decisionRow(d, i)).join("") || "<p>No approvals identified.</p>") +
    (handovers.length
      ? '<section class="handovers"><h3>Handovers · ' +
        handovers.length +
        "</h3>" +
        handovers.map((h) => "<p>" + esc(h.text) + " " + sourceButtons(h) + "</p>").join("") +
        "</section>"
      : "") +
    "</div>" +
    reviewControl() +
    "</section>" +
    '<section data-panel="inbox" class="inbox" hidden><div class="inbox-head"><b id="hits"></b>' +
    switchButton("saved", "Saved", onlySaved) +
    '<button class="toolbtn" id="find" aria-label="Search emails" aria-expanded="' +
    !!searchText +
    '" aria-controls="filter">' +
    icon("search") +
    "</button></div>" +
    '<input type="search" id="filter" value="' +
    esc(searchText) +
    '" ' +
    (searchText ? "" : "hidden") +
    ' placeholder="Search emails, people or dates" aria-label="Search emails, people or dates">' +
    '<p class="fine">Tap a heart to save an email in this tab until you clear it.</p>' +
    warnings() +
    '<div class="mail-list"></div></section>';
  stage.querySelectorAll("[data-view]").forEach((b) => (b.onclick = () => setView(b.dataset.view)));
  stage
    .querySelectorAll("[data-branch]")
    .forEach((b) => (b.onclick = () => showBranch(Number(b.dataset.branch), b)));
  stage
    .querySelectorAll("[data-source]")
    .forEach((b) => (b.onclick = () => showSource(b.dataset.source, b.title, b)));
  const clearMatrix = bindMatrix();
  stage.querySelectorAll("[data-jump]").forEach(
    (b) =>
      (b.onclick = () => {
        setView("actions");
        clearMatrix?.();
        const target = stage.querySelectorAll(".decision")[Number(b.dataset.jump)];
        target?.scrollIntoView?.({ block: "nearest" });
        target?.querySelector(".edit")?.focus({ preventScroll: true });
      }),
  );
  if (quick && !publicDemo) {
    const again = document.createElement("button");
    again.className = "wide ghost";
    again.textContent = "Return to preview and discard edits";
    again.onclick = () => {
      const { thread, ready } = session;
      resetView();
      session = { thread, ready };
      reviewed = false;
      status();
      renderPreview();
      window.scrollTo?.(0, 0);
    };
    q(".map-body aside").append(again);
  }
  for (const b of stage.querySelectorAll("#cases,#other-examples")) b.onclick = () => showCases(b);
  q("#review-actions").onclick = q("#all-actions").onclick = () => {
    setView("actions");
    clearMatrix?.();
    q(".seg").scrollIntoView?.({ block: "nearest" });
  };
  bindToggle(q("#open-only"), (v) => {
    openOnly = v;
    clearMatrix?.();
    q("#done").hidden = v;
  });
  bindEditors(stage);
  bindInbox();
  bindConfirmation();
  setView(activeView);
  watchTree();
  if (!reviewed) status();
}
