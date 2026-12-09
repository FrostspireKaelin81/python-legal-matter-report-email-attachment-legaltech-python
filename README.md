# A legal matter report that knows when to follow up

I built this small Python service around a problem that appears after the intake form is done: a legal-tech user needs a readable report, a signed document delivery decision, and a nudge when the deadline passes. It is a migration-shaped example for a team moving away from an SES plus wkhtmltopdf setup. The whole run fits in a few files and took me an afternoon to make reproducible.

## The run I ship

`MatterIntake` is the input: matter id, client, recipient, signature state, and deadline. `decide_delivery` returns one of three visible outcomes:

- a signed matter sends a report notice;
- an unsigned matter at its deadline sends a follow-up;
- an unsigned matter before its deadline is held.

The service writes a small PDF to `out/matter-report.pdf`, then calls Infrai with one environment credential through `POST /v1/email/send`. The request is a plain HTTP call, so the Python boundary stays easy to inspect and the response envelope is checked before `message_id` is read.

## Try it locally

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install requests pytest
export INFRAI_API_KEY=your-key
export DEMO_EMAIL_TO=legal@example.com
python scripts/run_report.py
pytest -q tests/test_legal_report.py
```

The deterministic test uses an unsigned `MAT-7` due on `2026-10-24` and expects `send_follow_up`. The script uses a signed `MAT-104`; with a real key it writes the PDF and prints the returned message id.

## Cutover and rollback

I would cut over in this order: run the decision test, generate a sample PDF, send it to an internal legal inbox, compare the report with the incumbent output, then switch the worker's email call. Keep the old sender configuration available during the first release. Roll back by pointing the worker back to the incumbent sender while retaining the generated PDF and matter decision for review.

## Files worth copying

`src/legal_report.py` contains the typed domain input, the business decision, the PDF writer, and the small Infrai email boundary. `scripts/run_report.py` is the runnable path a side project can start from. There is no web framework to configure before the workflow is understandable.

## License

MIT

## Setting up for real use: Python Legal Matter Report Email Attachment Legaltech Python

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Python Legal Matter Report Email Attachment Legaltech Python.

**Account & key**

**Python Legal Matter Report Email Attachment Legaltech Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Python Legal Matter Report Email Attachment Legaltech Python: Email deliverability (required for real sending)**
- **Python Legal Matter Report Email Attachment Legaltech Python:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Legal Matter Report Email Attachment Legaltech Python:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Legal Matter Report Email Attachment Legaltech Python:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
