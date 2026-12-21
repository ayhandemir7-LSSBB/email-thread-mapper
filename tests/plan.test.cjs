// Run with node --test tests/plan.test.cjs. No additional packages are needed.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { plan, revise } = Function(
  fs.readFileSync("app/web/plan.js", "utf8") + ";return {plan,revise}",
)();
const sample = () => JSON.parse(fs.readFileSync("examples/main-st.json", "utf8"));
test("first action and order by dependencies, urgency, then cost", () => {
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
