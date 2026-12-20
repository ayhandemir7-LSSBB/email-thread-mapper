# Hosting the pilot

The Render web service runs the public demo and private workspace in one Python process. It starts a short-lived child to read each private input. Keep the local Gradio entry point private.

## Render settings

| Setting | Value |
| --- | --- |
| Source | Private GitHub repository, `main` branch |
| Runtime | Python 3.12 from `.python-version` |
| Compute | Free web service, Frankfurt, one worker |
| Build | `pip install -r requirements-hosted.txt` |
| Start | `python -m uvicorn app.hosted:create_app --factory --host 0.0.0.0 --port "$PORT" --workers 1 --no-access-log --no-server-header` |
| Health check | `/healthz` |
| Public route | `/` opens the interactive, hand-mapped example |
| Private route | `/workspace` requires a code before preview or analysis |

Use the service's HTTPS URL. The app checks POST origins against `RENDER_EXTERNAL_URL`. Review the allowed origin and the location notice if adding a domain or changing region. The free instance can sleep after inactivity. Reopening it may take a minute. No database or disk is required.

## Manage access

In the Render Dashboard open the service, then **Environment**. Keep the following values out of the repository, chat, logs and URLs.

- **Owner.** Use the value of `MAPPER_ACCESS_CODE` on the sign-in page. Use a password manager to create a unique random code of 32 or more ASCII letters and digits. Startup fails if the owner code is missing or shorter than 24 characters.
- **Guest.** Add a separate random value for each invited reviewer, for example under `MAPPER_GUEST_01`. Share just that guest's code privately. Guests have the same preview and analysis capabilities as the owner. Delete the guest variable and deploy to revoke access.
- **Optional analysis.** Set a dedicated `OPENAI_API_KEY` with appropriate model access and spending controls. The default model is configured in `app/analysis.py`. Use `OPENAI_MODEL` to override it. The public demo never calls the provider. Without a key, signed-in reviewers can still preview messages.
- **Apply changes.** Choose **Save and deploy**. This resets all sessions and counters. Verify sign-in with the new code, then sign out.

## Pilot boundaries

Sessions last up to four hours and end on restart or sleep. The service holds up to 128 sessions, the most recent preview digest per session and usage counters in memory. Users may need to preview again after working in another tab. The app does not save a history of emails or maps.

The app accepts up to 30 login submissions per minute in total and 20 previews per code per ten minutes. It handles one private preview and one analysis at a time. Analysis requires a matching preview and explicit consent. The service accepts up to five analysis requests per code and 20 overall per hour while the process runs. These limits reset on restart and do not guarantee a monetary ceiling. The provider may retry a request.

Use the bundled PDF for the first check. Verify the public map, signed-out upload rejection, signed-in eight-message preview, sign-out and revoked session. Test live analysis only with approved data and billing. Review [data handling](data-handling.md) before inviting users.
