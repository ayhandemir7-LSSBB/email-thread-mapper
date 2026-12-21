# Repository guide

[Home](../README.md) · [Board](../board/README.md) · [Engineering rules](../AGENTS.md) · [Live demo](https://email-thread-mapper.onrender.com/)

## Find the right file

| Area | Start with | What belongs there |
| --- | --- | --- |
| Planning | [Board](../board/README.md) · [MVP](../mvp/README.md) · [Delivery cards](../project_structure.md) | Current work, owners and acceptance criteria |
| Project history | [Decisions](../board/decisions/README.md) · [Feature requests](../board/feature-requests/README.md) | D numbers identify decisions and approvals. FR numbers identify future work and its evidence. |
| Walkthrough | [Demo kit](../demo/README.md) · [Sarah video](../demo/Email-Thread-Mapper-Sarah.mp4) | Current cut and timed script, voice track in `demo/narration/` and earlier cut in `demo/original/` |
| Business | [Go to market](../gtm/README.md) · [ROI](../roi/README.md) | Pilot questions, adoption measures, assumptions and break-even |
| Governance | [GDPR](../gdpr/README.md) · [EU AI Act](../eu-ai-act/README.md) · [Data flow](data-handling.md) | Reviews, roles, risks and technical boundaries |
| Measurement | [Quality](quality.md) · [Benchmarks](../benchmarks/v1/README.md) · [Evaluation](evaluation.md) | Reference outcomes, historical scores and repeatable checks |
| Interface | [Web](../app/web/) · [Screenshots](screenshots/) | Branch layout, loading, review and the phone interface |
| Application | [App](../app/) · [Tests](../tests/) | Parser, evidence, optional provider, access and offline tests |
| Operations | [Hosting](hosting.md) · [Deploy](../deploy/) · [Scripts](../scripts/) | Render settings, guest access, generation and release checks |
| Product origins | [Brief](project-idea.md) · [Examples](../examples/) · [Visuals](../visuals/) · [Pitch](../pitch/) | Source material, original concept and the eight-message hand map |

## How a request moves through the app

1. **Entry.** [Gradio](../app/__main__.py) runs locally. [Starlette](../app/hosted.py) serves public examples, a protected workspace and the web assets. [Access](../app/access.py) checks credentials, ignoring the optional username.
2. **Intake.** The hosted [preview process](../app/preview.py) calls the [parser](../app/intake.py). The workspace returns a timeline to the browser. The session keeps a digest to match a later analysis request. **Try the sample PDF** opens the eight-message practice path only.
3. **Map.** [View](../app/web/view.js) manages intake, preview and working state. [Draft](../app/web/draft.js) runs quick-map rules in the browser. Optional provider requests go through [service](../app/service.py) and [analysis](../app/analysis.py). For 12 or more messages, [passages](../app/passages.py) builds an index for this request and resolves the selected excerpts from the source. Analysis validates citations and timeline coverage before returning any brief.
4. **Review.** [Flow](../app/web/flow.js) builds the progress display, connector paths, branch sheets and email controls. [Priority](../app/priority.py) defines the model inputs to the matrix and checks cited prices. [Plan](../app/web/plan.js) applies the four weights, estimates missing assessments locally and reorders actions after corrections. The current tab holds working edits.
5. **Verify.** [Evaluation](../scripts/evaluate.py) tests the rules on [synthetic threads](../benchmarks/v1/threads/). Those source files also power the public examples. Keep them available at startup. The answer key stays outside the web bundle.

## Release path

Develop on a feature branch, follow the [engineering guide](../AGENTS.md) and submit a pull request. After an approved merge, Render builds from `main` using [hosted dependencies](../requirements-hosted.txt). The separate [local requirements](../requirements.txt) add Gradio. [Development requirements](../requirements-dev.txt) include test and sample-generation tools. See [quality](quality.md) for reproduction and [hosting](hosting.md) for verification.
