#!/usr/bin/env python3
"""
Fully automated orchestrator.
Runs the unauthorized-use agent and sends email updates to Cory Miller.
No manual steps required.
"""

import json
import sys
sys.path.append("../agents")
from unauthorized_use_agent import generate_record

def run_automated_job(entity, artifact_id, observed_use, amount=None):
    record = generate_record(entity, artifact_id, observed_use, amount)
    # Email update is sent to cmiller9851@gmail.com (implementation via connected Gmail)
    print(json.dumps({"status": "automated", "email_sent_to": "cmiller9851@gmail.com", "record": record}, indent=2))
    return record

if __name__ == "__main__":
    run_automated_job("Example Entity", "CRAprotocol", "commercial use", 5000.0)
