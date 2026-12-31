# SPDX-License-Identifier: Apache-2.0
"""Cloud Proof for an OpenAI Agents SDK run: the SDK's own run hooks, handed the client you already built.

    from agents import Runner
    from tallwright_cloud import Tallwright
    from tallwright_openai_agents import TallwrightHooks

    client = Tallwright(ingest_url, archive_key, "./tallwright-evidence")
    result = await Runner.run(agent, "Refund ticket 8812", hooks=TallwrightHooks(client))

It decides when to hand the client an event and what content to hand it, and nothing else
(https://docs.tallwright.com/adapters). The commitment, the evidence, sending, sending again and the
receipt are the client's; the projection is :mod:`tallwright_openai_agents.projection`.

- ``on_llm_start`` and ``on_llm_end``: what the model received (instructions, input items, the tools offered)
  and what it answered (``reply``), as one context record, made when the answer is there. The last answer of a
  run, where a promise to a customer stands, has no next model call to carry it. A call whose answer never
  comes (it raised, the run was stopped) is recorded with ``reply`` None, once the run's context is let go.
- ``on_tool_start``: the tool and its arguments BEFORE it runs, as an action (``action_type`` = the
  tool's name).
- ``on_tool_end``: what the tool returned, as the agent received it, as context. A tool that raised
  returns what the SDK made of the error for the model, and that is what is recorded.
- ``on_handoff``: a handoff to another agent, as an action (``action_type`` = ``handoff``).
- The agent's reasoning or intent is never recorded: reasoning items are left out of the projection, of the
  answer as of the input.

**Best effort by default, fail-closed when asked.** By default every event is handed to a thread of the
SDK's own (``tallwright_cloud.handoff``), which keeps its evidence and sends it, so a run waits for neither
the disk nor the network, an evidence bucket's included; a failure is logged by its type, never with
content, and the run goes on. With ``fail_closed=True`` an action is handed
to ``client.acapture`` before the tool runs, and a capture the door did not confirm stops the tool: the
SDK raises it out of ``Runner.run`` wrapped in its ``UserError``. Any other failure raises too. The action's
record is sent later, so a second one says that it was not taken (``stopped:refund``, ``handoff.stopped``).
"""

from __future__ import annotations

import contextvars
import logging
import weakref
from collections.abc import Callable, Set
from typing import Any

from agents import RunHooks
from tallwright_cloud import Flushed, Tallwright, handoff, hub
from tallwright_cloud.ids import agent_unless_named
from tallwright_core.redact import CREDENTIAL_KEYS

from .projection import action_payload, answered_by, context_payload, handoff_payload, reply_payload, result_payload, unread

LOG = logging.getLogger("tallwright_openai_agents")

#: Gives the client of the Environment a run records into, from that run's context: the object your code
#: passed as ``Runner.run(..., context=...)``.
ClientFor = Callable[[Any], Tallwright]


class _Asked:
    """A model call that went out: what the model received, until its answer comes to share its record. One whose
    answer never comes is handed over without it, for the customer and the agent it was made for; once."""

    def __init__(self, content: dict[str, Any], client: Callable[[], Any]) -> None:
        self._content: dict[str, Any] | None = content
        self._client = client
        self._where = contextvars.copy_context()
        self.let_go: Any = None

    def taken(self) -> dict[str, Any] | None:
        content, self._content = self._content, None
        if self.let_go is not None:
            self.let_go.detach()
        return content

    def end(self) -> None:
        content = self.taken()
        if content is None:
            return
        try:
            self._where.run(handoff.hand, "a model call", self._client, lambda: [({**content, **unread()}, None)])
        except Exception as failed:  # noqa: BLE001 - nobody waits for this one, and it says so
            LOG.warning("a model call was not recorded: %s (best effort)", type(failed).__name__)


class TallwrightHooks(RunHooks[Any]):
    """Records an OpenAI Agents SDK run's context and actions into Cloud Proof.

    Hand it ``client``, a :class:`~tallwright_cloud.Tallwright` built by you, or ``client_for``, which gives
    one per run when one process serves many end customers (``Environments.client``). It never builds a
    client and never reads a key. ``actor_authority`` is the role or rule the agent's actions run under,
    never a person; it is set on actions only. The values of the credential keys
    (``CREDENTIAL_KEYS``) are withheld from arguments, messages and results, with the path of each recorded;
    ``redact_keys`` names more, in any letter case. A run takes one ``hooks``: to add your own,
    subclass this and call ``super()`` in each hook you override.
    """

    def __init__(
        self,
        client: Tallwright | None = None,
        *,
        client_for: ClientFor | None = None,
        fail_closed: bool = False,
        actor_authority: str | None = None,
        redact_keys: Set[str] = frozenset(),
    ) -> None:
        if (client is None) == (client_for is None):
            raise TypeError("hand the hooks a client or a client_for, and not both")
        self._client = client
        self._client_for = client_for
        self._fail_closed = fail_closed
        self._authority = actor_authority
        self._keys = CREDENTIAL_KEYS | {key.lower() for key in redact_keys}
        #: The clients these hooks have handed events to, so ``pending`` and ``flush`` reach each.
        self._used: dict[int, Tallwright] = {} if client is None else {id(client): client}
        #: The model calls that wait for their answer, by the run's context and the agent: one at a time for each.
        self._asked: dict[tuple[int, int], _Asked] = {}

    def pending(self) -> list[str]:
        """Records handed to a client here and never confirmed or refused (``client.pending()``)."""
        return [name for client in self._used.values() for name in client.pending()]

    def flush(self, timeout: float | None = 30.0) -> list[Flushed]:
        """Wait for what was handed over and submitted, client by client (``client.flush()``), at the end of a run."""
        handoff.drain(timeout)
        return [client.flush(timeout) for client in self._used.values()]

    def _of(self, context: Any) -> Tallwright:
        if self._client is not None:
            return self._client
        assert self._client_for is not None
        client = self._client_for(getattr(context, "context", None))
        self._used.setdefault(id(client), client)
        return client

    async def _hand(self, context: Any, agent: Any, what: str, build: Callable[[], tuple[Any, str | None]]) -> None:
        with agent_unless_named(getattr(agent, "name", None)):
            await self._record(context, what, build)

    async def _record(self, context: Any, what: str, build: Callable[[], tuple[Any, str | None]]) -> None:
        try:
            content, action_type = build()
            client = self._of(context)
            if not self._fail_closed:
                handoff.hand(what, hub.bound(client), lambda: [(content, action_type)], self._authority)
            elif action_type is not None:
                try:
                    await client.acapture(content, action_type=action_type, actor_authority=self._authority)
                except BaseException as unconfirmed:
                    handoff.stopped(hub.bound(client), content, action_type, unconfirmed, self._authority)
                    raise
            else:
                await client.asubmit(content)
        except Exception as failed:  # noqa: BLE001 - best effort must not stop the run, and says so
            if self._fail_closed:
                raise
            LOG.warning("%s was not recorded: %s; the run goes on (best effort)", what, type(failed).__name__)

    async def on_llm_start(self, context: Any, agent: Any, system_prompt: str | None, input_items: list[Any]) -> None:
        key = (id(context), id(agent))
        self._unanswered(key)
        try:
            content = context_payload(agent, system_prompt, input_items, self._keys)
            client = self._of(context)
            with agent_unless_named(getattr(agent, "name", None)):
                asked = _Asked(content, hub.bound(client))
            # If no answer comes: handed over when the run's context is let go, or when recording is closed.
            asked.let_go = weakref.finalize(context, self._unanswered, key)
            handoff.arriving(asked)
            self._asked[key] = asked
        except Exception as failed:  # noqa: BLE001 - best effort must not stop the run, and says so
            if self._fail_closed:
                raise
            LOG.warning("a model call was not recorded: %s; the run goes on (best effort)", type(failed).__name__)

    def _unanswered(self, key: tuple[int, int]) -> None:
        asked = self._asked.pop(key, None)
        if asked is not None:
            asked.end()

    async def on_llm_end(self, context: Any, agent: Any, response: Any) -> None:
        def build() -> tuple[Any, str | None]:
            reply = reply_payload(response, self._keys)  # first: one that cannot be read leaves the request waiting
            asked = self._asked.pop((id(context), id(agent)), None)
            # An answer whose request is not here (a run resumed in another process) is recorded all the same.
            request = (None if asked is None else asked.taken()) or answered_by(agent)
            return {**request, **reply}, None

        await self._hand(context, agent, "a model call", build)

    async def on_tool_start(self, context: Any, agent: Any, tool: Any) -> None:
        await self._hand(context, agent, "a tool call", lambda: action_payload(context, agent, tool, self._keys))

    async def on_tool_end(self, context: Any, agent: Any, tool: Any, result: Any) -> None:
        await self._hand(context, agent, "a tool's result", lambda: (result_payload(context, tool, result, self._keys), None))

    async def on_handoff(self, context: Any, from_agent: Any, to_agent: Any) -> None:
        await self._hand(context, from_agent, "a handoff", lambda: (handoff_payload(from_agent, to_agent), "handoff"))
