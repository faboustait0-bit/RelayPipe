# Contributing to RelayPipe

Thanks for helping build local-first automation.

## Quick start

```bash
git clone https://github.com/faboustait0-bit/RelayPipe.git
cd RelayPipe
python -m unittest discover -s tests -v
```

No dependencies to install — the core is standard library only (Python 3.10+).

## Good first contributions

- A new connector (HTTP, RSS, SMTP, Discord/Slack webhook, Telegram) with unit tests using mocks — no real accounts or secrets in tests.
- YAML workflow loading, CLI commands, webhook receiver, scheduler.
- Docs: examples of workflows you would automate.

Check `good first issue` labels, and comment on an issue before starting so work is not duplicated.

## Rules

- Never commit secrets; read them from environment variables.
- Keep the core dependency-free unless discussed in an issue first.
- Every change needs tests; CI must pass on Python 3.10-3.12.
- Be honest in PR descriptions, including AI assistance.
