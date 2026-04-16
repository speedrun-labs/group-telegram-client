import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .errors import install_error_handlers
from .routes import router
from .telegram_client import build_client, set_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logging.getLogger("pyrogram").setLevel(logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = build_client()
    await client.start()
    set_client(client)
    try:
        yield
    finally:
        await client.stop()


app = FastAPI(title="Telegram Basic Groups API", lifespan=lifespan)
install_error_handlers(app)
app.include_router(router)
