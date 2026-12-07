# Verification

The offline tests are run with `python3 -m unittest discover -s tests -v`. They exercise the public entry point and reject a receipt for another task, tampered content even if rehashed, a self-review, an approval for a different artifact, and an unsupported task type.

This is a read-only replay: it does not invoke Grok, T3 Code, Codex, GitHub, a shell, or the network. The synthetic approval flag demonstrates a recorded decision, not a substitute for human authority.
