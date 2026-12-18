# TradingView -> Telegram relay

Small FastAPI service: receives TradingView alert webhooks, validates them and
posts a formatted message to one Telegram forum topic.

## Run locally

```bash
pip install -r relay/requirements.txt          # from the repo root
set -a; . ./.env; set +a                       # see relay/.env.example (never commit .env)
uvicorn relay.app.main:build_app --factory --host 127.0.0.1 --port 8080 --no-access-log
```

Startup fails with `Missing required environment variables: ...` (names only)
if a required variable is unset.

Delivery check (waits for Telegram and reports the result):

```bash
curl -sS -X POST http://127.0.0.1:8080/test -H "X-Webhook-Secret: $WEBHOOK_SECRET"
# {"delivered":true,"detail":"delivered","attempts":1,"message_id":123}   (HTTP 200)
# {"delivered":false,"detail":"telegram HTTP 400: ...","attempts":1,...}  (HTTP 502)
```

## Endpoints

| Endpoint | Purpose |
|---|---|
| `POST /tv-webhook` | TradingView alert. Body is parsed as JSON whatever the content-type. |
| `GET /health` | `{"status":"ok"}` plus paper flag, uptime, queue depth, counters. No secrets. |
| `POST /test` | Sends "TEST MESSAGE - not a signal". Needs header `X-Webhook-Secret`. |

`/tv-webhook` checks, in order: body size (413) -> rate limit per IP and global
(429) -> JSON (400) -> secret (401, identical for missing and wrong) -> schema
(422) -> duplicate `(id, event)`.

Responses:

- `202 {"status":"accepted","id":...}` - queued; Telegram delivery happens in the background.
- `200 {"status":"duplicate","id":...}` - this `(id, event)` was already accepted.
  Deliberately 200, not 409, so TradingView does not record a retry as a failed webhook.
- `503` - delivery queue full.

An update (`tp1`/`tp2`/`sl`/`timeout`) whose `open` is unknown is still sent
(the relay may have restarted); a warning is logged and the message is not a reply.

If delivery fails after all retries, the `(id, event)` pair is released so the
same alert can be sent again, an error is logged and, when
`TELEGRAM_ADMIN_CHAT_ID` is set, one short notice goes to that chat.

## TradingView alert message

```json
{"secret":"<WEBHOOK_SECRET>","symbol":"{{ticker}}","tf":"{{interval}}",
 "pattern":"falling_wedge","side":"long","entry":2345.6,"sl":2338.1,
 "tp1":2353.1,"tp2":2361.0,"score":72,"id":"xau-60-1766066400","event":"open"}
```

Optional: `"of_flag": true|false|null` (shown as an info line, forward-test only)
and `"price": <fill price>` on update events. Numbers must be JSON numbers, not
quoted strings. Unknown fields are rejected. `id`: 1-128 chars of
`A-Z a-z 0-9 _ . : -`.

## Notes

- Run a single instance: dedupe, rate limits and reply threading are per-process.
  Set `dedupe.sqlite_path` in `config.toml` to keep dedupe state across restarts.
- Behind a proxy set `relay.client_ip_header` (e.g. `Fly-Client-IP`), otherwise
  the per-IP limit sees only the proxy address.
- The bot token is never logged: errors are reported by exception class or
  Telegram's own description, and all log output is redacted.
- Docker: `docker build -t tv-relay -f relay/Dockerfile relay`
- Tests (Telegram fully mocked): `pip install -r relay/requirements-dev.txt && python -m pytest tests/python -q`
