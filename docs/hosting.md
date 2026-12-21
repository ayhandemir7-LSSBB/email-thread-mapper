# Hosting the pilot

The Render web service runs the public demo and private workspace in one Python process. It starts a short-lived child to read each private input. Keep the local Gradio entry point private.

## Render settings

| Setting | Value |
| --- | --- |
| Project | My project → Production → email-thread-mapper |
| Source | Private GitHub repository, `main` branch |
| Runtime | Python 3.12 from `.python-version` |
| Compute | Free web service, Frankfurt, one worker |
| Build | `pip install -r requirements-hosted.txt` |
| Start | `python -m uvicorn app.hosted:create_app --factory --host 0.0.0.0 --port "$PORT" --workers 1 --no-access-log --no-server-header` |
| Health check | `/healthz` |
| Public route | `/` opens the interactive, hand-mapped example |
| Private route | `/workspace` requires the workspace password or an access code before preview or analysis |

Use the service's HTTPS URL. The app checks POST origins against `RENDER_EXTERNAL_URL`. Review the allowed origin and the location notice if adding a domain or changing region. The free instance can sleep after inactivity. Reopening it may take a minute. No database or disk is required.

## Releases and project placement

The [existing web service](https://dashboard.render.com/web/srv-dck3ns8m7kps73bvp1og) appears both in **Services** and under **My project → Production**. Standalone services appear only in the service list. If the assignment changes, use **Move** on the existing service and select the correct project and environment. Creating another service would give it a separate URL.

Render deploys application changes directly from `main`. The [Blueprint](../deploy/render.yaml) records the project's infrastructure settings. Its automatic sync is off. For infrastructure changes, review the plan in Render before applying it. Check that the plan targets the existing web service, preserves free compute and leaves the other services alone. Keep secrets in the service environment.

The pilot needs no n8n workflow. Render handles releases, and preview and consent stay in the app. If a future workflow needs to send a reviewed decision elsewhere, confirm the destination, authorised fields and retention first. Keep raw threads and attachments out of workflow histories.

## Manage access

In the Render Dashboard open the service, then **Environment**. Keep the following values out of the repository, chat, logs and URLs.

- **Workspace password.** Choose a long, unique password. Run `python -m app.access` locally in the project environment. Enter the password twice at the hidden prompts. Save the resulting Argon2id hash in `MAPPER_PASSWORD_HASH`. The username field accepts any text and can be left blank. The service ignores any previous `MAPPER_USERNAME` setting. Anyone with the password can sign in. Omit the hash for a code-only installation.
- **Owner backup.** Keep `MAPPER_ACCESS_CODE` configured. Use a password manager to create a unique random code of 32 or more ASCII letters and digits. Startup fails if the owner code is missing or shorter than 24 characters. Select **Use an access code** to sign in this way. Both owner methods share the same usage limits.
- **Guest.** Add a separate random value for each invited reviewer, for example under `MAPPER_GUEST_01`. Share just that guest's code privately. Guests have the same preview and analysis capabilities as the owner. Delete the guest variable and deploy to revoke access.
- **Optional analysis.** Set a dedicated `OPENAI_API_KEY` with appropriate model access and spending controls. The default model is configured in `app/analysis.py`. Use `OPENAI_MODEL` to override it. The public demo never calls the provider. Without a key, signed-in reviewers can still preview messages.
- **Apply changes.** Choose **Save and deploy**. This resets all sessions and counters. Verify sign-in with the new code, then sign out.

## Pilot boundaries

Sessions last up to four hours and end on restart or sleep. The service holds up to 128 sessions, the most recent preview digest per session and usage counters in memory. Users may need to preview again after working in another tab. The app does not save a history of emails or maps.

The app accepts up to 30 login submissions per minute in total, including at most six password attempts. All password users share the same usage limits, regardless of the username entered. Each member can request 20 previews per ten minutes. The service handles one private preview and one analysis at a time. Analysis requires a matching preview and explicit consent. The service accepts up to five analysis requests per member and 20 overall per hour while the process runs. These limits reset on restart and do not guarantee a monetary ceiling. The provider may retry a request.

## Verify the live service

Run `python scripts/check_deployment.py --sign-in` from the repository root. The script checks the public map, signed-out access controls and sign-out. It compares all eight fictional messages across the sample shortcut, PDF, EML and text previews. This consumes four preview requests and makes no model calls. Verify the original HTTPS service address before entering credentials. Omit `--sign-in` for public checks only. Test live analysis only with approved data and billing. Review [data handling](data-handling.md) before inviting users.
