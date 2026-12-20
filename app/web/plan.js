// Pure presentation logic. Never modify the recovered email timeline.
function plan(brief) {
  const tracks = [brief.main, ...brief.branches];
  const rank = (v, values) => (v == null ? values.length : values.indexOf(v));
  const gates = new Set(
    brief.branches.filter((t) => t.gates_main && t.status !== "Decided").map((t) => t.id),
  );
  const open = brief.decisions.filter((d) => d.state === "Open");
  open.sort(
    (a, b) =>
      Number(gates.has(b.track_id)) - Number(gates.has(a.track_id)) ||
      rank(a.urgency, ["High", "Medium", "Low"]) - rank(b.urgency, ["High", "Medium", "Low"]) ||
      rank(a.cost, ["$", "$$", "$$$"]) - rank(b.cost, ["$", "$$", "$$$"]),
  );
  const blockers = tracks.filter((t) => gates.has(t.id));
  const owners = Array.from(new Set(open.map((d) => d.owner).filter(Boolean)));
  const next = !open.length
    ? blockers.length
      ? "Review unresolved dependencies"
      : "Check the final decisions"
    : open.some((d) => !d.owner)
      ? "Confirm missing owners"
      : owners.length <= 2
        ? "Contact " + owners.join(" and ")
        : "Start with " + open[0].owner;
  return { tracks, blockers, open, next, done: brief.decisions.filter((d) => d.state === "Decided") };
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
