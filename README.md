# AI Software Factory

## Unauthorized-use tracking (fully automated)

- Agents run without manual intervention.
- Notices and Stripe invoice configurations are generated automatically.
- All revenue routes to Cory Miller live Stripe accounts.
- Email updates are sent to cmiller9851@gmail.com for every action.

No manual steps required. Workflows notify by email.

## One Job Agent

The seed agent lives in `agents/one_job.py`. It demonstrates:

- Timestamped logging
- Screenshot placeholders (real PNGs)
- Optional video assembly
- Structured result return

Run it:

```bash
python agents/one_job.py --task "Implement feature X"
```

See `agents/README.md` and `tests/test_one_job.py` for more.
