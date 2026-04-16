from fastapi import HTTPException
from pyrogram import Client

from .config import settings

_client: Client | None = None


def build_client() -> Client:
    return Client(
        name="api",
        api_id=settings.API_ID,
        api_hash=settings.API_HASH,
        session_string=settings.SESSION_STRING,
        sleep_threshold=0,
        in_memory=True,
    )


def set_client(c: Client) -> None:
    global _client
    _client = c


def get_client() -> Client:
    if _client is None:
        raise HTTPException(status_code=503, detail="telegram client not started")
    return _client
