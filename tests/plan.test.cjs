// Run with node --test tests/plan.test.cjs. No additional packages are needed.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { plan, revise, priorityFor, dueLevel, bandFor } = Function(
  fs.readFileSync("app/web/plan.js", "utf8") + ";return {plan,revise,priorityFor,dueLevel,bandFor}",
)();
const sample = () => JSON.parse(fs.readFileSync("examples/main-st.json", "utf8"));
test("hand-map urgency, blocking status and cost bands still break ties", () => {
  const b = sample();
  b.decisions.reverse();
  assert.deepEqual(
    plan(b).open.map((x) => x.track_id),
    ["A", "C", "Main"],
  );
  assert.equal(plan(b).next, "Contact City PM and City finance");
  b.decisions.find((d) => d.track_id === "C").cost = "$$";
  assert.equal(plan(b).open[0].track_id, "A");
  b.decisions.find((d) => d.track_id === "A").urgency = "Low";
  assert.equal(plan(b).open[0].track_id, "C");
});
test("confirmed decisions clear only their own dependencies", () => {
  const b = sample(),
    evidence = JSON.stringify(b.decisions[0].evidence);
  revise(b, "decision", 0, { ...b.decisions[0], state: "Decided" });
  assert.equal(plan(b).open[0].track_id, "C");
  assert.deepEqual(
    plan(b).blockers.map((x) => x.id),
    ["C"],
  );
  assert.equal(b.branches[0].status, "Decided");
  revise(b, "track", 3, { ...b.branches[2], status: "Decided" });
  assert.equal(plan(b).blockers.length, 0);
  assert.equal(plan(b).next, "Contact City PM");
  assert.equal(b.main.status, "Waiting");
  assert.equal(JSON.stringify(b.decisions[0].evidence), evidence);
});
test("owner corrections and unknowns", () => {
  const b = sample();
  revise(b, "decision", 0, { ...b.decisions[0], owner: null });
  assert.equal(plan(b).next, "Confirm missing owners");
  assert.equal(b.branches[0].owner, null);
  revise(b, "track", 1, { ...b.branches[0], owner: "City finance" });
  assert.equal(b.decisions[0].owner, "City finance");
  assert.equal(b.decisions[0].basis, "Reviewed");
});
test("reopening a decision restores the dependency and keeps sources", () => {
  const b = sample();
  const a = b.branches[0];
  revise(b, "track", 1, { status: "Decided", owner: a.owner, reason: a.reason });
  assert.doesNotMatch(a.reason, /unconfirmed/);
  revise(b, "decision", 1, { ...b.decisions[1], state: "Decided" });
  assert.equal(plan(b).blockers.length, 0);
  revise(b, "decision", 0, { ...b.decisions[0], state: "Open" });
  assert.equal(plan(b).blockers.length, 1);
  assert.equal(b.main.status, "Blocked");
  assert.equal(b.branches[0].evidence[0].message_id, "M5");
});

const { closingLog } = Function(
  fs.readFileSync("app/web/draft.js", "utf8") + ";return {closingLog}",
)();

test("a recap keeps transfers separate from decisions and cites the original bullet", () => {
  const log = closingLog({
    id: "M12",
    body: "Decisions made:\n1) Launch approved\nHandovers:\n• Keys from Jo to Kim\n- Budget to Alex\nOpen actions:\n* Send keys: Kim\nThanks",
  });
  assert.equal(log.decided.length, 1);
  assert.equal(log.open.length, 1);
  assert.equal(log.handovers.length, 2);
  assert.deepEqual(log.handovers[0].evidence, [
    { message_id: "M12", quote: "• Keys from Jo to Kim" },
  ]);
});

const inputs = (impact, deadline, dependency, risk) => ({
  impact,
  deadline,
  dependency,
  risk,
  confidence: "Medium",
  reason: "Fixture",
});
const rate = (...f) => priorityFor({ priority: inputs(...f) });
test("factor weights, half rounding, and band boundaries", () => {
  assert.equal(rate(0, 0, 0, 0).score, 0);
  assert.equal(rate(4, 4, 4, 4).score, 100);
  assert.equal(rate(4, 0, 0, 0).score, 30);
  assert.equal(rate(0, 4, 0, 0).score, 25);
  assert.equal(rate(0, 0, 4, 0).score, 25);
  assert.equal(rate(0, 0, 0, 4).score, 20);
  assert.equal(rate(4, 3, 3, 4).score, 88);
  assert.deepEqual([39, 40, 64, 65, 84, 85].map(bandFor), [
    "Low",
    "Medium",
    "Medium",
    "High",
    "High",
    "Critical",
  ]);
});
test("missing evidence is distinct from a confirmed zero", () => {
  const x = rate(null, null, null, null);
  assert.equal(x.known, 0);
  assert.equal(x.score, 50);
  assert.equal(x.impactBand, "Unclear");
  assert.equal(rate(0, 0, 0, 0).known, 4);
  assert.equal(rate(0, 0, 0, 0).impactBand, "Low");
});
test("dated clues use the last mail, not today's clock", () => {
  const ref = "2026-03-01 10:00";
  assert.deepEqual(
    ["by 3 Mar", "by Mar 6", "due 2026-03-14", "until 25 Mar", "due 28 Feb"].map((s) =>
      dueLevel(s, ref),
    ),
    [4, 3, 2, 1, 4],
  );
  assert.equal(dueLevel("by 5 Mar", null), null);
  assert.equal(dueLevel("by Jan 2", "2026-12-27"), null);
  assert.equal(dueLevel("not urgent", ref), 0);
  assert.equal(dueLevel("need an answer today", ref), 4);
});
test("rank actions individually, even under the same topic", () => {
  const b = sample(),
    [first, second, third, closed] = b.decisions;
  for (const d of b.decisions) {
    d.urgency = null;
    d.cost = null;
  }
  first.priority = inputs(1, 0, 0, 1);
  first.owner = null;
  second.priority = inputs(2, 2, 2, 2);
  third.track_id = first.track_id;
  third.priority = inputs(4, 4, 4, 3);
  closed.priority = inputs(4, 4, 4, 4);
  const old = JSON.stringify(b);
  const ranked = plan(b);
  assert.deepEqual(ranked.open, [third, second, first]);
  assert.equal(ranked.next, "Start with City PM");
  assert.equal(ranked.ratings.size, 3);
  assert.equal(JSON.stringify(b), old);
  assert.equal(ranked.ratings.get(third).score, 95);
  assert.equal(ranked.ratings.get(third).urgency, "Critical");
  assert.equal(ranked.ratings.get(first).urgency, "Low");
});
test("human override precedes numeric score, automatic restores it and keeps evidence", () => {
  const b = sample(),
    a = b.decisions[0],
    source = JSON.stringify(a.evidence);
  revise(b, "decision", 0, { ...a, priority: inputs(4, 4, 4, 4), urgency: "Low" });
  assert.equal(plan(b).open.at(-1), a);
  assert.equal(plan(b).ratings.get(a).computed, "Critical");
  revise(b, "decision", 0, { ...a, urgency: null });
  assert.equal(plan(b).open[0], a);
  revise(b, "decision", 0, { ...a, priority: inputs(1, 1, 1, 1) });
  assert.equal(plan(b).ratings.get(a).score, 25);
  assert.equal(JSON.stringify(a.evidence), source);
});
test("quick signals distinguish gates, flexible work and unknowns", () => {
  const quick = (quote) => priorityFor({ evidence: [{ quote }] }, { gates_main: false });
  assert.equal(quick("Launch is blocked until approval today.").urgency, "Critical");
  assert.equal(quick("Optional colour change, no rush.").urgency, "Low");
  assert.equal(quick("No impact. No penalty.").risk, 0);
  assert.equal(quick("Check dates.").known, 0);
  assert.equal(quick("Please confirm the contract.").quoted_cost, null);
  assert.equal(quick("Please approve the EUR 480 fee.").quoted_cost, "EUR 480");
  assert.equal(quick("The fee saves EUR 100.").quoted_cost, null);
  assert.equal(quick("Check the fee of $120 or $200.").quoted_cost, null);
  assert.equal(quick("A signature is required today.").urgency, "High");
});
