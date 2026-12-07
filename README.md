# Grok → T3 Code → Codex: an agent handoff case study

A public, sanitized version of a personal engineering workflow. **Grok delegates a bounded task to local Codex through T3 Code, reads the result back, and leaves acceptance to a reviewer.** A GitHub Issue serves as a durable handoff record; it is not the runtime transport. “Musk” is the nickname of the Grok Bot in the recorded setup.

## What actually happened

In a November 2026 smoke test, the Grok Bot submitted a task through T3 Code's MCP connection. Sending to an existing thread succeeded, but Codex could not run there because another client held the thread. A new, isolated test thread completed the task, and the Bot read back the Codex reply without a person copying it. This summary is based on the original run report, not a new live rerun. The successful test was narrow; it does not establish production reliability or project-level isolation.

[Historical case and scope](docs/case-study.md) · [Reusable issue handoff template](docs/issue-handoff.md) · [中文速读](README.zh-CN.md)

## Try it in 30 seconds

Requires Python 3.9+ and no packages, credentials, or network. On Windows, use `py -3` instead of `python3` if needed.

```sh
python3 handoff_demo.py demo
python3 handoff_demo.py demo --replay-approval
python3 -m unittest discover -s tests -v
```

The first command normalizes a synthetic list, generates a structured receipt, and checks the task ID, artifact hash, acceptance criteria, and expected output. It stops at `ready_for_review`. The second explicitly replays a **synthetic** reviewer decision. The tests cover stale and tampered receipts and mismatched review, as well as the happy path.

| Piece | Historical setup | What this repo supplies |
|---|---|---|
| Coordinator | Grok Bot (“Musk”) | Synthetic task and receipt format |
| Transport | T3 Code MCP over authenticated remote access | Offline replay only; no live connector or credentials |
| Execution | Local Codex agent | Deterministic fixture processor; no shell execution |
| Handoff and acceptance | GitHub Issue as separate handoff record; human decides acceptance | Reusable text template and test fixture; no GitHub write |

No production CRM code, account/host identifiers, private repository URLs, transcripts, live endpoints, credential files, or original Git history are included. SHA-256 detects a mismatch against the reviewed payload; it does **not** authenticate the sender. An independent case study, not an official Grok, T3 Code or Codex project. For the real transport and authorization model, see the [official T3 Code project](https://github.com/pingdotgg/t3code).
