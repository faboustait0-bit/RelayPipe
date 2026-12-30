"""RelayPipe core: workflow schema, run store, secrets, and engine.

Standard library only. No secrets are stored in code; secret values are
read from environment variables at runtime.
"""
from __future__ import annotations

import os
import sqlite3
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class Step:
    name: str
    connector: str
    action: str
    params: dict = field(default_factory=dict)


@dataclass
class Workflow:
    name: str
    steps: list

    def validate(self):
        if not self.name:
            raise ValueError("workflow name required")
        if not self.steps:
            raise ValueError("workflow needs at least one step")
        names = [s.name for s in self.steps]
        if len(names) != len(set(names)):
            raise ValueError("step names must be unique")
        return self


class RunStore:
    """SQLite-backed record of runs, keyed by idempotency key."""

    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS runs (key TEXT PRIMARY KEY, workflow TEXT, status TEXT, detail TEXT)")
        self.db.commit()

    def has_success(self, key):
        row = self.db.execute("SELECT status FROM runs WHERE key = ?", (key,)).fetchone()
        return bool(row and row[0] == "success")

    def record(self, key, workflow, status, detail=""):
        self.db.execute("INSERT OR REPLACE INTO runs VALUES (?, ?, ?, ?)", (key, workflow, status, detail))
        self.db.commit()


def get_secret(name, env=None):
    """Read a secret from the environment. Never hard-code secrets."""
    env = os.environ if env is None else env
    if name not in env:
        raise KeyError(f"missing secret environment variable: {name}")
    return env[name]


def redact(text, secret_values):
    for value in secret_values:
        if value:
            text = text.replace(value, "***")
    return text


class Connector(ABC):
    """Base class for RelayPipe connectors."""

    @abstractmethod
    def execute(self, action, params, context):
        raise NotImplementedError


class EchoConnector(Connector):
    """Trivial connector for demos and tests."""

    def execute(self, action, params, context):
        return {"action": action, "params": params, "context": context}


class Engine:
    """Runs workflows step by step with retries and idempotency."""

    def __init__(self, connectors, store=None, max_retries=3, base_delay=0.0):
        self.connectors = connectors
        self.store = store or RunStore()
        self.max_retries = max_retries
        self.base_delay = base_delay

    def run(self, workflow, idempotency_key, context=None):
        workflow.validate()
        if self.store.has_success(idempotency_key):
            return {"status": "duplicate", "workflow": workflow.name, "results": []}
        results = []
        for step in workflow.steps:
            connector = self.connectors.get(step.connector)
            if connector is None:
                self.store.record(idempotency_key, workflow.name, "failed", "unknown connector")
                return {"status": "failed", "workflow": workflow.name, "error": f"unknown connector: {step.connector}", "results": results}
            last = None
            for attempt in range(self.max_retries):
                try:
                    out = connector.execute(step.action, step.params, context or {})
                    results.append({"step": step.name, "attempts": attempt + 1, "output": out})
                    last = None
                    break
                except Exception as exc:
                    last = exc
                    if self.base_delay:
                        time.sleep(self.base_delay * (2 ** attempt))
            if last is not None:
                self.store.record(idempotency_key, workflow.name, "failed", str(last))
                return {"status": "failed", "workflow": workflow.name, "error": str(last), "results": results}
        self.store.record(idempotency_key, workflow.name, "success")
        return {"status": "success", "workflow": workflow.name, "results": results}
