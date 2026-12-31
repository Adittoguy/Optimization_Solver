# Local operation and future deployment readiness

**Version:** 1.4.0 | **Deployment:** deliberately deferred pending professor approval.

## Start locally without AI

The deterministic solver, method ranking, learning labs, graphs and reports do not require an API key. After installing the project requirements in an activated virtual environment:

```bash
python -m streamlit run app.py
```

Unit 1 opens first. Navigate to Units 2–5 for numerical problems. Natural language opens by default; select Structured input to enter equations manually. Ordinary mathematical questions can be parsed locally, and recommendations are generated without a separate recommendation sentence.

## Optional AI: configure the correct environment

The application reads the process environment using the following exact variable names:

| Variable | Purpose |
|---|---|
| OM_LLM_API_KEY | Private key issued by the chosen provider |
| OM_LLM_MODEL | Model identifier supported by that provider and JSON response mode |
| OM_LLM_BASE_URL | Trusted HTTPS OpenAI-compatible API base URL, or full chat/completions endpoint; defaults to https://api.openai.com/v1 |

Use the same provider for key, model and endpoint. No account, model, price or live availability is assumed. `.env` is ignored by Git, but this application does not automatically load arbitrary .env files. Launch Streamlit from the same terminal in which the environment is configured. Example for Bash or Zsh (replace the model and URL placeholders with your provider's current values):

```bash
printf 'Enter LLM API key (hidden): '
read -r -s OM_LLM_API_KEY
printf '\n'
export OM_LLM_API_KEY
export OM_LLM_MODEL='YOUR_PROVIDER_MODEL_ID'
export OM_LLM_BASE_URL='https://YOUR_PROVIDER_HOST/v1'
python -m streamlit run app.py
```

The silent read avoids typing the key into a command saved in shell history. Do not paste keys into questions, screenshots, reports, code or commits. If using Streamlit's private secrets mechanism on a future hosted installation, the variables must be available to the process; the existing gitignore excludes `.streamlit/secrets.toml`. Keep real values outside the release archive. Restart the process after changing configuration.

For offline demonstration, unset the variables in the terminal and restart:

```bash
unset OM_LLM_API_KEY OM_LLM_MODEL OM_LLM_BASE_URL
python -m streamlit run app.py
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
| AI interpretation is not configured | Ensure the key and model are exported to the process; restart Streamlit |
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
