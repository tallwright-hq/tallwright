<a href="https://tallwright.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <img src="assets/hero-light.svg" alt="Tallwright. Verifiable evidence for AI agents." width="100%">
  </picture>
</a>

# A tamper-evident audit trail for AI agents

[![PyPI](https://img.shields.io/pypi/v/tallwright-cloud.svg?color=31312d)](https://pypi.org/project/tallwright-cloud/)
[![Python versions](https://img.shields.io/pypi/pyversions/tallwright-cloud.svg?color=31312d)](https://pypi.org/project/tallwright-cloud/)
[![License](https://img.shields.io/badge/license-Apache--2.0-31312d.svg)](LICENSE)

[Website](https://tallwright.com) · [Docs](https://docs.tallwright.com) · [Quickstart](https://docs.tallwright.com/quickstart) · [Examples](examples) · [Check a record](https://verify.tallwright.com)

Your agent approved a refund. Months later somebody asks what exactly it did, and whether the log was edited since.
Two lines of Python record its tool calls, model calls and answers with a fingerprint each, so a later change shows.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/changed-record-dark.svg">
  <img src="assets/changed-record-light.svg" alt="A refund of EUR 4,000 is changed to EUR 400 before it is handed over. Compared with what was sealed, it does not match." width="100%">
</picture>

## Try it in a minute

Free, without an account, and nothing leaves your computer.

```bash
pip install "tallwright-cloud[local]"
tallwright-cloud local
```

Then change a record yourself and watch the check fail:
[`examples/changed_record.py`](examples/changed_record.py).

## Record your own agent

Put `TALLWRIGHT_KEY=local` in its `.env` and add two lines:

```python
import tallwright_cloud as tallwright
tallwright.init()  # first, before your agent framework is imported
```

That is all. What you already use is recorded by itself:

| You use | Install | Example |
|---|---|---|
| OpenAI client | `tallwright-cloud` | [`openai_client.py`](examples/openai_client.py) |
| Anthropic client | `tallwright-cloud` | [`anthropic_client.py`](examples/anthropic_client.py) |
| LangChain and LangGraph | `"tallwright-cloud[langgraph]"` | [`langchain_agent.py`](examples/langchain_agent.py) |
| OpenAI Agents SDK | `"tallwright-cloud[openai-agents]"` | [`openai_agents_sdk.py`](examples/openai_agents_sdk.py) |
| MCP | `"tallwright-cloud[mcp]"` | [`mcp_tools.py`](examples/mcp_tools.py) |
| OpenTelemetry | `"tallwright-cloud[otel]"` | [guide](https://docs.tallwright.com/integrations/opentelemetry) |

OpenTelemetry spans are recorded once they have ended, after the fact. Anything else you record with one call:

```python
tallwright.capture("Refund of 120 EUR approved", action_type="refund.approve")
```

## When somebody else has to believe it

In Local Mode every key is on your computer, so it shows changes to you and proves nothing to others. With a
Tallwright account, our witness countersigns the log, and your customer or an auditor can check a record without
asking you. Your code stays the same; only the key changes.

1. **Record.** Your code commits to each action where it happens. Tallwright gets a fingerprint, never the content.
2. **Seal.** The fingerprint takes its place in the log, and the witness countersigns the log's head.
3. **Hand over.** For any record you take an **exhibit**: one file, with the content you choose to disclose.
4. **Check.** Anyone tests it offline with the public verifier. One changed byte, and it fails.

Accounts are in Early Access: [request one](https://tallwright.com). The
[quickstart](https://docs.tallwright.com/quickstart) goes from a key to an exhibit you have checked yourself.

### What it shows, and what it does not

An exhibit shows that a record has not changed since it reached Tallwright, at its position in the log, under a log
head the witness countersigned.

It does not show that what the record says is true, or that your system recorded every action it took: integrity of
what was captured, not completeness of what happened. On Cloud, Tallwright hosts the log and runs the witness, and
nothing here claims they are independent of each other.

### What is sent, and what stays with you

| Sent to Tallwright | Kept by you, in your evidence store |
|---|---|
| `payload_hash`: the address of the salt followed by the content | the content |
| `record_id` | the 32-byte salt |
| `action_type`, `actor_authority`, `agent_id` and `timestamp`, when you give them | `disclosure.json`, which opens the address for whoever you give it to |

What is sent travels in the clear and is sealed into every exhibit: name events, kinds and rules in it, never people.
Your evidence store is a local directory or a bucket of your own that speaks S3. It holds the only copy of your
content and its salt, so keep it the way you keep the records it describes.

## Built to run beside your agent

- **It never takes your program down.** Without a key, or when something is wrong at the start, it says so in the log
  and stays off.
- **It does not hold up your agent.** `submit()` and the integrations send in the background. `capture()` waits for
  the receipt, for an action that must not run unrecorded.
- **It loses no record quietly.** The evidence is kept before anything is sent, and a record that was not confirmed
  stays pending until it is.
- **One key, many customers.** `with tallwright.customer("4711", name="Acme Dental"):` gives each of your customers
  records, keys and evidence of their own.
- **It says what is missing.** `tallwright-cloud doctor` reports what stands between a machine and evidence somebody
  can check.

What the SDK promises, and the test that holds each promise: [Guarantees](https://docs.tallwright.com/python/guarantees).

## Install

```bash
pip install tallwright-cloud==1.0.0rc18
```

Python 3.11, 3.12 or 3.13. This is a release candidate: pin the version as shown.

| Package | What it is |
|---|---|
| [`tallwright-cloud`](packages/tallwright-cloud) | The SDK. This is what you install |
| [`tallwright-core`](packages/tallwright-core) | Fingerprints and the log's arithmetic, which the SDK builds on |
| [`tallwright-verifier`](packages/tallwright-verifier) | `evidence-verify`: checks an exhibit offline |
| [`tallwright-langgraph`](packages/tallwright-langgraph), [`tallwright-openai-agents`](packages/tallwright-openai-agents), [`tallwright-mcp`](packages/tallwright-mcp), [`tallwright-otel`](packages/tallwright-otel) | The integrations, installed as extras of the SDK |

## Read on

- [How a record becomes a proof](https://docs.tallwright.com)
- [Python guide](https://docs.tallwright.com/python), [API reference](https://docs.tallwright.com/python/api) and
  [errors](https://docs.tallwright.com/errors)
- [Cloud Proof over HTTP](https://docs.tallwright.com/http), for a language without an SDK
- [The exhibit format](https://docs.tallwright.com/exhibits), and how a verifier checks it
- [What changed](CHANGELOG.md). `release/` lists the SHA-256 of each release's wheels, the bytes PyPI serves

## Questions, bugs, security

Open an [issue](https://github.com/tallwright-hq/tallwright-python/issues) or write to hello@tallwright.com. Never
send content you recorded, a `disclosure.json` or a key. Report a suspected vulnerability privately, as
[SECURITY.md](SECURITY.md) says. Pull requests are not accepted yet: [CONTRIBUTING.md](CONTRIBUTING.md) says why.

## License

Apache License 2.0: [LICENSE](LICENSE) and [NOTICE](NOTICE). Copyright 2026 David Jöbstl.
