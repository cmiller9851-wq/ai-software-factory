# AI Software Factory

Autonomous coding agents that run without you in the loop.

**Start with one job. Scale to fleets.**

Each agent gets its own cloud machine and shows its work with videos, screenshots, and logs.

## Current Status

- ✅ Repository created
- ✅ One-job template ready
- ⏳ First live agent job
- ⏳ Cloud machine provisioning
- ⏳ Fleet orchestrator

## Quick Start: One Job

1. Clone this repo
2. Install dependencies (see `requirements.txt`)
3. Run the example agent:

```bash
python agents/one_job.py --task "Add a README section explaining the factory vision"
```

The agent will:
- Work in an isolated workspace
- Capture logs
- Take screenshots of progress
- Generate a short video of its work (via ffmpeg)
- Open a PR or push results

## Architecture for Scaling

```
┌────────────────┐
│   Control Plane   │  ← Orchestrator, job queue, budgets, policy
└───────┬───────┘
         │
    ┌─────┬─────┐
    │     │     │
  Agent1 Agent2 AgentN   ← Each on its own cloud machine / microVM / container
    │     │     │
  logs  video  PRs
```

### Recommended Open-Source Foundations (2026)

| Tool | Why | Link |
|------|-----|------|
| OpenHands | MIT, self-hostable coding agent platform with sandboxes | https://github.com/All-Hands-AI/OpenHands |
| UseAgent | AGPL, Claude Code / Codex on own cloud computers | https://github.com/useagenthq/useagent |
| OpenComputer | Apache-2.0, persistent VMs + Slack | https://github.com/diggerhq/opencomputer |
| Warp Factories | Factory-as-code, multi-agent orchestration | https://warp.dev/factories |

## Next Steps

1. Run the one-job template locally or in CI
2. Provision a cloud machine (AWS EC2, GCP, or Daytona/Cube sandbox)
3. Connect GitHub Actions or Automations for hands-off runs
4. Add fleet orchestrator with task graphs and budgets

Built for Cory Miller / QuickPrompt Solutions.
