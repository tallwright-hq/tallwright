# SPDX-License-Identifier: Apache-2.0
"""One agent, many end customers: each customer's records are kept apart. No model, no key, no account.

    pip install "tallwright-cloud[local]"
    python examples/many_customers.py
"""

import tallwright_cloud as tallwright

tallwright.init(key="local")  # with an account: tallwright.init(), and TALLWRIGHT_KEY in .env

CONVERSATIONS = [
    ("4711", "Acme Dental", "Moved the appointment to Friday at 10:00"),
    ("4712", "Urban Cycle", "Refund of 120.00 EUR approved for order 8812"),
    ("4711", "Acme Dental", "Cancelled the appointment on Monday"),
]

for customer, name, action in CONVERSATIONS:
    # Your own id for the customer, and one session for each conversation.
    with tallwright.customer(customer, name=name), tallwright.session():
        record = tallwright.capture(action, action_type="assistant.action")
        print(f"{name:12} {record.record_id}  {action}")

tallwright.close()
