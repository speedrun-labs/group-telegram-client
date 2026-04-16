from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pyrogram import errors as pe

_STATUS_BY_ERROR: dict[type[pe.RPCError], int] = {
    pe.UsersTooFew: 400,
    pe.PeerIdInvalid: 404,
    pe.ChatIdInvalid: 404,
    pe.UserPrivacyRestricted: 403,
    pe.ChatAdminRequired: 403,
}


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(pe.FloodWait)
    async def _flood(_: Request, exc: pe.FloodWait) -> JSONResponse:
        retry_after = int(getattr(exc, "value", 0) or 0)
        return JSONResponse(
            {"error": "FloodWait", "retry_after": retry_after},
            status_code=429,
            headers={"Retry-After": str(retry_after)},
        )

    @app.exception_handler(pe.ChannelInvalid)
    async def _migrated(_: Request, exc: pe.ChannelInvalid) -> JSONResponse:
        return JSONResponse(
            {
                "error": "ChannelInvalid",
                "hint": "chat may have migrated to supergroup; re-resolve the id",
                "message": str(exc),
            },
            status_code=409,
        )

    @app.exception_handler(pe.RPCError)
    async def _rpc(_: Request, exc: pe.RPCError) -> JSONResponse:
        status = _STATUS_BY_ERROR.get(type(exc), 502)
        return JSONResponse(
            {"error": type(exc).__name__, "message": str(exc)},
            status_code=status,
        )
