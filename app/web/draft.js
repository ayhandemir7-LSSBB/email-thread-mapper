// An inspectable first pass, run in the current tab. No network or reference data.
function topicGroups(thread) {
  const clean = (s) => s.trim().replace(/\s+/g, " ");
  const headings = new Map(),
    phrases = new Map();
  thread.messages.forEach((m) => {
    const body = m.body.replace(/^(?:hi|hello|dear|good morning)\b[^\n]{0,55},\s*\n+/i, "");
    const heading = body.match(
      /^(?:re\s*:\s*)?([\p{L}][\p{L}\d &/'-]{1,39}?)(?:\s*[:–—]|\s+-)\s+/iu,
    );
    if (
      !heading ||
      /^(hi|hello|thanks|note|subject|from|date|cc|to|sent|re|fwd?|action|update|decision|owner|status|priority|question|warning)$/i.test(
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
  // Free-form mail may have no topic headings. Repeated content-word pairs
  // are weaker clues. Leave uncertain messages on the main line.
  if (!primary.length && thread.messages.length >= 4) {
    const stop = new Set(
      "this that will with your about were into would could have from then than there their need like just them what here only before after when where these those again more some been should please thanks hello they want does still team send also today wait very much have next another email regards best know forward looking reply sent".split(
        " ",
      ),
    );
    for (const m of thread.messages.slice(1)) {
      const words = m.body.toLowerCase().match(/[\p{L}]+/gu) || [];
      const seen = new Set();
      for (let i = 1; i < words.length; i++) {
        const a = words[i - 1],
          b = words[i];
        if (
          a.length < 4 ||
          b.length < 4 ||
          a.length > 20 ||
          b.length > 20 ||
          stop.has(a) ||
          stop.has(b)
        )
          continue;
        const key = a + " " + b;
        if (seen.has(key)) continue;
        seen.add(key);
        if (!phrases.has(key)) phrases.set(key, []);
        phrases.get(key).push(m);
      }
    }
    const used = new Set();
    for (const [phrase, all] of [...phrases].sort((a, b) => b[1].length - a[1].length)) {
      if (all.length > thread.messages.length * 0.8) continue;
      const items = all.filter((m) => !used.has(m));
      if (items.length < 2) continue;
      primary.push({ title: phrase[0].toUpperCase() + phrase.slice(1), items });
      items.forEach((m) => used.add(m));
      if (primary.length === 9) break;
    }
  }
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
    const clauses = body.split(/(?<=[.!?])\s+(?=[\p{Lu}])/u);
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
      const reopened = matches(/\b(?:reopen(?:ed|ing)?|withdrawn|revoked|rescinded)\b/i);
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
      else if (waiting && !matches(/\b(?:no longer|not waiting|not awaiting|already approved)\b/i))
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
  return { track, signal };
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
  return assembleDraft(thread, findings, findings.map(assignDecision).filter(Boolean));
}
