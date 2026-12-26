# Examples

Each example is one short file that runs as it is. They record in Local Mode: no Tallwright account, and what
is recorded stays on your computer. Run them from the top folder of this repository.

## Without any key

| Example | What it shows | Install |
|---|---|---|
| [`changed_record.py`](changed_record.py) | A refund is recorded, its amount is changed afterwards, and the check fails | `pip install "tallwright-cloud[local]"` |
| [`many_customers.py`](many_customers.py) | One agent, many end customers: each customer's records are kept apart | `pip install "tallwright-cloud[local]"` |
| [`mcp_tools.py`](mcp_tools.py) | An MCP server and a client: each tool call is recorded | `pip install "tallwright-cloud[local,mcp]" "mcp>=2"` |

Start with the first one:

```bash
pip install "tallwright-cloud[local]"
python examples/changed_record.py
```

```text
Recorded     Refund of 4,000.00 EUR approved for order 8812
Fingerprint  ae28b2c764c918e701c420054d8e5d7e7766cbaaa587d52604b577167266bcd0
Check        unchanged

Handed over  Refund of 400.00 EUR approved for order 8812
Check        DOES NOT MATCH
```

Your fingerprint is a different one each time, because each record gets a random salt of its own.

## With your model provider's key

These call a real model, so your provider charges you for the call.

| Example | What is recorded | Install | Key |
|---|---|---|---|
| [`openai_client.py`](openai_client.py) | The OpenAI client, called directly | `pip install "tallwright-cloud[local]" openai` | `OPENAI_API_KEY` |
| [`anthropic_client.py`](anthropic_client.py) | The Anthropic client, called directly | `pip install "tallwright-cloud[local]" anthropic` | `ANTHROPIC_API_KEY` |
| [`langchain_agent.py`](langchain_agent.py) | A LangChain agent, LangGraph underneath | `pip install "tallwright-cloud[local,langgraph]" langchain-openai` | `OPENAI_API_KEY` |
| [`openai_agents_sdk.py`](openai_agents_sdk.py) | An agent of the OpenAI Agents SDK | `pip install "tallwright-cloud[local,openai-agents]"` | `OPENAI_API_KEY` |

## Look at what was recorded

```bash
tallwright-cloud local
```

opens it in your browser. `tallwright-cloud local stop` stops Local Mode; what was recorded stays.

## Record for somebody else

In Local Mode every key is on your computer, so it shows changes to you and proves nothing to others. With a
Tallwright account, replace `tallwright.init(key="local")` with `tallwright.init()` and put your recording key in
`.env` as `TALLWRIGHT_KEY`. Nothing else in the examples changes. The
[quickstart](https://docs.tallwright.com/quickstart) goes on from there.
