# From “message sent” to “result verified”

## Historical evidence, summarized and sanitized

1. **Dispatch:** the Grok Bot's run report recorded a T3 Code MCP connection and a successfully submitted message.
2. **Failure:** the existing Codex thread was held by another client. A sent message was therefore **not** evidence of execution.
3. **Recovery:** a separate test thread ran a narrowly scoped probe and returned the expected response. The Bot read it back itself, rather than relying on copy/paste.
4. **Separate coordination path:** project records describe a separate, bidirectional GitHub Issue handoff between the coordination and review sides. The Issue is an audit surface, not evidence of local execution by itself.

The historical probe checked the handoff and reply. It did not verify unattended use across projects, security isolation, simultaneous control of one thread, or current availability. The source records stay private. This repo has no live MCP or GitHub integrations. The offline replay uses invented data and receipts; the test proves the repo's local checks, not the historical event.

## Design decisions

- Give a task an ID, explicit scope, acceptance checks, and a stop condition.
- Keep delivery, execution, and review separate. A runtime error or a missing receipt does not become a success.
- For a thread conflict, pause and obtain a separately scoped test thread rather than assuming a resend completed.
- The executor reports evidence; approval is a separate action. In the demo, reviewer labels only illustrate the policy. A real system must authenticate the actor and enforce permissions outside this code.
- Review any changes before publishing them. Never put raw internal material into a public Issue.
