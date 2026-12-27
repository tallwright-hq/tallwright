# SPDX-License-Identifier: Apache-2.0
"""The OpenAI client, called directly: the question, the answer and the tool call are recorded.

    pip install "tallwright-cloud[local]" openai
    python examples/openai_client.py            # needs OPENAI_API_KEY
"""

import tallwright_cloud as tallwright

tallwright.init(key="local")  # first; with an account: tallwright.init(), and TALLWRIGHT_KEY in .env

from openai import OpenAI  # noqa: E402

REFUND = {
    "type": "function",
    "function": {
        "name": "refund",
        "description": "Refund an order.",
        "parameters": {
            "type": "object",
            "properties": {"order": {"type": "string"}, "amount": {"type": "string"}},
            "required": ["order", "amount"],
        },
    },
}

response = OpenAI().chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Order 8812 arrived broken. Please refund the 120.00 EUR I paid."}],
    tools=[REFUND],
)
message = response.choices[0].message
print(message.content or [f"{call.function.name}({call.function.arguments})" for call in message.tool_calls or []])

tallwright.flush()  # before the program ends: wait for what is still being sent
