# AgentOS | Single-owner operations workspace

## Start on Windows

Install Python 3.12 with the Python launcher. Extract the whole folder. Double-click Start-Windows.bat. Allow the first dependency install to finish. Leave the terminal open. The default browser should open automatically. If needed open http://127.0.0.1:8765 and paste the workspace token printed in the terminal. Do not share it. Opening index.html directly will not work.

Choose Load example and Run seven agents. Expect ₹280,000 revenue, ₹52,000 operating result and 9.81% conversion. Use Print / PDF or export JSON. New review preserves form inputs for comparisons. Load example clears notes and checks. The server uses its own date for the project schedule.

## Other systems and testing

Use Python 3.12 in a virtual environment. Run python -m pip install -r requirements.txt then python server.py. Run python -m unittest -v from this folder for isolated tests. External requests in the AI and mail tests are mocked. Tests skip .env.

## Inputs

Use your own trusted, small files. Use the first six columns on the active XLSX sheet or UTF-8 CSV with the example header. Enter consecutive YYYY-MM months, INR amounts without grouping, ad spend included in cost, and new customers from the listed leads. Use literal values or recalculate Excel formulas before export. Avoid personal data. A searchable PDF provides additional evidence. Only its first 12,000 extracted characters enter the form. In local mode, document matches are keyword excerpts. No OCR. Imports are limited to 3 MB. This is not a sandbox for hostile documents.

## Optional connections

Copy .env.example to .env next to server.py and restart after edits. Keep credentials out of source control. Leave unused options blank.

* AI and research — set OPENAI_API_KEY and a model with Responses API and web search support. Search sends the public topic alone. Review can send goal, metrics, notes, prior summary and research to OpenAI. Research and AI are separate opt-ins. A full run can make seven specialist calls and one public research request, plus paid search tools. Report questions send the selected report. Verify generated content and citations. Network or model failures show warnings. Cancellation stops later steps and discards results, but cannot reverse provider charges or stop an in-flight request.
* Email — set SMTP_HOST, SMTP_USER (sender address), SMTP_PASSWORD and one trusted internal TEAM_EMAIL. Requires implicit TLS on port 465. All four self-checks and a separate approval are required. Only the displayed internal draft is sent. AI commentary is excluded. SMTP acceptance does not guarantee delivery. Check mail logs after any ambiguous failure.
* Supabase — create an email/password owner account in a private project. Insert its UUID in both places in supabase.sql and execute once in the SQL editor. Configure SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY and SUPABASE_OWNER_ID. The owner signs in instead of using a startup token. Refresh and sign in again when the session expires. Back up report uploads only the chosen report to agentos_reports. Read backups in the Supabase table editor. Primary storage remains local. There is no automatic cloud restore or team sharing.

## Operation

One local owner, one worker. Each scheduled run fires once while the server runs or after restart if overdue. Interrupted runs may repeat paid model calls. Email is never scheduled. Keep the computer awake. Local SQLite stores unencrypted queued inputs, reports and excerpts under ~/.agentos/runs.sqlite. The previous completed objective and result inform the next run. Use different AGENTOS_HOME directories for unrelated businesses. Before changing owners, stop the server and use a fresh data directory. Back up the database while stopped. Lock clears browser credentials. Restart the local process to rotate the default token. Do not publish this development server.

## Private container deployment

Set a strong random AGENTOS_TOKEN in .env for container-only token login or configure the Supabase owner. Build with docker build -t agentos . and run with docker run --env-file .env -p 127.0.0.1:8765:8765 -v agentos-data:/data agentos . Open the loopback URL and sign in. Keep exactly one instance. The container has not been tested here. Before any public launch add HTTPS, ingress limits, rate limits, upload isolation, monitoring, retention controls and a security review. No public deployment is included.

## Rollback

Stop the process with Ctrl+C. Keep the previous dashboard and its data separate. Remove optional credentials to disable integrations. Remove the local data folder only if you intend to erase saved history. Cloud backups are independent.
