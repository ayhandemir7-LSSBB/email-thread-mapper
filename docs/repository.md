# Repository guide

Use the [public demo](https://email-thread-mapper.onrender.com/) to explore a fictional case, or [sign in](https://email-thread-mapper.onrender.com/workspace) to preview an authorised, redacted export.

| Directory | Contents |
| --- | --- |
| [app](../app/) | The local and hosted entry points, login, parser and evidence checks |
| [app/web](../app/web/) | Shared thread map, ranking logic, review controls and hosted sign-in page |
| [tests](../tests/) | Offline Python and JavaScript checks, including access and consent |
| [scripts](../scripts/) | Deployment checks using fictional material |
| [deploy](../deploy/) | Render settings for the existing free web service and its project |
| [examples](../examples/) | The two-page PDF, its text and the manual brief |
| [docs](./) | Product brief, [hosting](hosting.md), [data handling](data-handling.md) and [evaluation](evaluation.md) |
| [visuals](../visuals/) | Concept illustrations |
| [pitch](../pitch/) | Pitch deck, video and storyboard |

## How a request moves through the app

1. The public page loads the hand-mapped sample. Review changes stay in that tab.
2. The private page submits credentials to the hosted service. The access module checks either the owner login or an invitation. The server issues a temporary session cookie.
3. The private preview endpoint passes one file or text submission to a short-lived parser process. The browser receives the recovered timeline. The session keeps a digest to check that the reviewed messages match any analysis request. **Try the sample PDF** runs the parser on a fixed file and clears that digest. The sample can only open its hand-mapped brief.
4. If the owner has configured the provider and a reviewer gives permission, the analysis step checks the returned quotes against the supplied messages. The browser renders the brief and recalculates the plan as the reviewer edits it.

## Releases

Develop on a feature branch, run the checks described in [the engineering guide](../agents.md), and merge an approved pull request. Render builds from `main` using [the hosted dependencies](../requirements-hosted.txt). The [local dependencies](../requirements.txt) also install Gradio. Use [the deployment check](../scripts/check_deployment.py) after Render reports the release live.
