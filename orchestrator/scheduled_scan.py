#!/usr/bin/env python3
"""
Calibrated scheduled scan.
- Daily at 12:00 UTC (07:00 EST)
- Routes exclusively to Stripe account acct_1SWSFl91rcBNOGHh
- crypto_payments active, no bank dependency
- Email updates to cmiller9851@gmail.com
"""

import json
from datetime import datetime, timezone, timedelta

STRIPE_ACCOUNT = "acct_1SWSFl91rcBNOGHh"  # QuickPrompt Solutions, crypto_payments active
RESPONSE_WINDOW_DAYS = 7
EMAIL = "cmiller9851@gmail.com"

def build_checkout_payload(entity, artifact_id, amount_cents, description):
    now = datetime.now(timezone.utc)
    due = now + timedelta(days=RESPONSE_WINDOW_DAYS)
    return {
        "mode": "payment",
        "success_url": "https://example.com/success",
        "cancel_url": "https://example.com/cancel",
        "line_items": [{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": f"IP License / Compliance – {artifact_id}"},
                "unit_amount": amount_cents
            },
            "quantity": 1
        }],
        "metadata": {
            "entity": entity,
            "artifact_id": artifact_id,
            "beneficiary": "Cory Miller / QuickPrompt Solutions",
            "stripe_account": STRIPE_ACCOUNT,
            "payment_methods": ["card", "crypto"],
            "created_at_utc": now.isoformat(),
            "due_at_utc": due.isoformat(),
            "response_window_days": RESPONSE_WINDOW_DAYS
        },
        "status": "READY_FOR_CREATION"
    }

def run_scan():
    findings = []
    results = []
    for f in findings:
        payload = build_checkout_payload(
            f["entity"], f["artifact_id"], f["amount_cents"], f["description"]
        )
        results.append({
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "checkout_payload": payload,
            "email_update": EMAIL
        })
    return {
        "scan_time_utc": datetime.now(timezone.utc).isoformat(),
        "schedule": "daily 12:00 UTC (07:00 EST)",
        "stripe_account": STRIPE_ACCOUNT,
        "results": results
    }

if __name__ == "__main__":
    print(json.dumps(run_scan(), indent=2))
