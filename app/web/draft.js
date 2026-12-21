// An inspectable first pass, run in the current tab. No network or reference data.
// Group only complete, explicit export labels. The cover index and tags are never inputs.
function printedGroups(thread) {
  const groups = new Map();
  for (const m of thread.messages) {
    const label = m.printed?.branch;
    if (!label) return null;
    const key = label.toLowerCase();
    if (!groups.has(key)) {
      const name = label.replace(/^[a-z][-_]/i, "").replace(/[-_]+/g, " ");
      const title = name.length <= 4 ? name.toUpperCase() : name[0].toUpperCase() + name.slice(1);
      groups.set(key, { title, items: [] });
    }
    groups.get(key).items.push(m);
  }
  const mainKey =
    [...groups.keys()].find((key) => /^(?:[a-z][-_])?main$/i.test(key)) ||
    groups.keys().next().value;
  const main = groups.get(mainKey);
  groups.delete(mainKey);
  return [{ title: thread.subject, items: main.items }, ...groups.values()];
}

function topicGroups(thread) {
  const printed = printedGroups(thread);
  if (printed) return printed;
  const clean = (s) => s.trim().replace(/\s+/g, " ");
  const headings = new Map();
  thread.messages.forEach((m) => {
    const body = m.body.replace(/^(?:hi|hello|dear|good morning)\b[^\n]{0,55},\s*\n+/i, "");
    const heading = body.match(
      /^(?:re\s*:\s*)?([\p{L}][\p{L}\d &/'-]{1,39}?)(?:\s*[:–—]|\s+-)\s+/iu,
    );
    if (
      !heading ||
      /^(hi|hello|thanks|note|subject|from|in reply to|reply-to|attachments|date|cc|to|sent|re|fwd?|action|update|decision|owner|status|priority|question|warning)$/i.test(
        heading[1].trim(),
      )
    )
      return null;
    const label = clean(heading[1]),
      key = label.toLowerCase();
    if (!headings.has(key)) headings.set(key, { title: label, items: [] });
    headings.get(key).items.push(m);
    return key;
  });
  const primary = Array.from(headings.values()).filter((g) => g.items.length >= 2);
  if (!primary.length && thread.messages.length >= 4)
    primary.push(...relatedReplies(thread.messages));
  const picked = new Set(primary.flatMap((group) => group.items));
  const main = thread.messages.filter((m) => !picked.has(m));
  // A thread about just one repeated topic needs no artificial fork.
  if (primary.length === 1 && !main.length)
    return [{ title: primary[0].title, items: thread.messages }];
  const title = thread.subject.replace(/^(?:(?:re|fw|fwd)\s*:\s*)+/i, "").trim() || "Conversation";
  return [{ title, items: main.length ? main : thread.messages.slice(0, 1) }, ...primary];
}

function topicSignal(group, index) {
  let signal = null;
  let gate = false;
  for (const m of group.items) {
    const body = m.body.replace(/\s+/g, " ").trim();
    const clauses = body.replace(/([.!?])\s+(?=[\p{Lu}])/gu, "$1\n").split("\n");
    for (const clause of clauses) {
      const part = clause.replace(/^[^:]{1,42}:\s+/, "");
      const matches = (r) => r.test(part);
      const negative = matches(/\b(?:isn't|aren't|not|never|no longer|without|do not|would|if)\b/i);
      const explicitBlock = matches(
        /\b(?:is|are|remains?|still)\s+(?:on hold|blocked|stalled)\b|\b(?:cannot|can't|can not)\s+(?:proceed|start|open|go ahead|begin)\b/i,
      );
      const approval = matches(
        /\b(?:I|we)\s+(?:hereby\s+)?(?:approve|accept|authorise|authorize|have approved|have accepted|signed off)\b|\b(?:is|has been|was) (?:formally )?(?:approved|signed off|authorised|authorized)\b/i,
      );
      const reopened = matches(
        /\b(?:reopened|reopen(?:ing)? (?:this|the) (?:item|decision|question|approval)|withdrawn|revoked|rescinded)\b/i,
      );
      const waiting = matches(
        /\b(?:waiting for|awaiting|still outstanding|pending (?:approval|sign-off)|needs? (?:a |an )?(?:decision|approval|permit|signature)|please (?:approve|confirm|authori[sz]e|sign off)|(?:can|could|would) .{1,55} (?:approve|sign off|authori[sz]e))\b/i,
      );
      if (
        matches(
          /\b(?:cannot|can't|depends on|blocked until|must .{1,36} before|on hold until)\b/i,
        ) &&
        !matches(/\b(?:does not affect|independent|not required|no longer)\b/i)
      )
        gate = true;
      if (matches(/\b(?:does not affect|not required for|independent of|no longer blocks?)\b/i))
        gate = false;
      let status;
      if (explicitBlock && !negative) status = "Blocked";
      else if (reopened && !negative) status = "Waiting";
      else if (approval && !negative && !part.endsWith("?")) status = "Decided";
      else if (
        waiting &&
        !matches(
          /\b(?:anything that|if anyone|no longer|not waiting|not awaiting|already approved)\b/i,
        )
      )
        status = "Waiting";
      if (!status) continue;
      if (status === "Decided") gate = false;
      if (status === "Blocked") gate = true;
      signal = { m, status, part, quote: clause };
    }
  }
  const last = signal?.m || group.items[group.items.length - 1];
  const quote = signal?.quote || last.body.replace(/\s+/g, " ").trim().slice(0, 165);
  const evidence = [{ message_id: last.id, quote }];
  const track = {
    id: index ? "T" + index : "Main",
    title: group.title,
    message_ids: group.items.map((m) => m.id),
    status: signal?.status || "Unknown",
    reason: signal?.part || "No explicit decision identified. Check the latest message.",
    owner: null,
    basis: signal ? "Inferred" : "Unknown",
    gates_main: !!index && !!signal && gate,
    evidence,
  };
  return { track, signal, last: group.items[group.items.length - 1] };
}

function assignDecision({ track, signal }) {
  if (!signal) return null;
  const { m, part, status } = signal;
  const words = m.body.replace(/\s+/g, " ");
  const name =
    words.match(
      /\b(\p{Lu}[\p{L}'-]+ \p{Lu}[\p{L}'-]+) (?:owns|is responsible for|will sign|will approve)\b/u,
    ) ||
    words.match(
      /\b(?:waiting for|assigned to|awaiting|Would|Can|Could|Please ask) (\p{Lu}[\p{L}'-]+ \p{Lu}[\p{L}'-]+)\b/u,
    );
  if (
    status === "Decided" &&
    /^I (?:hereby )?(?:approve|accept|authori[sz]e|have approved|have accepted|signed off)\b/i.test(
      part,
    )
  ) {
    track.owner = m.sender?.split("<")[0].trim() || null;
  } else if (name && status !== "Decided") {
    track.owner = name[1];
    if (!signal.quote.includes(name[1])) track.evidence.push({ message_id: m.id, quote: name[0] });
  }
  return {
    track_id: track.id,
    action: part,
    state: status === "Decided" ? "Decided" : "Open",
    owner: track.owner,
    basis: "Inferred",
    urgency: null,
    cost: null,
    evidence: track.evidence,
  };
}

function decisionsFor(finding) {
  const primary = assignDecision(finding);
  const rows = primary ? [primary] : [];
  // A second question can be a separate request, with no known owner.
  const m = finding.last;
  for (const [quote] of m.body
    .replace(/\s+/g, " ")
    .matchAll(
      /\bWho (?:can|will|should|could) (?:approve|authori[sz]e|sign off|decide|fund)\b[^.!?]{1,250}\?/gi,
    )) {
    if (primary?.action.includes(quote)) continue;
    rows.push({
      track_id: finding.track.id,
      action: quote,
      state: "Open",
      owner: null,
      basis: "Unknown",
      urgency: null,
      cost: null,
      evidence: [{ message_id: m.id, quote }],
    });
    if (!primary) finding.track.status = "Waiting";
  }
  return rows;
}

// A closing list can contain several independent decisions on the same track.
// Require both sections in the last email. Earlier lists may have been superseded.
function closingLog(message) {
  const lists = { decided: [], open: [], handovers: [] };
  let section = null;
  for (const row of message.body.split("\n")) {
    const line = row.trim();
    const header = line.match(/^(decisions(?: made)?|open items|open actions|handovers?)\s*:?$/i);
    if (header) {
      section = /^open/i.test(line) ? "open" : /^handover/i.test(line) ? "handovers" : "decided";
      continue;
    }
    if (!line || !section) continue;
    const entry = line.match(/^(?:[-•*]|\d{1,3}[.)])\s+(.+)$/);
    if (entry) {
      lists[section].push({ text: entry[1], evidence: [{ message_id: message.id, quote: line }] });
    } else {
      section = null;
    }
  }
  return lists.decided.length && lists.open.length ? lists : null;
}

function logDecision(entry, state, people, track) {
  const { text, evidence } = entry;
  // Accept only people actually named in this thread. Keep deadlines in the action.
  const ownerMatch =
    state === "Decided"
      ? text.match(/\s+\(([^()]{1,120})\)$/)
      : text.match(/:\s+([^,:()]{1,120})(?=,|$)/);
  let owner = null,
    action = text;
  if (ownerMatch) {
    const names = ownerMatch[1].split(/,\s*|\s+(?:and|&)\s+/i);
    if (names.every((name) => people.has(name.trim().toLowerCase()))) {
      owner = ownerMatch[1].trim();
      action = text.replace(ownerMatch[0], "").trim();
    }
  }
  return {
    track_id: track.id,
    state,
    action,
    owner,
    basis: "Inferred",
    urgency: null,
    cost: null,
    evidence,
  };
}

function quickActions(thread, findings) {
  const last = thread.messages[thread.messages.length - 1];
  const log = closingLog(last);
  if (!log) return { decisions: findings.flatMap(decisionsFor), handovers: [] };

  const people = new Set();
  for (const m of thread.messages) {
    const name = m.sender
      ?.split(/\s+/)
      .filter((part) => !part.includes("@"))
      .join(" ")
      .trim()
      .toLowerCase();
    if (name) {
      people.add(name);
      people.add(name.split(/\s+/)[0]);
    }
  }
  // Prefer one uniquely matching printed topic. Keep ambiguous entries with the recap.
  const words = (s) => new Set(s.toLowerCase().match(/[\p{L}\d]{4,}/gu) || []);
  const byId = new Map(thread.messages.map((m) => [m.id, m]));
  const topics = findings.map(({ track }) => {
    const first = byId.get(track.message_ids[0]);
    return {
      track,
      keys: words(first.printed?.branch ? track.title + " " + first.printed.subject : ""),
    };
  });
  const origin = findings.find((f) => f.track.message_ids.includes(last.id)).track;
  function assign(entry, state) {
    const tokens = words(entry.text);
    const matches = topics.filter(({ keys }) => [...keys].some((k) => tokens.has(k)));
    const track = matches.length === 1 ? matches[0].track : origin;
    return logDecision(entry, state, people, track);
  }
  const decisions = [
    ...log.decided.map((row) => assign(row, "Decided")),
    ...log.open.map((row) => assign(row, "Open")),
  ];
  for (const { track } of findings) {
    const open = decisions.filter((d) => d.track_id === track.id && d.state === "Open");
    if (!open.length || track.status === "Blocked") continue;
    track.status = "Waiting";
    track.reason = open[0].action;
    track.evidence = open[0].evidence;
    track.basis = "Inferred";
  }
  return { decisions, handovers: log.handovers, fromLog: true };
}

function assembleDraft(thread, findings, decisions) {
  const [main, ...branches] = findings.map((f) => f.track);
  const gates = branches.filter((t) => t.gates_main && t.status !== "Decided");
  if (gates.length) {
    main.status = "Blocked";
    main.reason = "Check dependencies on " + gates.map((t) => t.title).join(", ") + ".";
    main.basis = "Inferred";
    main.evidence = gates.flatMap((t) => t.evidence.slice(0, 1));
  }
  const messages = new Map(thread.messages.map((m) => [m.id, m.body.replace(/\s+/g, " ")]));
  for (const entry of [main, ...branches, ...decisions]) {
    if (
      !entry.evidence.length ||
      entry.evidence.some((e) => !e.quote || !messages.get(e.message_id)?.includes(e.quote))
    ) {
      throw new Error("Unmatched citation");
    }
  }
  return { title: main.title, main, branches, decisions };
}

function draftThread(thread) {
  const findings = topicGroups(thread).map(topicSignal);
  return assembleDraft(thread, findings, quickActions(thread, findings).decisions);
}

// Rare shared words carry more weight. A sender can strengthen a textual
// match but can never create one. Each email belongs to at most one group.
function relatedReplies(messages) {
  const stop = new Set(
    "this that will with your about were into would could have from then than there their need like just them what here only before after when where these those again more some been should please thanks hello they want does still team send also today wait very much next another email regards best know forward looking reply sent under over down back same first last both time meeting morning keep approved approve confirmed sign approval waiting until work example latest update check issue plan available week yesterday tomorrow friday thursday monday wednesday tuesday saturday sunday using being already call came make take asked return during hours again group while enough send against within between current signed agree without original following must has second anyone someone attached think really each every would looks need will project team".split(
      " ",
    ),
  );
  const df = new Map(),
    display = new Map();
  const vectors = messages.map((m) => {
    const entries = new Set();
    for (const word of m.body.toLowerCase().match(/[\p{L}]{4,24}/gu) || []) {
      if (stop.has(word)) continue;
      const key = word.replace(/([^s])s$/, "$1");
      if (!display.has(key)) display.set(key, word);
      entries.add(key);
    }
    for (const key of entries) df.set(key, (df.get(key) || 0) + 1);
    return entries;
  });
  const n = messages.length;
  const weight = (key) => Math.log((1 + n) / (1 + df.get(key)));
  const edges = [];
  for (let a = 1; a < n; a++)
    for (let b = 1; b < a; b++) {
      let strength = 0;
      for (const key of vectors[a]) if (vectors[b].has(key)) strength += weight(key);
      if (!strength) continue;
      const same = messages[a].sender && messages[a].sender === messages[b].sender;
      const score = (strength + (same ? 2 : 0)) / Math.log(1 + n);
      if (score > 0.95) edges.push({ a, b, score });
    }
  // Prefer tightly connected groups to long chains of pairwise matches.
  const neighbors = messages.map(() => []),
    labels = messages.map((_, i) => i);
  for (const { a, b, score } of edges) {
    const value = score ** 2;
    neighbors[a].push([b, value]);
    neighbors[b].push([a, value]);
  }
  const degrees = neighbors.map((row) => row.reduce((s, [, weight]) => s + weight, 0));
  const mass = degrees.reduce((a, b) => a + b, 0) || 1,
    totals = degrees.slice();
  for (let pass = 0; pass < 12; pass++) {
    let changes = 0;
    for (let i = 0; i < n; i++) {
      const before = labels[i];
      totals[before] -= degrees[i];
      const choices = new Map();
      for (const [j, w] of neighbors[i]) choices.set(labels[j], (choices.get(labels[j]) || 0) + w);
      let best = 0;
      for (const [label, w] of choices) {
        const gain = w - (degrees[i] * totals[label]) / mass;
        if (gain > best) {
          best = gain;
          labels[i] = label;
        }
      }
      totals[labels[i]] += degrees[i];
      if (before !== labels[i]) changes++;
    }
    if (!changes) break;
  }
  const groups = new Map();
  messages.forEach((m, i) => {
    const key = labels[i];
    if (key === labels[0]) return;
    if (!groups.has(key)) groups.set(key, { items: [], words: new Map() });
    const group = groups.get(key);
    group.items.push(m);
    for (const term of vectors[i]) group.words.set(term, (group.words.get(term) || 0) + 1);
  });
  return [...groups.values()]
    .filter((g) => g.items.length > 1)
    .sort((a, b) => b.items.length - a.items.length)
    .slice(0, 9)
    .map(({ items, words }) => {
      const names = [...words]
        .filter(([, count]) => count >= 2)
        .sort(([a, x], [b, y]) => y * weight(b) - x * weight(a))
        .slice(0, 2)
        .map(([k]) => display.get(k));
      const label = names.join(" / ") || "Related replies";
      return { title: label[0].toUpperCase() + label.slice(1), items };
    });
}
