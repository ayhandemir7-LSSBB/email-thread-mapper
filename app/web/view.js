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
  resetView();
  busy = false;
  session = null;
  selected = null;
  reviewed = false;
  modal.close();
  modal.replaceChildren();
  status();
  stage.inert = false;
  if (publicDemo) {
    q("#clear").textContent = "Reset";
    stage.replaceChildren();
    return request(exampleKey() ? { op: "example", slug: exampleKey() } : { op: "demo" });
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
            : '<p class="fine"><strong>Quick map available.</strong> Group messages in this browser without sending them to OpenAI.</p>'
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
  magnetic(q("#preview"));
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
  const activity = loader(payload, token);
  try {
    const result = payload.op === "quick" ? { ...session } : await server.exchange(payload);
    if (token !== generation) return;
    if (result.error) {
      activity.close();
      status(result.error, true);
      return;
    }
    let data = payload.op === "analyse" ? { ...session, ...result } : result;
    if (payload.op === "preview") {
      await activity.phase(1, data.thread.messages.length + " messages ready");
    } else {
      data = await prepareMap(data, activity);
    }
    if (token !== generation) return;
    session = data;
    selected = null;
    activity.close();
    if (session.brief) renderMap();
    else renderPreview();
  } catch {
    if (token === generation) {
      activity.close();
      status(
        payload.op === "quick"
          ? "Could not build the quick map. Check the original messages."
          : "Could not finish loading. Please try again.",
        true,
      );
    }
  } finally {
    if (token === generation) {
      activity.close();
      stage.inert = false;
      busy = false;
    }
  }
}
function messageLabel(m) {
  const pages = m.pages.length ? " · p. " + m.pages.join(", ") : "";
  const source = m.printed ? " · PDF " + m.printed.reference : "";
  return esc(m.id + source + " · " + (m.date || "Date unknown") + pages);
}
function warnings() {
  return session.thread.warnings.map((x) => `<p class="warning">${esc(x)}</p>`).join("");
}
function messageCard(m) {
  const heading = m.printed
    ? "<small>" +
      esc([m.printed.branch, m.printed.subject].filter(Boolean).join(" · ")) +
      "</small>"
    : "";
  return `<article class="mail"><small>${messageLabel(m)}</small><b>${esc(m.sender || "Unknown sender")}</b>${heading}<p>${esc(m.body)}</p></article>`;
}
function previewActions({ sample, ready }) {
  if (sample)
    return `<p>These eight messages came from the <a href="/assets/main-st.pdf" target="_blank" rel="noopener">fictional sample PDF</a>. Compare them with the map prepared by hand. No AI was used.</p>
      <button class="primary wide" id="demo">View the sample map <span>→</span></button>`;
  const quick =
    '<p>Use text patterns to group replies and estimate priorities in this tab. Review the results against the source emails.</p><button class="primary wide" id="quick">Build quick map ' +
    icon("split") +
    "</button>";
  if (!ready)
    return quick + '<p class="fine">AI analysis is off. Quick mapping needs no API key.</p>';
  return (
    quick +
    '<details class="ai-option"><summary>Use AI analysis instead</summary><p>AI assesses impact, deadlines, dependencies and delay risk. OpenAI receives the displayed subject, senders, dates and messages. The workspace owner may be charged.</p><label class="consent"><input type="checkbox" id="consent">I have permission to send this text to OpenAI for analysis.</label><button class="primary wide" id="analyse" disabled>Map with OpenAI ' +
    icon("right") +
    "</button></details>"
  );
}
function renderPreview() {
  const { thread, ready, sample } = session;
  q("#mode").textContent = sample ? "Sample PDF" : workspace ? "Private preview" : "Local preview";
  stage.innerHTML = `<div class="heading"><div class="eyebrow">Source review · ${thread.messages.length} messages</div><h1>${esc(thread.subject)}</h1></div>
    <div class="review-grid"><div>${warnings()}${thread.messages.map(messageCard).join("")}</div>
    <aside class="card"><h2>Check the history</h2><p>Check dates, senders and missing replies. Remove identifiers before external analysis. Expand hidden history and export again if anything is missing.</p>
    ${previewActions(session)}
    <button class="ghost wide" id="again">Choose another thread</button></aside></div>`;
  if (q("#quick")) {
    magnetic(q("#quick"));
    q("#quick").onclick = () => request({ op: "quick" });
  }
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
function trackControl(index) {
  return `<button class="edit" data-track="${index}">Edit track</button>`;
}
function decisionControl(index) {
  return `<button class="edit" data-decision="${index}">Edit</button>`;
}
function reviewControl() {
  return `<p class="fine">${reviewed ? "Confirmed for this session. Any change reopens the draft." : "Review inferred claims and missing owners. Changes stay in this session."}</p>
   <button id="confirm" class="primary wide" ${reviewed ? "disabled" : ""}>${reviewed ? "Brief confirmed ✓" : "Hold to confirm or tap to review"}</button>`;
}
function choices(field, label, values, current) {
  return `<label>${label}<select name="${field}">${values.map((v) => `<option value="${esc(v)}" ${current === v ? "selected" : ""}>${esc(v || "Unknown")}</option>`).join("")}</select></label>`;
}
function estimateEditor(item, rating) {
  const scale = ["None", "Low", "Moderate", "High", "Very high"];
  return `<fieldset class="priority-editor"${item.state === "Open" ? "" : " hidden"}>
    <legend>Priority estimate</legend>
    <output id="score-preview" aria-live="polite"></output>
    <div class="factor-grid">
      ${factors
        .map(
          ([key, title, weight]) => `<label>${title} · ${weight}%<select name="${key}">
        <option value="">Unknown</option>
        ${scale.map((name, n) => `<option value="${n}" ${rating[key] === n ? "selected" : ""}>${n} · ${name}</option>`).join("")}
      </select></label>`,
        )
        .join("")}
      <label>Urgency<select name="urgency"><option value="">Automatic</option>${bands.map((u) => `<option ${item.urgency === u ? "selected" : ""}>${u}</option>`).join("")}</select></label>
      ${choices("confidence", "Confidence", ["Low", "Medium", "High"], rating.confidence)}
      ${choices("cost", "Rough cost", [null, "$", "$$", "$$$"], item.cost)}
      ${choices("effort", "Effort", [null, "Small", "Medium", "Large"], rating.effort)}
    </div>
    ${rating.quoted_cost ? '<p class="fine">Quoted cost · ' + esc(rating.quoted_cost) + "</p>" : ""}
    <label>Reason for priority<textarea name="priorityReason" maxlength="800">${esc(rating.reason)}</textarea></label>
    <p class="fine">Unknown factors count as 2/4. An urgency override moves the action to that band and keeps the calculated score visible.</p>
  </fieldset>`;
}

function bindEstimate(item, track) {
  const form = q("#correction"),
    fields = form.elements;
  const rating = priorityFor(item, track, session.thread);
  const read = (name) => fields.namedItem(name).value.trim() || null;
  function collect() {
    const priority = {
      confidence: read("confidence"),
      effort: read("effort"),
      quoted_cost: rating.quoted_cost,
      reason: read("priorityReason") || "Priority set by reviewer.",
    };
    let changed = false;
    for (const [key] of factors) {
      priority[key] = read(key) == null ? null : Number(read(key));
      changed ||= priority[key] !== rating[key];
    }
    if (changed && priority.reason === rating.reason)
      priority.reason = "A reviewer adjusted the priority factors.";
    const urgency = read("urgency"),
      cost = read("cost");
    const edited =
      changed ||
      priority.reason !== rating.reason ||
      priority.effort !== rating.effort ||
      priority.confidence !== rating.confidence ||
      urgency !== (item.urgency ?? null) ||
      cost !== (item.cost ?? null);
    return edited ? { priority, urgency, cost, priorityEdited: true } : {};
  }
  function preview() {
    q(".priority-editor").hidden = read("state") !== "Open";
    const p = priorityFor({ ...item, ...collect() }, track, session.thread);
    q("#score-preview").textContent =
      p.urgency +
      " · " +
      p.score +
      "/100" +
      (p.urgency !== p.computed ? " · Calculated " + p.computed : "");
  }
  form.oninput = preview;
  form.onchange = preview;
  preview();
  return collect;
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
            estimateEditor(item, priorityFor(item, track, session.thread))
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
  const collectEstimate = decision ? bindEstimate(item, track) : null;
  q("#cancel").onclick = () => modal.close();
  q("#correction").onsubmit = (e) => {
    e.preventDefault();
    const fields = e.currentTarget.elements;
    const value = (name) => fields.namedItem(name).value.trim() || null;
    const changes = decision
      ? {
          state: value("state"),
          owner: value("owner"),
          ...collectEstimate(),
        }
      : { owner: value("owner"), status: value("status"), reason: value("reason") || track.reason };
    revise(brief, kind, index, changes);
    reviewed = false;
    modal.close();
    renderMap();
    if (decision && activeView === "actions") {
      const updated = stage.querySelector('[data-decision="' + index + '"]');
      const focus = updated?.closest("article")?.getClientRects().length
        ? updated
        : q("#open-only");
      focus?.focus({ preventScroll: true });
      focus?.closest("article")?.scrollIntoView?.({ block: "nearest" });
    }
  };
  modal.showModal();
  modal.scrollTop = 0;
}
stage.addEventListener(
  "click",
  (event) => {
    const button = event.target.closest(".wide");
    actionOrigin = button?.getBoundingClientRect() || null;
  },
  true,
);
q("#clear").onclick = home;
home();
