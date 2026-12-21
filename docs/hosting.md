# Hosting the pilot

The Render web service runs the public demo and private workspace in one Python process. It starts a short-lived child to read each private input. Keep the local Gradio entry point private.

[Workspace](https://email-thread-mapper.onrender.com/workspace) · [Service dashboard](https://dashboard.render.com/web/srv-dck3ns8m7kps73bvp1og) · [Access](#manage-access) · [AI setup](#enable-optional-ai)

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
| Public route | `/` opens the hand-mapped example. **Examples** offers three more fictional cases |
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
- **Optional analysis.** Set a dedicated `OPENAI_API_KEY` with appropriate model access and spending controls. The default model is configured in `app/analysis.py`. Use `OPENAI_MODEL` to override it. The public demo never calls the provider. Without a key, signed-in reviewers can preview messages and build quick maps in their browser.
- **Apply changes.** Choose **Save and deploy**. This resets all sessions and counters. Verify sign-in with the new code, then sign out.

## Enable optional AI

The owner sets one server-side key. Invited friends need only the workspace link and their own sign-in method. The app already supports quick maps without a provider account.

1. Before enabling charges, replace any short or shared password as described above, or use individual codes and disable the password method. Keep the owner backup. A new guest code alone does not disable a shared password.
2. In [OpenAI Platform](https://platform.openai.com/api-keys), choose a dedicated project, check [API billing](https://platform.openai.com/settings/organization/billing/overview) and create a secret key. Keep it private. API usage is billed separately from ChatGPT and Render.
3. In the [existing Render service](https://dashboard.render.com/web/srv-dck3ns8m7kps73bvp1og), choose **Environment**, then **Edit** if shown and **Add variable**. Enter key name `OPENAI_API_KEY` and paste the secret in **Value**. Leave the login settings in place. Choose **Save and deploy** and wait for **Live**.
4. Sign in again. Upload a [fictional EML](https://email-thread-mapper.onrender.com/assets/harbour.eml), choose **Review messages** and look for **Use AI analysis instead**. The built-in sample shortcut deliberately bypasses AI. Seeing the option confirms configuration only. A successful provider request also requires valid billing and model access.
5. For a billable trial, verify the displayed messages, confirm permission and choose **Map with OpenAI**. Check cited decisions against the original. Never put the key into a thread, GitHub, a URL, a screenshot or a message to friends.

The default is [gpt-6-luna](https://developers.openai.com/api/docs/models/gpt-6-luna). Verify the selected project supports the model and [structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) before changing `OPENAI_MODEL`. If analysis fails, use **Build quick map** and check access, usage and billing privately. To disable provider use, remove `OPENAI_API_KEY` in Render and redeploy. Revoke an exposed key at the provider immediately.

[Render environment instructions](https://render.com/docs/configure-environment-variables) · [OpenAI setup](https://developers.openai.com/api/docs/quickstart/) · [Data controls](https://developers.openai.com/api/docs/guides/your-data)

## Diagnose an AI failure

After an approved analysis fails, open the service's **Logs** on Render. Search for `AI analysis failed` at the time of the request. The app writes one [fixed category](../app/diagnostics.py) when extraction raises an exception. The browser keeps its existing safe message. Its HTTP 400 alone cannot identify the provider response. Sign-in, consent, preview and local usage checks happen before extraction.

| Category | What to check first |
| --- | --- |
| `key_rejected`, `authentication` | Check the key and project privately. Only the first category specifically identifies a rejected key. |
| `permission_denied`, `model_unavailable`, `model_rejected` | Check the project's allowed models, endpoint permissions and configured model. A missing model can also indicate restricted access. |
| `credits_exhausted`, `quota`, billing, usage or spend limits | Check the paying project, organisation and key limits before retrying. A general quota error alone does not establish that credits ran out. |
| `rate_limit`, `limit_unspecified` | Wait for a confirmed rate limit to clear. For an unspecified limit, check both usage and billing before retrying. |
| `schema_rejected`, `request_rejected`, `unsupported_parameter` | Compare the SDK request with the model's supported inputs and structured output schema. |
| `timeout`, `connection`, `provider_server` | Check connectivity and provider status. Allow time for recovery before a new authorised attempt. |
| `missing_output` | The provider returned no complete parsed answer. Check completion with a permitted fictional example. |
| `source_mismatch` | A source is missing or fails the quote check. Review the [citation tests](../tests/test_passages.py) and keep the check in place. |
| `timeline_coverage`, `unknown_topic` | Check for a missing or invalid timeline entry, an empty track or an assignment outside the returned branch list. |
| `response_validation`, `response_format` | Check other brief constraints or the structured response format using fictional data. A malformed response can fail parsing before individual citations are checked. |

Use the [OpenAI error guide](https://developers.openai.com/api/docs/guides/error-codes/) for follow-up. Keep credentials, raw errors, request IDs, headers and email details out of support notes. Leave SDK debug logging disabled. Use **Build quick map** while investigating.

## Pilot boundaries

Sessions last up to four hours and end on restart or sleep. The service holds up to 128 sessions, the most recent preview digest per session and usage counters in memory. Users may need to preview again after working in another tab. The app does not save a history of emails or maps.

The app accepts up to 30 login submissions per minute in total, including at most six password attempts. All password users share the same usage limits, regardless of the username entered. Each member can request 20 previews per ten minutes. The service handles one private preview and one analysis at a time. Analysis requires a matching preview and explicit consent. The service accepts up to five analysis requests per member and 20 overall per hour while the process runs. These limits reset on restart and do not guarantee a monetary ceiling. For 12 or more messages the app disables automatic SDK retries. For shorter threads the SDK may retry once. A manual retry can incur a new charge.

## Verify the live service

Check [the last hosted result](quality.md#live-ai-check) before inviting someone to rely on OpenAI. A green Render deployment checks the web service. The AI option appears when the workspace sees a nonempty key. Test access separately with a permitted fictional thread. Keep the public examples and **Build quick map** available if analysis fails.

Run `python scripts/check_deployment.py --sign-in` from the repository root. The script checks the public map, signed-out access controls and sign-out. It compares all eight fictional messages across the sample shortcut, PDF, EML and text previews. This consumes four preview requests and makes no model calls. Verify the original HTTPS service address before entering credentials. Omit `--sign-in` for public checks only. Test live analysis only with approved data and billing. Review [data handling](data-handling.md) before inviting users.
