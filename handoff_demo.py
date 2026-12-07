"""Offline replay of an issue-based agent handoff. No network or subprocesses."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASK_FIELDS = {"id", "kind", "request", "acceptance"}
RECEIPT_FIELDS = {"task_id", "executor", "artifact_sha256", "checks"}
REVIEW_FIELDS = {"task_id", "reviewer", "decision", "artifact_sha256"}
CHECK = "three unique synthetic items, sorted"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify_task(task):
    require(isinstance(task, dict) and set(task) == TASK_FIELDS, "invalid task fields")
    require(isinstance(task["id"], str) and re.fullmatch(r"DEMO-[0-9]{3}", task["id"]), "invalid task ID")
    require(task["kind"] == "normalize_demo_items", "unsupported task type")
    require(task["acceptance"] == [CHECK], "invalid acceptance criteria")
    require(isinstance(task["request"], str) and 1 <= len(task["request"]) <= 200, "invalid request")

def make_artifact(items):
    require(isinstance(items, list) and len(items) <= 30, "invalid fixture")
    require(all(isinstance(item, str) and re.fullmatch(r"[a-zA-Z ]{1,30}", item) and item.strip()
                for item in items), "fixture allows only plain ASCII sample names")
    normalized = sorted({item.strip().lower() for item in items})
    return json.dumps(normalized, ensure_ascii=True, indent=2).encode("ascii") + b"\n"

def execute(task, items):
    verify_task(task)
    blob = make_artifact(items)
    require(len(json.loads(blob)) == 3, "artifact failed acceptance")
    return blob, {
        "task_id": task["id"], "executor": "codex-demo",
        "artifact_sha256": digest(blob), "checks": [CHECK],
    }

def review(task, receipt, blob, expected):
    verify_task(task)
    require(isinstance(receipt, dict) and set(receipt) == RECEIPT_FIELDS, "invalid receipt fields")
    require(receipt["executor"] == "codex-demo", "unknown executor")
    require(receipt["task_id"] == task["id"], "receipt belongs to another task")
    require(receipt["artifact_sha256"] == digest(blob), "artifact hash mismatch")
    require(receipt["checks"] == task["acceptance"], "receipt misses acceptance checks")
    require(blob == expected, "artifact does not match reference")
    # Machine checks never substitute for a review decision.
    return {"task_id": task["id"], "status": "ready_for_review", "artifact_sha256": digest(blob)}

def decide(task, receipt, blob, expected, decision):
    review(task, receipt, blob, expected)
    require(isinstance(decision, dict) and set(decision) == REVIEW_FIELDS, "invalid review fields")
    require(decision["task_id"] == task["id"], "review belongs to another task")
    require(decision["reviewer"] == "demo-reviewer" and decision["reviewer"] != receipt["executor"],
            "separate reviewer required")
    require(decision["artifact_sha256"] == digest(blob), "review is for a different artifact")
    require(decision["decision"] == "approve", "review not approved")
    return {"task_id": task["id"], "status": "accepted", "artifact_sha256": digest(blob)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("demo",))
    parser.add_argument("--replay-approval", action="store_true",
                        help="Replay a prewritten synthetic reviewer decision; never authorizes real work.")
    options = parser.parse_args()
    examples = ROOT / "examples"
    try:
        task = read(examples / "task.json")
        expected = (examples / "expected.json").read_bytes()
        artifact, receipt = execute(task, read(examples / "items.json"))
        print(json.dumps({"status": "dispatched", "task_id": task["id"], "transport": "offline-replay"}))
        print(json.dumps({"status": "receipt_received", **receipt}))
        print(json.dumps(review(task, receipt, artifact, expected)))
        if options.replay_approval:
            print(json.dumps({**decide(task, receipt, artifact, expected, read(examples / "review.json")),
                              "approval": "synthetic-fixture"}))
    except (ValueError, OSError) as e:
        print(f"Replay blocked: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
