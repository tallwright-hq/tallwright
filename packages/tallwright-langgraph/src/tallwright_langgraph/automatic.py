# SPDX-License-Identifier: Apache-2.0
"""Turned on by ``tallwright_cloud.init()``: every agent ``create_agent`` makes gets the middleware, last.

The established shape (Sentry's LangChain integration, Datadog's): the SDK's ``init`` turns the framework's
recording on, and the agent code keeps no line of its own. Here that is ``langchain.agents.create_agent``:
replaced by one that appends :class:`TallwrightMiddleware` to the agent's middleware, last in the list as
its README asks, unless the list holds one already. Code that imported ``create_agent`` before ``init()``
holds the function as it was, which is why ``init()`` comes first; a module that does is named in a warning.
"""

from __future__ import annotations

import functools
import logging
import sys
from typing import Any

from .middleware import TallwrightMiddleware

LOG = logging.getLogger("tallwright_langgraph")

_MARK = "__tallwright_auto__"


def auto(client: Any) -> None:
    """Every agent made with ``create_agent`` from now on records into ``client`` (``tallwright_cloud.recorder``)."""
    import langchain.agents as agents
    import langchain.agents.factory as factory

    original = factory.create_agent
    if getattr(original, _MARK, False):
        return

    @functools.wraps(original)
    def create_agent(*args: Any, middleware: Any = (), **kwargs: Any) -> Any:
        given = list(middleware or ())
        if not any(isinstance(one, TallwrightMiddleware) for one in given):
            given.append(TallwrightMiddleware(client))
        return original(*args, middleware=given, **kwargs)

    setattr(create_agent, _MARK, True)
    factory.create_agent = create_agent
    agents.create_agent = create_agent
    if early := _holding(original):
        LOG.warning(
            "NOT RECORDED: %s imported create_agent before tallwright.init() ran, so the agents made there are not "
            "recorded. Call tallwright.init() above that import",
            ", ".join(early),
        )


def _holding(original: Any) -> list[str]:
    """The program's modules that took ``create_agent`` as it was before :func:`auto` replaced it."""
    return sorted(
        name
        for name, module in list(sys.modules.items())
        if name.partition(".")[0] != "langchain" and any(value is original for value in list(getattr(module, "__dict__", {}).values()))
    )
