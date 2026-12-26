# SPDX-License-Identifier: Apache-2.0
"""The Anthropic client, called directly: the question, the answer and the tool call are recorded.

    pip install "tallwright-cloud[local]" anthropic
    python examples/anthropic_client.py         # needs ANTHROPIC_API_KEY
"""

import tallwright_cloud as tallwright

tallwright.init(key="local")  # first; with an account: tallwright.init(), and TALLWRIGHT_KEY in .env

from anthropic import Anthropic  # noqa: E402

REFUND = {
    "name": "refund",
    "description": "Refund an order.",
    "input_schema": {
        "type": "object",
        "properties": {"order": {"type": "string"}, "amount": {"type": "string"}},
        "required": ["order", "amount"],
    },
}

message = Anthropic().messages.create(
    model="claude-haiku-5-5",
    max_tokens=400,
    messages=[{"role": "user", "content": "Order 8812 arrived broken. Please refund the 120.00 EUR I paid."}],
    tools=[REFUND],
)
for block in message.content:
    if block.type == "text":
        print(block.text)
    elif block.type == "tool_use":
        print(f"{block.name}({block.input})")

tallwright.flush()  # before the program ends: wait for what is still being sent
