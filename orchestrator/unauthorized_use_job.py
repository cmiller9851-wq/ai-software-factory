#!/usr/bin/env python3
"""
Orchestrator job: calls the unauthorized-use agent and writes DRAFT records.
All revenue configurations target Cory Miller live Stripe accounts.
"""

import json
import sys
sys.path.append("../agents")
from unauthorized_use_agent import generate_draft

def run_job(entity, artifact_id, observed_use, amount=None):
    record = generate_draft(entity, artifact_id, observed_use, amount)
    # In production this would write to the unauthorized-use-tracker repo or a queue
    print(json.dumps(record, indent=2))
    return record

if __name__ == "__main__":
    run_job("Example Entity", "CRAprotocol", "commercial use", 5000.0)
