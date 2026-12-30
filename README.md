# RelayPipe

[![CI](https://github.com/faboustait0-bit/RelayPipe/actions/workflows/ci.yml/badge.svg)](https://github.com/faboustait0-bit/RelayPipe/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

**Open-source, local-first workflow automation in Python.** Trigger/action pipelines with retries, idempotency, and SQLite run logs — self-hosted, MIT, zero dependencies.

RelayPipe is an original open-source project. It is not affiliated with Zapier.

## Why RelayPipe?

Hosted automation tools charge per task and keep your workflows and data on their servers. RelayPipe aims to be the opposite: workflows you own, running on your machine or VPS, defined in code (YAML soon) and version-controlled in git.

## Status

Early MVP core (v0.1.0), standard library only — honest scope:

- Workflow schema (`Step`, `Workflow`) with validation
- Engine with per-step retries (exponential backoff) and idempotency keys
- SQLite run store
- Secrets read from environment variables only — never hard-code secrets
- Connector base class + `EchoConnector` demo connector
- 5 unit tests + GitHub Actions CI (Python 3.10-3.12)

Not shipped yet: YAML workflow files, CLI, webhook/scheduler triggers, real connectors. See the roadmap and open issues.

## Quick start

```bash
git clone https://github.com/faboustait0-bit/RelayPipe.git
cd RelayPipe
python -m unittest discover -s tests -v
```

```python
from relaypipe import EchoConnector, Engine, Step, Workflow

workflow = Workflow("demo", [Step("s1", "echo", "ping", {"x": 1})])
engine = Engine({"echo": EchoConnector()})
print(engine.run(workflow, idempotency_key="run-1"))
# {'status': 'success', ...}
print(engine.run(workflow, idempotency_key="run-1"))
# {'status': 'duplicate', ...}  # idempotent: not run twice
```

## Roadmap

- [ ] YAML workflow files + CLI (`relaypipe run/list/logs`)
- [ ] Webhook trigger receiver + cron/polling scheduler
- [ ] Connectors: HTTP, RSS, SMTP, GitHub, Discord/Slack webhooks, Telegram
- [ ] Encrypted secret storage, run-log dashboard
- [ ] PyPI + Docker releases

## Contributing & feedback

Feedback is the most valuable contribution right now: open an issue with the workflow you would automate first, or pick a `good first issue`. See [CONTRIBUTING.md](CONTRIBUTING.md). If RelayPipe is useful to you, a star helps others find it — thank you.

Launch drafts and the free-marketing checklist live in [docs/launch-posts.md](docs/launch-posts.md).

## License

MIT
