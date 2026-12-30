import unittest

from relaypipe import EchoConnector, Engine, Step, Workflow, get_secret, redact


class FlakyConnector:
    def __init__(self, failures):
        self.failures = failures
        self.calls = 0

    def execute(self, action, params, context):
        self.calls += 1
        if self.calls <= self.failures:
            raise RuntimeError("boom")
        return {"ok": True}


class EngineTests(unittest.TestCase):
    def test_success_and_duplicate(self):
        workflow = Workflow("demo", [Step("s1", "echo", "ping", {"x": 1})])
        engine = Engine({"echo": EchoConnector()})
        first = engine.run(workflow, "k1", {"src": "test"})
        self.assertEqual(first["status"], "success")
        second = engine.run(workflow, "k1")
        self.assertEqual(second["status"], "duplicate")

    def test_retries_until_success(self):
        engine = Engine({"flaky": FlakyConnector(2)}, max_retries=3)
        result = engine.run(Workflow("w", [Step("a", "flaky", "go")]), "k2")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["results"][0]["attempts"], 3)

    def test_unknown_connector_fails(self):
        workflow = Workflow("demo", [Step("s1", "echo", "ping")])
        result = Engine({}).run(workflow, "k3")
        self.assertEqual(result["status"], "failed")

    def test_invalid_workflow(self):
        with self.assertRaises(ValueError):
            Workflow("bad", []).validate()

    def test_secrets_from_env_and_redaction(self):
        self.assertEqual(get_secret("TOKEN", {"TOKEN": "abc"}), "abc")
        with self.assertRaises(KeyError):
            get_secret("MISSING", {})
        self.assertEqual(redact("token=abc", ["abc"]), "token=***")


if __name__ == "__main__":
    unittest.main()
