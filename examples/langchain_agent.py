# SPDX-License-Identifier: Apache-2.0
"""A LangChain agent (LangGraph underneath): each model call, each tool call and its result are recorded.

    pip install "tallwright-cloud[local,langgraph]" langchain-openai
    python examples/langchain_agent.py          # needs OPENAI_API_KEY
"""

import tallwright_cloud as tallwright

tallwright.init(key="local")  # first; with an account: tallwright.init(), and TALLWRIGHT_KEY in .env

from langchain.agents import create_agent  # noqa: E402


def refund(order: str, amount: str) -> str:
    """Refund an order."""
    return f"Refunded {amount} for order {order}"


agent = create_agent("openai:gpt-4o-mini", tools=[refund], system_prompt="Refund broken orders with the tool.")

with tallwright.customer("urban-cycle", name="Urban Cycle"), tallwright.session():
    question = "Order 8812 arrived broken. Please refund the 120.00 EUR I paid."
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    print(result["messages"][-1].content)

tallwright.flush()  # before the program ends: wait for what is still being sent
