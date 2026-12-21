# Email Thread Mapper: project idea

**Date:** 20 December 2026  
**Owner:** Ayhan Demir  
**Original scope** · This document preserves the December 2026 pitch. The [live pilot](../README.md#hosted-pilot) now supports public examples, signed-in preview of PDF, EML and pasted text, browser quick maps and optional provider analysis. See the [current MVP](../mvp/README.md) and [board](../board/README.md) for shipped scope. Inbox access, forwarding and attachments remain outside the pilot.

## 1. One-line summary

Forward the last email of a long client thread and get back one page that shows how the topic moved, where it is stuck, which decisions are open, who owns them, and the fastest way to unblock it.

## 2. Problem

**Context.** Client problems often arrive as one long, multi-stakeholder email thread: client, contractor, utility, operator, finance and the own team all reply in the same chain. Often this thread is the first intake.

**Cost for the user**
- Hours rebuilding the story before the first meeting
- Walking in half-briefed
- Chasing the loudest email, not the real blocker

**Cost for the business**
- Decisions stall between silos when no owner is named
- Missed work windows push the schedule
- Rework, cost disputes and strained client trust

**Evidence used in the pitch.** McKinsey Global Institute, *The social economy* (July 2012): the average interaction worker spends an estimated 28% of the workweek managing email and nearly 20% looking for internal information or tracking down colleagues. Source: https://www.mckinsey.com/industries/high-tech/our-insights/the-social-economy

**Example cost (assumption, not measured).** 2 h to rebuild each thread x 4 new threads a month x 12 months = 96 h a year, about 2.4 working weeks. Range 48 to 192 h with 1 to 4 h per thread. Replace with the first user's real numbers.

## 3. Target user

- **First user:** an engineering director in rail (Canada) who receives client problems from several parties, often first as one email thread.
- **Later:** project and engineering leads, PMs, consultants and account managers who inherit long threads.

## 4. Solution

### Input
- **Option A:** forward or upload the last email (.eml or .msg). The quoted history inside it carries the thread.
- **Option B:** inbox access (for example Outlook / Microsoft 365 or Gmail) to read the full thread and its attachments.

### Output: one page
1. **Thread map** (track diagram): the core topic is the main line, side topics are tracks, emails are stations, and signals show status (green decided, amber waiting, red blocked).
2. **Blockers:** where it stopped, why, and since when.
3. **Decision log:** decisions made (by whom, when) and decisions still open (owner).
4. **Unblock plan:** open decisions ranked by priority, urgency and a rough cost band ($, $$, $$$), plus the fastest path. The user confirms the estimates.

### What makes it different
- **Structure, not a summary:** every side topic gets its own track, in date order.
- **Status at a glance:** decided, waiting or blocked, each with an owner.
- **Ends with an action:** the right blocker first.

## 5. Worked example (used in all visuals, made up)

Thread: "RE: RE: FW: Main St grade crossing upgrade"

| Date | From | Message | Track |
|---|---|---|---|
| Mar 3 | City PM (client) | Crossing gates fail in cold weather. Upgrade before winter? | Main line |
| Mar 10 | Your signals lead | Proposes new gates and a signal house upgrade | Main line |
| Mar 18 | Contractor | Buried hydro line in the way | A Utilities |
| Mar 28 | Utility | Can move it, needs a city permit | A Utilities |
| Mar 21 | Contractor | Needs 2 night work windows | B Track time |
| Apr 4 | Operator | OK after the June timetable change | B Track time |
| Apr 9 | City finance | Who pays for the signal house? | C Cost split |
| Apr 16 | Your team | Sent the cost breakdown | C Cost split |

**Status:** A is blocked (permit not requested, owner City PM). B is decided (night windows in June, by the operator). C is waiting (no reply for 3 weeks, owner City finance). Main line stopped: installation can't start until A and C are cleared.

**Open decisions, ranked**

| # | Decision needed | Owner | Urgency | Rough cost | Note |
|---|---|---|---|---|---|
| 1 | Request the utility relocation permit | City PM | High | $ | Unblocks A Utilities |
| 2 | Agree who pays for the signal house | City finance | High | $$$ | Unblocks C Cost split |
| 3 | Approve the Mar 10 upgrade proposal | City PM | Medium | $$ | Never confirmed in the thread |

**Insight:** all 3 open decisions sit with the City, so one call with the City PM and City finance unblocks the whole thread.

**Fastest path:** now, one call with City PM and City finance; next, permit filed, cost split agreed, proposal signed; then, order the gates and the signal house; June, install in the agreed night windows.

## 6. MVP proposal (to decide when the build starts)

**Musts (proposal)**
- **M1 Parse:** upload one .eml or .msg file (or paste the thread text) and split it into single messages (sender, date, body), oldest first.
- **M2 Extract:** an LLM fills a fixed JSON schema: messages, side topics (tracks), decisions made, open decisions with owners, and blockers. Every item points to the message it came from.
- **M3 Show:** thread map (track diagram), decision table and unblock plan on one page.
- **M4 Confirm:** the user can correct owners, status, urgency and cost before sharing.

**Later**
- Inbox connection (Microsoft Graph or Gmail API) and attachments (PDF, Office files)
- Export of the page as PNG or PDF
- Evaluation set of anonymized threads: accuracy of extracted decisions, owners and blockers (LLM-as-judge plus manual checks)

**Proposed stack (from the bootcamp stack, to confirm):** Python 3.12, OpenAI gpt-4o-mini with JSON-schema output, Gradio UI, GitHub, Render for a demo. The map can be rendered as HTML, like the visuals.

## 7. Data, privacy and compliance (check before using real threads)

- Client emails can be confidential or under NDA. Start with old, closed threads, names removed, shared with the user's permission.
- Check which privacy rules apply where the data is processed (Canada for the user, Germany for the builder, so GDPR as well) and the LLM provider's data terms (retention, use for training).
- EU AI Act: likely minimal risk, as a productivity tool that makes no decisions about people. Confirm with a classification check before any launch.
- Keep a human in the loop: the app suggests, the user confirms. Urgency and cost are first estimates.

## 8. Risks and open questions

**Risks**
- Parsing: quoted history looks different per mail client (Outlook, Gmail), language and inline replies.
- Invented decisions or owners: link every item to its source message and flag low confidence.
- Cost: threads rarely state costs. Keep rough bands and let the user set them.

**Questions for the first user**
- Which mail client does he use?
- How long is a typical thread, and how many parties are in it?
- What should the page show first?
- Can he share one old thread with names removed?
- Who else in his team would use it?

## 9. Work done so far (20 December 2026)

1. **Pitch message** to the first user, in two versions (full text below).
2. **Three visuals** on a private claude.ai design canvas: How it works, Thread map, Unblock plan. Canvas: https://claude.ai/artifact/RdL8QxxaSLNC69ig1iytLp. PNG copies are in `visuals/`.
3. **Pitch video** (24 s, vertical 1080x1920, 120 BPM, made with the /brag-slim skill): `pitch/thread-map-pitch.mp4`. Storyboard in `pitch/video-storyboard.md`, caption in `pitch/share-copy.txt`. Angle: emails from six silos pile up, snap into the track map, signals light up, and it ends on "Every open decision sits with the City. One call clears it."
4. **Pitch deck** (5 slides with speaker notes): `pitch/thread-map-pitch.pptx`. Slides: one thread, six silos; what a messy thread costs; one email in, one map out; every silo becomes a track; hit the right blocker first.

**Design choices**
- Rail track metaphor (tracks, splits, signals, "main line stopped") so the first user reads it in his own language.
- Canadian wording in the example: grade crossing, hydro line.
- Colors: navy #0E1A2B, rail blue #1F4E8C, light ground #F4F6F9, signal green, amber and red. Fonts: Space Grotesk and Inter in the visuals and video, Arial in the deck.

### Pitch message, version 1: Share the idea

```text
Hey [Name],

You mentioned how frustrating it is when your first intake on a client problem is just one long email thread. I had an idea for exactly that.

How it would work:
1. Forward the last email of the thread (or give it inbox access, so it sees the whole thread plus attachments).
2. It gives you back a one-page map of the thread.

On that map:
• How the topic started, moved and split into side topics
• Where it got stuck, and why
• Which decisions were made, and by whom
• Which decisions are still open, and who has to make them to unblock things
• The open decisions ranked by priority, urgency and rough cost, with the fastest path to unblock

So you walk into the first client meeting with the full picture, instead of digging through the thread.

I made 3 quick sketches (attached). Would this help you? What would you want it to show first?
```

### Pitch message, version 2: Offer a demo

```text
Hey [Name],

You mentioned how frustrating it is when your first intake on a client problem is just one long email thread. I have an idea for that, and I'd like to build it for you.

You forward the last email of the thread (or give it inbox access to see the whole thread plus attachments). It gives you back a one-page map:
• How the topic started, moved and split
• Where it got stuck, and why
• Decisions made, and by whom
• Decisions still open, and who has to make them to unblock things
• Open decisions ranked by priority, urgency and rough cost, with the fastest path to unblock

So you walk into the first client meeting with the full picture, instead of digging through the thread.

3 quick sketches attached. If you send me one old, closed thread with the names removed, I'll build the map for it so you can judge if it's useful. I just built an AI email triage tool as my bootcamp capstone, so this is very close to what I'm doing now.
```

### Original idea notes (Ayhan, 20 December 2026, lightly edited)

> Imagine an app.
>
> **Input:** you upload the last email in the email thread (or give access to your inbox, so it can see the whole thread and attachments).
>
> **Output:** a full email thread tree as a visual flowchart. Step by step, how the topic progressed and forked, where it hit a roadblock and stopped, which decisions were made, and which decisions need to be made by whom to unblock the missing points.
>
> **Why:** instead of spending a lot of time when you meet a client and follow everything in one email thread, the app makes intake easier and structured. All decisions get a priority ranking, cost estimate, urgency and a solution map with the most efficient way.

## 10. Original next steps

1. Send the pitch (message plus video or deck) to the first user.
2. Ask for one old thread, names removed, and map it by hand first to test the format.
3. Decide the MVP Musts, write `project_structure.md` and `AGENTS.md`, and start building on a branch.
