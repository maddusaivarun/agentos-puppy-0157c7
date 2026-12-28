# AgentOS
The original multi-agent dashboard is served from web/ on Vercel. Choose Load example, then Execute. CSV, checks, saved browser reviews, calendar files and email drafts work locally. Saved results are device-local and unencrypted. Demo roles only affect the interface. Scheduling in this dashboard requires an open tab.

## Hosted tools
The Python function at web/api/tools.py accepts XLSX, searchable PDF and DOCX uploads for extraction on the server. Use trusted files only. Files are processed in memory. The first 12,000 characters of evidence are returned. The web dashboard checks for keywords, not certification.

Configure OPENAI_API_KEY and a long random AGENTOS_TOKEN as private production environment variables and redeploy to enable optional paid reviews, report questions and public search. Enter only the owner token in the dashboard. Keep it private. OPENAI_MODEL defaults to gpt-4.1-mini. Cloud reviews send the objective, evidence and reports to OpenAI. Research sends the public topic alone. Review outputs and source links manually.

## Persistent backend
See backend/README.md for the separate single-owner Python service with SQLite, scheduling, Supabase backup and SMTP approval. Do not expose this development server publicly.

## Tests
Run node check.cjs from web/ and python -m unittest from backend/.  For hosted API tests run PYTHONPATH=web python test_cloud.py from the repository root with backend dependencies installed. Tests use no live provider credentials.
