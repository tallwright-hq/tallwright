# SPDX-License-Identifier: Apache-2.0
"""The OpenAI Agents SDK: each model call, each tool call, each handoff and each result are recorded.

    pip install "tallwright-cloud[local,openai-agents]"
    python examples/openai_agents_sdk.py        # needs OPENAI_API_KEY
"""

import tallwright_cloud as tallwright

tallwright.init(key="local")  # first; with an account: tallwright.init(), and TALLWRIGHT_KEY in .env

from agents import Agent, Runner, function_tool  # noqa: E402


@function_tool
def refund(order: str, amount: str) -> str:
    """Refund an order."""
    return f"Refunded {amount} for order {order}"


agent = Agent(name="Refunds", instructions="Refund broken orders with the tool.", model="gpt-4o-mini", tools=[refund])

with tallwright.customer("urban-cycle", name="Urban Cycle"), tallwright.session():
    result = Runner.run_sync(agent, "Order 8812 arrived broken. Please refund the 120.00 EUR I paid.")
    print(result.final_output)

tallwright.flush()  # before the program ends: wait for what is still being sent
