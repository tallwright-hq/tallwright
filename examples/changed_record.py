# SPDX-License-Identifier: Apache-2.0
"""Record a refund, change the amount afterwards, and see that the change shows. No key, no account.

    pip install "tallwright-cloud[local]"
    python examples/changed_record.py
"""

import base64
import json
from pathlib import Path

import tallwright_cloud as tallwright
from tallwright_core import opens_address

tallwright.init(key="local")  # Local Mode: everything stays on this computer

with tallwright.customer("urban-cycle", agent="refunds"):
    record = tallwright.capture("Refund of 4,000.00 EUR approved for order 8812", action_type="refund.approve")


def check(disclosure: dict[str, str]) -> str:
    """Whether this content is what was recorded: does it still open the recorded fingerprint?"""
    content, salt = base64.b64decode(disclosure["payload_b64"]), base64.b64decode(disclosure["salt"])
    return "unchanged" if opens_address(record.payload_hash, salt, content) else "DOES NOT MATCH"


# The content and its salt, as they lie on your disk. They are never sent.
kept = json.loads(Path(record.disclosure).read_text(encoding="utf-8"))

print(f"Recorded     {base64.b64decode(kept['payload_b64']).decode()}")
print(f"Fingerprint  {record.payload_hash[5:]}")
print(f"Check        {check(kept)}\n")

# Somebody lowers the amount before handing the record over. This changes a copy, not your evidence.
handed_over = {**kept, "payload_b64": base64.b64encode(b"Refund of 400.00 EUR approved for order 8812").decode()}

print(f"Handed over  {base64.b64decode(handed_over['payload_b64']).decode()}")
print(f"Check        {check(handed_over)}")

tallwright.close()
