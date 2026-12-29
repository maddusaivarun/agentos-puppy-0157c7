# AgentOS
The original multi-agent dashboard is served from web/ on Vercel. Choose Load example, then Execute. CSV, checks, saved browser reviews, calendar files and email drafts work locally. Saved results are device-local and unencrypted. Guests can run local tools and public inference. Members can queue their own private jobs. Run cloud.sql followed by operations.sql once on a fresh database. Existing databases with cloud.sql need only operations.sql. Foreground runs need an open tab. Supabase cron runs private calculations independently every minute, retries up to three times and creates ordered follow-up tasks. No email is sent by the dashboard.

Select Include seven Qwen reviews to share the goal and report excerpts with the hosted server. The seven bounded CPU inferences share one public quota reservation. AI suggestions can be wrong and cannot authorize outreach. Cloud scheduling only runs the SQL tools. It does not upload notes or run Qwen. The coverage ring tracks checked items with text matches. Negative language flags conflicts and an independent reviewer must verify evidence. Use only trusted documents. Device history is suitable only for a private browser profile.

## Hosted tools
The Python function at web/api/tools.py accepts XLSX, searchable PDF and DOCX uploads for extraction on the server. Use trusted files only. Files are processed in memory. The first 12,000 characters of evidence are returned. The web dashboard checks for keywords, not certification.

Configure OPENAI_API_KEY and a long random AGENTOS_TOKEN as private production environment variables and redeploy to enable optional paid reviews, report questions and public search. Enter only the owner token in the dashboard. Keep it private. OPENAI_MODEL defaults to gpt-4.1-mini. Cloud reviews send the objective, evidence and reports to OpenAI. Research sends the public topic alone. Review outputs and source links manually.

## Persistent backend
See backend/README.md for the separate single-owner Python service with SQLite, scheduling, Supabase backup and SMTP approval. Do not expose this development server publicly.

## Tests
Run node check.cjs from web/ and python -m unittest from backend/.  For hosted API tests run PYTHONPATH=web python test_cloud.py from the repository root with backend dependencies installed. Tests use no live provider credentials.

## Cloud reviews
Sign in under Security. Registration may require Supabase account verification. In Overview, expand Monthly data, set an optional time and select Save & run in cloud. Reports → Refresh lists private results. The one-minute database job processes one-time analytical reviews, independent of your tab. It receives only the goal, monthly figures and self-reported checks. The separate Execute button remains local. Public reference search sends only the topic to Wikipedia. No outbound email delivery is enabled on the web app. The SQL in cloud.sql has already been applied to the connected Supabase project.

## Chat
Run example and Analyze CSV execute seven analytical reports in the current tab. Try “revenue 80000 costs 62000” or “leads 200 customers 24”. Use search: topic for public Wikipedia references. Enable local AI downloads Qwen2.5 0.5B Instruct via Transformers.js in a worker. Memory and browser support vary. Verify generated answers against the actual reports.

Optional NVIDIA cloud access requires NVIDIA_API_KEY, NVIDIA_MODEL and AGENTOS_TOKEN in Vercel production settings. Select a chat-completions model available to your own NVIDIA account. Redeploy, then enter the owner token in Overview. Never enter the provider API key in the web page. OpenAI takes priority over NVIDIA for chat and reviews when both are configured. Paid web search still requires OpenAI.

## Account and NVIDIA integration
Sign in under Security. Verify a pending account before signing in. The account session is scoped to the tab and renews on authenticated calls. Set the Supabase Auth Site URL and allowed redirect URLs to the production origin. No automated business email delivery is enabled.

The web API uses NeMo Relay for document and public reference tool boundaries. The private backend can call an existing NeMo Retriever service. Install its compatible retriever CLI (26.8.1), configure RETRIEVER_SERVICE_URL and optional NEMO_RETRIEVER_API_TOKEN on the private server, then use Find evidence in Document evidence. Only the question goes to the service. Inspect results before running a review. The hosted web edition uses local excerpt matching.

Validate the review instructions with skillevaluator validate skills/agentos-review --tiers 1. This checks the skill definition. It does not measure model accuracy.

## Public chat
Guests can send messages directly. The server uses OPENAI_API_KEY or the existing sensitive sai variable. CHAT_LIMIT_SECRET authorizes rate-limit reservations against Supabase. Limits are 8 attempts per IP per minute and 100 per UTC day across the site. AGENTOS_TOKEN still protects paid specialist reviews and web search. Keep these values in Vercel. The browser shares recent cloud turns and only includes report data when selected.
