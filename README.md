# RelayPipe

Local-first, version-controlled automation runner. Connect apps with trigger/action workflows you own — no hosted lock-in, no per-task pricing.

RelayPipe is an original open-source project (MIT). It is not affiliated with Zapier.

## Status

Early MVP core (v0.1.0), standard library only:

- Workflow schema (`Step`, `Workflow`) with validation
- Engine with per-step retries (exponential backoff) and idempotency keys
- SQLite run store
- Secrets read from environment variables only — never hard-code secrets
- Connector base class + `EchoConnector` demo connector
- Unit tests + GitHub Actions CI (Python 3.10-3.12)

## Quick start

```python
from relaypipe import EchoConnector, Engine, Step, Workflow

workflow = Workflow("demo", [Step("s1", "echo", "ping", {"x": 1})])
engine = Engine({"echo": EchoConnector()})
print(engine.run(workflow, idempotency_key="run-1"))
# {'status': 'success', ...}
print(engine.run(workflow, idempotency_key="run-1"))
# {'status': 'duplicate', ...}  # idempotent: not run twice
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] YAML workflow files + CLI (`relaypipe run/list/logs`)
- [ ] Webhook trigger receiver + cron/polling scheduler
- [ ] Connectors: HTTP, RSS, SMTP, GitHub, Discord/Slack webhooks, Telegram
- [ ] Encrypted secret storage, run-log dashboard
- [ ] PyPI + Docker releases

## License

MIT
