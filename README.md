# Email Thread Mapper

Turn one long, multi-stakeholder email thread into a one-page track map: how the topic moved and split, where it got stuck, which decisions were made, which are still open and who owns them, and the fastest way to unblock it.

**Status:** idea and pitch ready (December 2026). Build starts next.

<p>
  <img src="visuals/1-how-it-works.png" width="240" alt="How it works: send the thread, the app reads all of it, you get one clear page">
  <img src="visuals/2-thread-map.png" width="240" alt="Example thread drawn as a track map with side topics, signals and a stopped main line">
  <img src="visuals/3-unblock-plan.png" width="240" alt="Example unblock plan: open decisions ranked by owner, urgency and rough cost">
</p>

## The problem

Client problems often reach an engineering lead as one long email thread. The client, contractors, utilities, operators, finance and the lead's own team all reply in the same chain. Before the first meeting, someone has to rebuild the story by hand: what happened, what was decided, what is blocked, and who has to act.

## The idea

1. **Input:** forward the last email of the thread (it carries the quoted history), or connect the inbox so the app sees the whole thread and its attachments.
2. **Processing:** the app rebuilds the timeline, finds where the topic split into side topics, spots blockers, and lists decisions with their owners.
3. **Output:** one page with
   - a **thread map**, drawn like a rail track diagram: each side topic is a track, each status a signal (green decided, amber waiting, red blocked);
   - **blockers:** where it got stuck, and why;
   - **decisions:** made and still open, each with an owner;
   - an **unblock plan:** open decisions ranked by priority, urgency and rough cost, with the fastest path.

First target user: an engineering director in rail (Canada) who often meets a client problem first as one long email thread.

## What's in this repo

| Path | What it is |
|---|---|
| `docs/project-idea.md` | Full write-up: problem, user, solution, worked example, MVP proposal, data and compliance checks, open questions, and everything done so far (pitch messages, visuals, video, deck) |
| `visuals/` | Three phone-sized pictures (1080x1920): how it works, thread map example, unblock plan example |
| `pitch/thread-map-pitch.mp4` | 24 s vertical pitch video with music |
| `pitch/thread-map-pitch-poster.jpg` | Poster frame of the video |
| `pitch/thread-map-pitch.pptx` | 5-slide pitch deck with speaker notes |
| `pitch/video-storyboard.md` | Storyboard and sound plan of the video |
| `pitch/share-copy.txt` | Caption to send with the video |

The example thread in every visual (a grade crossing upgrade with a City PM, contractor, utility, operator and city finance) is made up.

## Next steps

1. Get one old, closed thread from the first user, names removed, and map it by hand to test the output format.
2. Decide the MVP Musts (proposal in `docs/project-idea.md`, section 6).
3. Write the planning docs (project structure, agents.md) and start building on a branch.
