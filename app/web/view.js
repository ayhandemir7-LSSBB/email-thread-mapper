// The Gradio component and the hosted adapter both supply element and server.
const root = element.querySelector(".etm");
const publicDemo = root.dataset.mode === "public";
const workspace = root.dataset.mode === "workspace";
const hosted = publicDemo || workspace;
const q = (selector) => root.querySelector(selector);
const stage = q("#stage"),
  modal = q("#source"),
  notice = q("#notice");
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
const pill = (status) => `<span class="signal ${status.toLowerCase()}">${esc(status)}</span>`;
let session = null,
  selected = null,
  generation = 0,
  busy = false,
  reviewed = false;
function status(text = "", error = false) {
  notice.hidden = !text;
  notice.classList.toggle("error", error);
  notice.textContent = text;
}
function home() {
  generation++;
  busy = false;
  session = null;
  selected = null;
  reviewed = false;
  modal.close();
  modal.replaceChildren();
  status();
  stage.inert = false;
  if (publicDemo) {
    q("#clear").textContent = "Reset demo";
    stage.replaceChildren();
    return request({ op: "demo" });
  }
  q("#mode").textContent = workspace ? "Private workspace" : "Local session";
  q("#clear").hidden = true;
  stage.innerHTML = `<section class="intro">
   <div class="intake">
    <div class="eyebrow">Project intake</div>
    <h1>Where is the<br>thread stuck?</h1>
    <p class="lead">Bring the conversation into one view. See what was agreed, what’s holding up work and who to contact first.</p>
    <div class="chooser">
      <div class="tabs"><button class="active" data-tab="file" aria-pressed="true">Upload file</button><button data-tab="text" aria-pressed="false">Paste text</button></div>
      <div id="file-panel">
        <input type="file" id="file" hidden accept=".pdf,.eml,application/pdf,message/rfc822">
        <button id="pick" class="drop">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M12 16V3m-6 6 6-6 6 6M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/></svg>
          <strong id="filename">Choose a PDF or EML</strong>
          <span id="hint">or drop one file here · up to 12 MiB</span>
        </button>
      </div>
      <div id="text-panel" hidden><textarea id="paste" maxlength="180000" aria-label="Pasted thread" placeholder="Paste the expanded conversation with From, Date and Subject lines."></textarea></div>
      <button id="preview" class="primary wide" disabled>Review messages <span>→</span></button>
      <p class="fine">Expand replies before saving. PDF text must be selectable. ${
        workspace
          ? "Review sends your file or text to the app server in Frankfurt. Use only permitted, redacted material. The app does not save a thread history."
          : "Preview runs locally. You decide whether to send text to OpenAI."
      }</p>
      ${
        workspace
          ? root.dataset.ready === "yes"
            ? '<p class="fine">Sending extracted messages to OpenAI requires separate confirmation.</p>'
            : '<p class="fine"><strong>Preview only.</strong> AI mapping is currently disabled. You can explore a complete map in the example.</p>'
          : ""
      }
    </div>
   </div>
   <div class="showcase">
      <div class="eyebrow">Fictional example</div>
      <h2>Main St grade crossing</h2>
      <p>8 messages · 3 side tracks · 3 open decisions</p>
      <div class="mini"><div class="mini-start">Upgrade the crossing gates</div>
      <div class="fork"><div>Utilities${pill("Blocked")}</div><div>Track time${pill("Decided")}</div><div>Cost split${pill("Waiting")}</div></div>
      <div class="mini-end">Installation on hold</div></div>
      <div class="first"><span>Suggested first call</span><strong>City PM and City finance</strong></div>
      <button id="demo" class="light wide">Open example <span>→</span></button>
      ${workspace ? '<button id="sample" class="sample wide">Try the sample PDF <span>→</span></button>' : ""}
   </div></section>`;
  const pick = q("#pick"),
    file = q("#file");
  const ready = () => {
    q("#preview").disabled = q("#text-panel").hidden ? !selected : !q("#paste").value.trim();
  };
  const choose = (files) => {
    status();
    selected = null;
    if (
      files.length === 1 &&
      /\.(pdf|eml)$/i.test(files[0].name) &&
      files[0].size > 0 &&
      files[0].size <= 12582912
    )
      selected = files[0];
    else status("Choose one nonempty PDF or EML up to 12 MiB.", true);
    q("#filename").textContent = selected?.name || "Choose a PDF or EML";
    q("#hint").textContent = selected
      ? "Click to change file"
      : "or drop one file here · up to 12 MiB";
    ready();
  };
  pick.onclick = () => file.click();
  file.onchange = () => choose(file.files);
  pick.ondragover = (e) => {
    e.preventDefault();
    pick.classList.add("drag");
  };
  pick.ondragleave = () => pick.classList.remove("drag");
  pick.ondrop = (e) => {
    e.preventDefault();
    pick.classList.remove("drag");
    choose(e.dataTransfer.files);
  };
  q("#paste").oninput = ready;
  for (const button of root.querySelectorAll("[data-tab]"))
    button.onclick = () => {
      for (const b of root.querySelectorAll("[data-tab]")) {
        b.classList.toggle("active", b === button);
        b.setAttribute("aria-pressed", String(b === button));
      }
      q("#file-panel").hidden = button.dataset.tab !== "file";
      q("#text-panel").hidden = button.dataset.tab !== "text";
      status();
      ready();
    };
  q("#demo").onclick = () => request({ op: "demo" });
  if (workspace) q("#sample").onclick = () => request({ op: "preview", kind: "sample" });
  q("#preview").onclick = () => {
    if (!q("#text-panel").hidden)
      return request({ op: "preview", kind: "text", content: q("#paste").value });
    if (!selected) return;
    const reader = new FileReader(),
      token = generation,
      kind = selected.name.split(".").pop().toLowerCase();
    if (workspace) return request({ op: "preview", kind, content: selected });
    reader.onload = () => {
      if (token === generation)
        request({ op: "preview", kind, content: reader.result.split(",")[1] });
    };
    reader.onerror = () => {
      if (token === generation) status("Could not read the file. Try pasting the thread.", true);
    };
    reader.readAsDataURL(selected);
  };
}
async function request(payload) {
  if (busy) return;
  const token = ++generation;
  busy = true;
  stage.inert = true;
  q("#clear").hidden = false;
  status(
    payload.op === "analyse" ? "Checking decisions against the messages…" : "Reading the thread…",
  );
  try {
    const result = await server.exchange(payload);
    if (token !== generation) return;
    if (result.error) {
      status(result.error, true);
      return;
    }
    session = payload.op === "analyse" ? { ...session, ...result } : result;
    selected = null;
    status();
    if (session.brief) renderMap();
    else renderPreview();
  } catch {
    if (token === generation)
      status(
        hosted
          ? "Could not reach the server. Please try again."
          : "Unable to load the brief. Check the local app and try again.",
        true,
      );
  } finally {
    if (token === generation) {
      stage.inert = false;
      busy = false;
    }
  }
}
function messageLabel(m) {
  const pages = m.pages.length ? " · p. " + m.pages.join(", ") : "";
  return esc(m.id + " · " + (m.date || "Date unknown") + pages);
}
function warnings() {
  return session.thread.warnings.map((x) => `<p class="warning">${esc(x)}</p>`).join("");
}
function messageCard(m) {
  return `<article class="mail"><small>${messageLabel(m)}</small><b>${esc(m.sender || "Unknown sender")}</b><p>${esc(m.body)}</p></article>`;
}
function previewActions({ sample, ready }) {
  if (sample)
    return `<p>These eight messages came from the <a href="/assets/main-st.pdf" target="_blank" rel="noopener">fictional sample PDF</a>. Compare them with the map prepared by hand. No AI was used.</p>
      <button class="primary wide" id="demo">View the sample map <span>→</span></button>`;
  if (ready)
    return `<p>Analysis sends the displayed subject, senders, dates and message bodies to OpenAI. Usage may incur charges.</p>
      <label class="consent"><input type="checkbox" id="consent">I have permission to send this text to OpenAI for analysis.</label>
      <button class="primary wide" id="analyse" disabled>Map this thread <span>→</span></button>`;
  if (workspace)
    return `<p class="warning">AI mapping is disabled for this workspace. No text was sent to OpenAI.</p>
      <a class="ghost wide" href="/" target="_blank" rel="noopener">Explore the fictional map in a new tab ↗</a>`;
  return `<p class="warning">For AI analysis, set OPENAI_API_KEY and restart. You can explore the example offline.</p>
    <button class="primary wide" id="demo">Open fictional example</button>`;
}
function renderPreview() {
  const { thread, ready, sample } = session;
  q("#mode").textContent = sample ? "Sample PDF" : workspace ? "Private preview" : "Local preview";
  stage.innerHTML = `<div class="heading"><div class="eyebrow">Source review · ${thread.messages.length} messages</div><h1>${esc(thread.subject)}</h1></div>
    <div class="review-grid"><div>${warnings()}${thread.messages.map(messageCard).join("")}</div>
    <aside class="card"><h2>Check the history</h2><p>Check dates, senders and missing replies. Remove identifiers before external analysis. Expand hidden history and export again if anything is missing.</p>
    ${previewActions(session)}
    <button class="ghost wide" id="again">Choose another thread</button></aside></div>`;
  if (ready) {
    q("#consent").onchange = () => {
      q("#analyse").disabled = !q("#consent").checked;
    };
    q("#analyse").onclick = () =>
      request({ op: "analyse", thread, consent: q("#consent").checked });
  } else if (q("#demo")) q("#demo").onclick = () => request({ op: "demo" });
  q("#again").onclick = home;
}
function sourceButtons(item) {
  return item.evidence
    .map(
      (e) =>
        `<button class="cite" data-source="${esc(e.message_id)}" title="${esc(e.quote)}">${esc(e.message_id)}</button>`,
    )
    .join(" ");
}
function stations(track) {
  return track.message_ids
    .map((id) => {
      const m = session.thread.messages[Number(id.slice(1)) - 1];
      return `<button class="station" data-source="${esc(id)}"><small>${messageLabel(m)}</small><b>${esc(m.sender || "Unknown sender")}</b><span>${esc(m.body.slice(0, 170))}${m.body.length > 170 ? "…" : ""}</span></button>`;
    })
    .join("");
}
function showSource(id, quote) {
  const message = session.thread.messages.find((m) => m.id === id);
  if (!message) return;
  modal.innerHTML = `<form method="dialog"><button class="ghost">Close</button></form><div class="eyebrow">Original message</div>${quote ? `<blockquote>${esc(quote)}</blockquote>` : ""}${messageCard(message)}`;
  modal.showModal();
}
function renderMap() {
  const { thread, brief, demo } = session;
  const { tracks, blockers, open, next, done } = plan(brief);
  q("#mode").textContent = demo ? "Fictional example" : "Session only";
  const main = brief.main;
  const gate = blockers.length
    ? "Waiting on " + blockers.map((t) => t.title).join(" and ")
    : "No unresolved side dependency marked";
  const lane = (track, index) => `<section class="track">
    <h3><span>${esc(track.id)}</span>${esc(track.title)}</h3>
    <div class="stops">${stations(track)}</div>
    <div class="outcome ${track.status.toLowerCase()}">${pill(track.status)}
      <p>${esc(track.reason)}</p><b>${esc(track.owner || "Owner unknown")}</b>
      <div class="meta">${esc(track.basis)} ${sourceButtons(track)}</div>${trackControl(index)}
    </div></section>`;
  const decision = (d, i) => {
    const track = tracks.find((t) => t.id === d.track_id);
    return `<article class="decision">
      <span class="number">${d.state === "Open" ? i + 1 : "✓"}</span>
      <div><small>${esc(track.title)} · ${esc(d.basis)}</small><b>${esc(d.action)}</b>
      <p>${esc(d.owner || "Owner unknown")}</p>
      <div class="meta">${d.state === "Open" ? `<span>Urgency ${esc(d.urgency || "unknown")}</span><span>Cost ${esc(d.cost || "unknown")}</span>` : ""}${sourceButtons(d)}
      ${decisionControl(brief.decisions.indexOf(d))}</div></div></article>`;
  };
  stage.innerHTML = `<div class="heading"><div class="eyebrow">${reviewed ? "Confirmed" : "Draft"} · ${demo ? "Hand-mapped example" : "AI-assisted brief"} · ${thread.messages.length} messages</div><h1>${esc(brief.title)}</h1>
    ${publicDemo ? '<div class="demo-guide"><p>Explore a fictional thread. Select a message to read the evidence or edit a decision to see what changes.</p><a href="/assets/main-st.pdf" target="_blank" rel="noopener">View sample PDF ↗</a></div>' : ""}</div>
    ${demo ? "" : warnings()}<div class="summary"><div><small>Suggested next step</small><h2>${esc(next)}</h2>
      <p>${esc(open[0]?.action || gate)}</p></div><div class="count"><b>${open.length}</b> Open</div><div class="count"><b>${done.length}</b> Decided</div></div>
    <div class="map-grid"><div class="card board">
      <div class="line"><h2>Thread map</h2>${pill(blockers.length ? "Blocked" : main.status)}</div>
      <div class="spine"><div class="eyebrow">${esc(main.title)}</div>${stations(main)}</div>
      <div class="rails" style="--tracks:${Math.max(1, brief.branches.length)}">${brief.branches.map((t, i) => lane(t, i + 1)).join("")}</div>
      <div class="terminus"><b>${esc(gate)}</b><p>${esc(main.reason)}</p><div class="meta">${esc(main.owner || "Owner unknown")} · ${esc(main.basis)} ${sourceButtons(main)} ${trackControl(0)}</div></div>
    </div>
    <aside class="card decisions"><h2>Open decisions</h2>
      <p class="fine">Dependencies first, then urgency and rough cost. Confirm estimates before use.</p>
      ${open.map(decision).join("") || "<p>No open decisions identified.</p>"}
      <h2>Decided</h2>${done.map(decision).join("") || "<p>No approvals identified.</p>"}
      ${reviewControl()}
    </aside></div>
    <details class="history"><summary>Source history · ${thread.messages.length} messages</summary>${warnings()}${thread.messages.map(messageCard).join("")}</details>`;
  for (const button of root.querySelectorAll("[data-source]"))
    button.onclick = () => showSource(button.dataset.source, button.title);
  bindReview();
}

function trackControl(index) {
  return `<button class="edit" data-track="${index}">Edit track</button>`;
}
function decisionControl(index) {
  return `<button class="edit" data-decision="${index}">Edit</button>`;
}
function reviewControl() {
  return `<p class="fine">${reviewed ? "Confirmed for this session. Any change reopens the draft." : "Review inferred claims and missing owners. Changes stay in this session."}</p>
   <button id="confirm" class="primary wide" ${reviewed ? "disabled" : ""}>${reviewed ? "Brief confirmed ✓" : "Confirm brief"}</button>`;
}
function choices(field, label, values, current) {
  return `<label>${label}<select name="${field}">${values.map((v) => `<option value="${esc(v)}" ${current === v ? "selected" : ""}>${esc(v || "Unknown")}</option>`).join("")}</select></label>`;
}
function edit(kind, index) {
  const brief = session.brief,
    { tracks } = plan(brief),
    decision = kind === "decision";
  const item = decision ? brief.decisions[index] : tracks[index];
  const track = decision ? tracks.find((t) => t.id === item.track_id) : item;
  const linked = brief.decisions.filter((d) => d.track_id === track.id);
  const related = linked.length === 1 && track !== brief.main;
  modal.innerHTML = `<div class="eyebrow">Reviewer correction</div>
    <h2>${esc(item.action || item.title)}</h2>
    <form id="correction">
      <label>${decision ? "Decision owner" : "Track owner"}<input name="owner" maxlength="180" value="${esc(item.owner)}" placeholder="Unknown"></label>
      ${
        decision
          ? choices("state", "Decision", ["Open", "Decided"], item.state) +
            choices("urgency", "Urgency", [null, "High", "Medium", "Low"], item.urgency) +
            choices("cost", "Rough cost", [null, "$", "$$", "$$$"], item.cost)
          : choices(
              "status",
              "Track status",
              ["Unknown", "Blocked", "Waiting", "Decided"],
              item.status,
            ) +
            `<label>Reason<textarea name="reason" maxlength="800" required>${esc(item.reason)}</textarea></label>`
      }
      ${related ? `<p class="fine">This track has one decision. Owner and resolution changes apply to both. Mark it decided only after confirmation.</p>` : ""}
      <div class="line"><button class="ghost" type="button" id="cancel">Cancel</button><button type="submit" class="primary">Save changes</button></div>
    </form>`;
  q("#cancel").onclick = () => modal.close();
  q("#correction").onsubmit = (e) => {
    e.preventDefault();
    const fields = e.currentTarget.elements;
    const value = (name) => fields.namedItem(name).value.trim() || null;
    const changes = decision
      ? {
          state: value("state"),
          owner: value("owner"),
          urgency: value("urgency"),
          cost: value("cost"),
        }
      : { owner: value("owner"), status: value("status"), reason: value("reason") || track.reason };
    revise(brief, kind, index, changes);
    reviewed = false;
    modal.close();
    renderMap();
  };
  modal.showModal();
}
function bindReview() {
  for (const b of root.querySelectorAll("[data-track]"))
    b.onclick = () => edit("track", Number(b.dataset.track));
  for (const b of root.querySelectorAll("[data-decision]"))
    b.onclick = () => edit("decision", Number(b.dataset.decision));
  q("#confirm").onclick = () => {
    reviewed = true;
    renderMap();
    status(
      publicDemo
        ? "Brief confirmed in this tab. Reset demo restores the original example."
        : "Brief confirmed for this session. Clear removes the current brief.",
    );
  };
  if (!reviewed) status();
}
q("#clear").onclick = home;
home();
