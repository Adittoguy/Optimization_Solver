# Local operation and future deployment readiness

**Version:** 1.4.1 | **Deployment:** deliberately deferred pending professor approval.

## Start locally without AI

The deterministic solver, method ranking, learning labs, graphs and reports do not require an API key. After installing the project requirements in an activated virtual environment:

```bash
python -m streamlit run app.py
```

Unit 1 opens first. Navigate to Units 2–5 for numerical problems. Natural language opens by default; select Structured input to enter equations manually. Ordinary mathematical questions can be parsed locally, and recommendations are generated without a separate recommendation sentence.

## Optional AI: configure the correct environment

The application reads the following exact variable names from the process environment, falling back to the project-root private `.env` file when a variable is absent:

| Variable | Purpose |
|---|---|
| OM_LLM_API_KEY | Private key issued by the chosen provider |
| OM_LLM_MODEL | Model identifier supported by that provider and JSON response mode |
| OM_LLM_BASE_URL | Trusted HTTPS OpenAI-compatible API base URL, or full chat/completions endpoint; defaults to https://api.openai.com/v1 |

Use the same provider for key, model and endpoint. No account, model, price or live availability is assumed. Create the private file once, alongside `app.py` (do not overwrite an existing file):

```bash
cp -n .env.example .env
chmod 600 .env
```

Edit the file locally, entering the actual provider values in quotes:

```dotenv
OM_LLM_API_KEY="YOUR_PROVIDER_API_KEY"
OM_LLM_MODEL="YOUR_PROVIDER_MODEL_ID"
OM_LLM_BASE_URL="https://YOUR_PROVIDER_HOST/v1"
```

Run `python -m streamlit run app.py` normally. The application reads only these three settings on demand, using the absolute project-root path rather than the launch directory. It does not execute the file, perform variable interpolation, or copy values into the process environment. Existing exported settings have priority; an explicit empty key or model disables AI. To clear stale shell overrides and use the file:

```bash
unset OM_LLM_API_KEY OM_LLM_MODEL OM_LLM_BASE_URL
python -m streamlit run app.py
```

Check effective configuration without printing secrets (run from the project directory):

```bash
python -c "from optimization_solver.llm_config import LLMConfig; c = LLMConfig.read(); print('Key configured:', bool(c.api_key), 'Model configured:', bool(c.model), 'Base URL set:', bool(c.base_url))"
```

A plain `os.getenv` check in a separate shell does not inspect the private file. The base URL defaults to OpenAI when neither source defines it. For other providers set it explicitly. A missing or unreadable file does not prevent offline solving. Do not paste keys into questions, screenshots, reports, code or commits. Both `.env` and `.streamlit/secrets.toml` are ignored; only the empty-key sample is tracked. Keep real values outside the release archive.

For an offline demonstration, explicitly disable the optional assistant (even when the file exists):

```bash
OM_LLM_API_KEY="" OM_LLM_MODEL="" python -m streamlit run app.py
```

## Understand the question safely

1. Enter the original question.
2. Click **Understand question with AI** only if needed; a submitted question and interpretation prompt go to the configured provider.
3. Review the proposed mathematical model, variable order, starting values, bounds and stopping controls. Confirm only if correct.
4. Local validation establishes method suitability and ranking. If the provider proposes an invalid or incomplete model, clarify the input, do not bypass the checks.
5. Choose a method, solve locally and inspect the first recorded calculation and history.

The service is optional. Only the server-side interpreter sends requests; UI rendering and the numerical engines do not call a provider. It uses a 45-second HTTP timeout, bounded response size and 2048 completion-token setting. The UI has a ten-second per-session cooldown. These measures are not global rate limiting.

| Message | Action |
|---|---|
| AI interpretation is not configured | Ensure both values are set in the project .env or process environment; clear stale shell overrides and restart Streamlit |
| HTTP 400 | Confirm provider supports the request format, JSON object mode and completion-token setting |
| HTTP 401 / 403 | Verify the provider key, account and permission; never expose credentials |
| HTTP 404 | Verify the model identifier and base URL belong to the same provider; the app appends /chat/completions if necessary |
| HTTP 429 | Respect rate limits or quota; wait, or solve manually |
| HTTP 5xx / timeout | Provider may be unavailable; solve manually or try later |
| Proposed model incorrect | Do not confirm it; edit the question or use structured input |
| No eligible method | Inspect missing inputs, domain restrictions and method prerequisites; do not invent values |

## Safe handover and eventual hosting checklist

- [ ] Professor approves public deployment, attribution and academic material scope.
- [ ] Select a host and account owner; decide whether access is public, classroom-only or institution-controlled.
- [ ] Agree on provider budget, quotas and ownership; configure a limited-use key server-side.
- [ ] Put global request throttling, abuse protection and spending limits in place before broad public access. The current per-session cooldown is not sufficient by itself.
- [ ] Publish a concise privacy notice explaining that AI interpretation sends the question to a third-party provider; do not collect personal or confidential data.
- [ ] Verify HTTPS, host limits, session behavior, streaming/UI browser compatibility, downloads and representative live questions. Do not claim production security solely from the 226-test regression.
- [ ] Review dependency versions and security advisories for the chosen hosting environment, record monitoring/maintenance responsibilities, and establish a rollback process to the accepted source.
- [ ] Rotate a credential immediately if it was exposed, and disable AI if unavailable or over budget. Keep manual solving operational.

No hosting credentials are needed to use the current stable local release. No deployment is performed by this checklist.
