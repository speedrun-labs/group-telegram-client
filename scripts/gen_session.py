"""One-off session string generator.

Run interactively:
    python scripts/gen_session.py

Pyrogram will prompt for phone number, the OTP sent to that account, and the
two-factor password if one is set. The printed SESSION_STRING goes into .env
as SESSION_STRING=... No session file is written to disk.
"""
import asyncio
import os
import sys

from pyrogram import Client


async def main() -> None:
    api_id = os.environ.get("API_ID") or input("API_ID: ").strip()
    api_hash = os.environ.get("API_HASH") or input("API_HASH: ").strip()

    async with Client(
        name="gen-session",
        api_id=int(api_id),
        api_hash=api_hash,
        in_memory=True,
    ) as client:
        session_string = await client.export_session_string()

    print("\n--- Paste into .env ---", file=sys.stderr)
    print(f"SESSION_STRING={session_string}")
    print("--- end ---", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
