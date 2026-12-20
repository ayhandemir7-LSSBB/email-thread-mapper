// Pure presentation logic. Never modify the recovered email timeline.
function plan(brief) {
  const tracks = [brief.main, ...brief.branches];
  const rank = (v, values) => v == null ? values.length : values.indexOf(v);
  const gates = new Set(brief.branches.filter(t => t.gates_main && t.status !== "Decided").map(t => t.id));
  const open = brief.decisions.filter(d => d.state === "Open");
  open.sort((a,b) => Number(gates.has(b.track_id)) - Number(gates.has(a.track_id))
    || rank(a.urgency, ["High","Medium","Low"]) - rank(b.urgency, ["High","Medium","Low"])
    || rank(a.cost, ["$","$$","$$$"]) - rank(b.cost, ["$","$$","$$$"]));
  const blockers = tracks.filter(t => gates.has(t.id));
  const owners = Array.from(new Set(open.map(d => d.owner).filter(Boolean)));
  const next = !open.length ? (blockers.length ? "Review unresolved dependencies" : "Check the final decisions")
    : open.some(d => !d.owner) ? "Confirm missing owners"
    : owners.length <= 2 ? "Contact " + owners.join(" and ") : "Start with " + open[0].owner;
  return {tracks, blockers, open, next, done:brief.decisions.filter(d=>d.state==="Decided")};
}
