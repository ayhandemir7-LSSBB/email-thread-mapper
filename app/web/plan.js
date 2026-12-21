// Relative, editable estimates. Only original evidence can be a source.
const factors = [
  ["impact", "Business impact", 30],
  ["deadline", "Deadline proximity", 25],
  ["dependency", "Blocking dependencies", 25],
  ["risk", "Risk of delay", 20],
];
const bands = ["Critical", "High", "Medium", "Low"];
function bandFor(score) {
  return score >= 85 ? "Critical" : score >= 65 ? "High" : score >= 40 ? "Medium" : "Low";
}

// Use the conversation's date, never the device clock. Skip ambiguous dates.
function dueLevel(text, reference) {
  if (/\b(no rush|not urgent|no deadline|whenever convenient|flexible deadline)\b/i.test(text))
    return 0;
  if (/\b(today|tomorrow|urgent|asap|immediately|overdue|by end of day)\b/i.test(text)) return 4;
  if (!reference || !/\b(?:19|20)\d{2}\b/.test(reference)) return null;
  const date = reference.match(
    /\b\d{4}-\d\d-\d\d\b|\b\d{1,2} [a-z]{3,9} \d{4}\b|\b[a-z]{3,9} \d{1,2},? \d{4}\b/i,
  );
  const due = text.match(
    /\b(?:due(?: by| on)?|before|by|until|deadline)\s*:?\s*(\d{4}-\d\d-\d\d|\d{1,2} [a-z]{3,9}(?: \d{4})?|[a-z]{3,9} \d{1,2}(?:,? \d{4})?)\b/i,
  );
  if (!date || !due) return null;
  const year = date[0].match(/\d{4}/)[0];
  const explicit = /\d{4}/.test(due[1]);
  const utc = (s) => Date.parse(s.replace(/(\d{4})-(\d\d)-(\d\d)/, "$2/$3/$1") + " 00:00 GMT");
  const days = (utc(due[1] + (explicit ? "" : " " + year)) - utc(date[0])) / 86400000;
  if (!Number.isFinite(days) || (!explicit && Math.abs(days) > 180)) return null;
  return days <= 2 ? 4 : days <= 7 ? 3 : days <= 14 ? 2 : 1;
}

// Show an explicit price only when the cited wording identifies a single cost.
function quotedPrice(text) {
  if (
    !/\b(fee|fees|costs?|quote|price|invoice|charge|payment|pay)\b/i.test(text) ||
    /\b(sav(?:e|es|ing|ings)|budget|revenue|discount|refund|no cost)\b/i.test(text)
  )
    return null;
  const prices = text.match(
    /(?:[$€£¥]|\b(?:EUR|USD|GBP|CAD|AUD|CHF|JPY|INR))\s*\d+(?:[., ]\d+)*(?!\w)|\b\d+(?:[., ]\d+)*\s*(?:[$€£¥]|(?:EUR|USD|GBP|CAD|AUD|CHF|JPY|INR)\b)/gi,
  );
  return prices?.length === 1 ? prices[0] : null;
}

// Local text signals are deliberately conservative. Do not copy a branch's
// urgency onto every separate item in a closing list.
function textAssessment(d, track, thread) {
  const text = d.evidence.map((e) => e.quote).join(" ");
  const signoff =
    /\b(signature|sign-off|permit|legal review|regulatory review|authorisation|authorization)\b/i.test(
      text,
    );
  const optional = /\b(optional|nice to have|low priority|cosmetic|minor change|can wait)\b/i.test(
    text,
  );
  const report =
    /\b(report|readout|summary|documentation|agenda|team meeting|contact sheet)\b/i.test(text);
  const customer =
    /\b(customers?|rollout|launch|compliance|safety|regulatory|personal data)\b/i.test(text);
  const gate = track?.gates_main && track.status !== "Decided";
  const independent =
    /\b(independent of|no longer blocks?|does not (?:block|affect)|no impact)\b/i.test(text);
  const blocked =
    !independent &&
    /\b(cannot (?:start|open|proceed)|blocked until|on hold until|blocks? (?:the )?(?:launch|release|opening))\b/i.test(
      text,
    );
  const date = thread?.warnings?.some((w) => /dates are missing/i.test(w))
    ? null
    : thread?.messages.at(-1)?.date;
  const deadline = dueLevel(text, date);
  let dependency = null,
    impact = null;
  if (independent || optional) dependency = 0;
  else if (blocked) dependency = 4;
  else if (gate) dependency = 3;
  else if (signoff) dependency = 2;
  if (/\bno impact\b/i.test(text)) impact = 0;
  else if (optional) impact = 1;
  else if (blocked) impact = 4;
  else if (customer || signoff || (gate && !independent)) impact = 3;
  else if (report) impact = 2;
  const risk = /\b(?:no risk|without penalty|no penalty|no downside)\b/i.test(text)
    ? 0
    : /\b(penalt(?:y|ies)|outage|shutdown|miss the window)\b/i.test(text)
      ? 4
      : null;
  const signals = [];
  if (blocked) signals.push("The cited message describes a blocker.");
  else if (independent) signals.push("The email separates this from the main work.");
  else if (optional) signals.push("The message suggests this can wait.");
  else if (gate)
    signals.push("This branch holds up the main work. Check whether this action is required.");
  else if (signoff) signals.push("A review or signature may hold up other work.");
  else if (customer) signals.push("The email suggests a wider business impact.");
  else if (report) signals.push("This appears to be a team deliverable.");
  if (deadline !== null)
    signals.push(
      [
        "Timing is flexible.",
        "Due more than two weeks out.",
        "Due within two weeks.",
        "Due within a week.",
        "Time-sensitive or due within two days. Check completion.",
      ][deadline],
    );
  if (risk) signals.push("The email flags a potential consequence of delay.");
  if (risk === 0) signals.push("The wording suggests little risk from delay.");
  return {
    impact,
    deadline,
    dependency,
    risk,
    effort: /\b(one click|a few minutes|ten minutes|one hour)\b/i.test(text) ? "Small" : null,
    quoted_cost: quotedPrice(text),
    confidence: "Low",
    reason: signals.join(" ") || "No clear priority signals. Confirm the impact and timing.",
  };
}

function priorityFor(d, track, thread) {
  const input = d.priority || textAssessment(d, track, thread);
  const known = factors.filter(([k]) => input[k] != null).length;
  const score = Math.round(
    factors.reduce((sum, [k, , weight]) => sum + weight * (input[k] ?? 2), 0) / 4,
  );
  const computed = bandFor(score);
  const urgency = bands.includes(d.urgency) ? d.urgency : computed;
  const impactBand =
    input.impact == null
      ? "Unclear"
      : input.impact >= 3
        ? "High"
        : input.impact === 2
          ? "Medium"
          : "Low";
  return {
    ...input,
    known,
    score,
    computed,
    urgency,
    impactBand,
    reason: input.reason || "Review the cited emails for priority signals.",
  };
}

function plan(brief, thread) {
  const tracks = [brief.main, ...brief.branches];
  const rank = (v, values) => (v == null ? values.length : values.indexOf(v));
  const gates = new Set(
    brief.branches.filter((t) => t.gates_main && t.status !== "Decided").map((t) => t.id),
  );
  const open = brief.decisions.filter((d) => d.state === "Open");
  const ratings = new Map(
    open.map((d) => [
      d,
      priorityFor(
        d,
        tracks.find((t) => t.id === d.track_id),
        thread,
      ),
    ]),
  );
  open.sort((a, b) => {
    const x = ratings.get(a),
      y = ratings.get(b);
    return (
      bands.indexOf(x.urgency) - bands.indexOf(y.urgency) ||
      y.score - x.score ||
      Number(gates.has(b.track_id)) - Number(gates.has(a.track_id)) ||
      rank(a.cost, ["$", "$$", "$$$"]) - rank(b.cost, ["$", "$$", "$$$"])
    );
  });
  const blockers = tracks.filter((t) => gates.has(t.id));
  const owners = Array.from(new Set(open.map((d) => d.owner).filter(Boolean)));
  const next = !open.length
    ? blockers.length
      ? "Review unresolved dependencies"
      : "Check the final decisions"
    : !open[0].owner
      ? "Confirm missing owners"
      : owners.length <= 2 && open.every((d) => d.owner)
        ? "Contact " + owners.join(" and ")
        : "Start with " + open[0].owner;
  return {
    tracks,
    blockers,
    open,
    next,
    ratings,
    done: brief.decisions.filter((d) => d.state === "Decided"),
  };
}

// Keep independent decisions independent. Synchronise only an unambiguous single
// side-track decision, as disclosed to the reviewer in the form.
function revise(brief, kind, index, changes) {
  const { tracks, blockers } = plan(brief);
  const decision = kind === "decision";
  const item = decision ? brief.decisions[index] : tracks[index];
  const track = decision ? tracks.find((t) => t.id === item.track_id) : item;
  const linked = brief.decisions.filter((d) => d.track_id === track.id);
  const previousState = decision ? item.state : item.status;
  const previousReason = track.reason;
  const ownerChanged = changes.owner !== item.owner;
  const stateChanged = previousState !== (decision ? changes.state : changes.status);
  Object.assign(item, changes, { basis: "Reviewed" });
  if (linked.length === 1 && track !== brief.main && (ownerChanged || stateChanged)) {
    const partner = decision ? track : linked[0];
    partner.basis = "Reviewed";
    if (ownerChanged) partner.owner = item.owner;
    if (stateChanged && decision) {
      track.status = item.state === "Decided" ? "Decided" : "Waiting";
      track.reason =
        item.state === "Decided"
          ? "Reviewer confirmed the decision."
          : "Reviewer reopened the decision.";
    } else if (stateChanged) {
      linked[0].state = track.status === "Decided" ? "Decided" : "Open";
      if (track.reason === previousReason) {
        track.reason =
          track.status === "Decided"
            ? "Reviewer confirmed the decision."
            : "Reviewer updated this status. Check the original evidence.";
      }
    }
  }
  const after = plan(brief);
  if (!blockers.length && after.blockers.length && brief.main.status !== "Blocked") {
    brief.main.status = "Blocked";
    brief.main.reason = "An unresolved dependency is holding up the main line.";
    brief.main.basis = "Inferred";
  }
  if (
    track !== brief.main &&
    blockers.length &&
    !after.blockers.length &&
    brief.main.status === "Blocked"
  ) {
    brief.main.status = after.open.length ? "Waiting" : "Unknown";
    brief.main.reason = after.open.length
      ? "Side dependencies cleared. Review remaining decisions."
      : "Side dependencies cleared. Confirm readiness.";
    brief.main.basis = "Inferred";
  }
}
