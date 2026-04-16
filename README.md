# Telegram Basic Groups API

FastAPI service wrapping Pyrogram to create Telegram basic groups, generate invite links, and promote members to admin via REST.

## Setup

1. Get `API_ID` and `API_HASH` from https://my.telegram.org.
2. `pip install -e .`
3. Generate a session string (one-off, interactive — enter phone, OTP, and 2FA password if set):

   ```sh
   python scripts/gen_session.py
   ```

4. Copy `.env.example` to `.env` and fill in:
   - `API_ID` / `API_HASH` from step 1
   - `SESSION_STRING` from step 3
   - `API_KEY` — any random string; required on every request

5. Run:

   ```sh
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```

## Security

- `SESSION_STRING` is equivalent to your Telegram login. Treat it like a password — never commit, never log, never share. Rotate by re-running `scripts/gen_session.py`.
- Bind to `127.0.0.1` unless you have network isolation and reverse-proxy auth in place.
- The `X-API-Key` header is defense in depth, not a substitute for network isolation.
- Single-tenant: one session = one Telegram account = one service instance.

## Endpoints

All endpoints require `X-API-Key: $API_KEY`.

| Method | Path | Body |
|---|---|---|
| GET | `/healthz` | — |
| POST | `/groups` | `{"title": str, "user_ids": [int\|str]}` |
| POST | `/groups/{chat_id}/invite-link` | `{"expire_seconds"?: int, "member_limit"?: int}` |
| POST | `/groups/{chat_id}/admins` | `{"user_id": int\|str}` |

### Error responses

| Status | Condition |
|---|---|
| 400 | `UsersTooFew` on create |
| 401 | Missing/bad `X-API-Key` |
| 403 | `UserPrivacyRestricted`, `ChatAdminRequired` |
| 404 | `PeerIdInvalid`, `ChatIdInvalid` |
| 409 | Basic group migrated to supergroup — old `chat_id` no longer valid |
| 429 | `FloodWait` — includes `Retry-After` header |
| 502 | Any other Telegram RPC error |

## Notes

- Prefer **numeric `user_id`** over `@username` in requests. On a freshly booted service Pyrogram has not resolved unknown usernames yet, which can surface as `PeerIdInvalid`.
- Basic groups can silently migrate to supergroups on certain events (size cap, some admin operations). When that happens the original `chat_id` becomes invalid — re-discover the new id via the Telegram client app or by observing the 409 response.
