import json
import subprocess
import sys
import unittest
from pathlib import Path
from handoff_demo import execute, review, decide, digest, read

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"

class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.task = read(EXAMPLES / "task.json")
        self.items = read(EXAMPLES / "items.json")
        self.expected = (EXAMPLES / "expected.json").read_bytes()
        self.decision = read(EXAMPLES / "review.json")
        self.blob, self.receipt = execute(self.task, self.items)

    def test_normalizes_and_generates_repeatable_receipt(self):
        self.assertEqual(self.blob, self.expected)
        self.assertEqual(execute(self.task, self.items), (self.blob, self.receipt))

    def test_valid_receipt_is_not_approval(self):
        self.assertEqual(review(self.task, self.receipt, self.blob, self.expected)["status"], "ready_for_review")

    def test_wrong_task_rejected(self):
        with self.assertRaisesRegex(ValueError, "another task"):
            review(self.task, dict(self.receipt, task_id="DEMO-002"), self.blob, self.expected)

    def test_tampering_rejected(self):
        blob = b'["indigo"]'
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            review(self.task, self.receipt, blob, self.expected)
        with self.assertRaisesRegex(ValueError, "does not match reference"):
            review(self.task, dict(self.receipt, artifact_sha256=digest(blob)), blob, self.expected)

    def test_wrong_review_identity_rejected(self):
        with self.assertRaisesRegex(ValueError, "separate reviewer"):
            decide(self.task, self.receipt, self.blob, self.expected,
                   dict(self.decision, reviewer=self.receipt["executor"]))

    def test_refuses_different_approval_artifact(self):
        with self.assertRaisesRegex(ValueError, "different artifact"):
            decide(self.task, self.receipt, self.blob, self.expected,
                   dict(self.decision, artifact_sha256="0" * 64))

    def test_unsupported_task_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported"):
            execute(dict(self.task, kind="unknown"), self.items)

    def test_cli_replay(self):
        def invoke(*args):
            s = subprocess.check_output([sys.executable, str(ROOT / "handoff_demo.py"), "demo", *args], text=True)
            return [json.loads(line) for line in s.splitlines()]
        self.assertEqual([x["status"] for x in invoke()], ["dispatched", "receipt_received", "ready_for_review"])
        final = invoke("--replay-approval")[-1]
        self.assertEqual((final["status"], final["approval"]), ("accepted", "synthetic-fixture"))

if __name__ == "__main__":
    unittest.main()
