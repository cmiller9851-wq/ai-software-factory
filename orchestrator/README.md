# Orchestrator (sketch)

Manages the software factory loop:

- **Job queue** — pull open issues or a PRD-derived backlog
- **Agent fleets** — spin up isolated machines (or containers) per agent
- **Cloud machine provisioning** — one agent per machine for isolation
- **Budget / token tracking** — enforce limits per job and overall
- **Artifact collection** — gather logs, screenshots, videos, and test reports from each agent
- **Human gates** — optional approval for high-risk changes (security, architecture)
- **Review loop** — independent reviewers that did not write the code decide merge

## Current seed

Start by running `agents/one_job.py` multiple times (or in parallel on different machines).
Each run drops artifacts under `artifacts/`.

Next steps:
1. Build a simple queue that assigns tasks to agent instances.
2. Collect and index artifacts after each job.
3. Add a merge gate that checks test results + reviewer signals.
4. Wire to GitHub issues / PRs for full automation.

See `agents/one_job.py` for the single-job contract the orchestrator should call.
