# AgentOS
AgentOS has seven specialists for business analysis, forecasting, acquisition, compliance, communications, planning, and executive review.

## Web edition
Open web/index.html with a local static server or deploy the web directory to Vercel (Other framework, no build step). It uses the browser for CSV analysis, pasted document evidence, local opt-in report history, scheduling while the page is open, report export, and optional on-device AI. No credentials or business data are transmitted to a server by the web edition. AI support depends on browser availability.

## Python workspace
See [backend/README.md](backend/README.md) for Windows startup, tests, PDF/Excel import, OpenAI, Supabase authentication and backup, SMTP with human approval, and one-worker scheduling. The backend needs persistent storage and a continuously running process for its job queue. It is not the Vercel static site. Do not publish its development server or send secrets to the client.

## Verify
Run node web/check.cjs for web skill tests and python -m unittest -v from backend/ for API tests after installing its requirements.
