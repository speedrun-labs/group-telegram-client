import hmac
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Header, HTTPException
from pyrogram import Client, raw
from pyrogram.enums import ChatType
from pyrogram.types import ChatPrivileges

from .config import settings
from .schemas import (
    CreateGroupRequest,
    GroupResponse,
    HealthResponse,
    InviteLinkRequest,
    InviteLinkResponse,
    PromoteRequest,
    PromoteResponse,
)
from .telegram_client import get_client


async def require_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    if x_api_key is None or not hmac.compare_digest(x_api_key, settings.API_KEY):
        raise HTTPException(status_code=401, detail="invalid api key")


router = APIRouter(dependencies=[Depends(require_api_key)])


@router.get("/healthz", response_model=HealthResponse)
async def healthz(client: Client = Depends(get_client)) -> HealthResponse:
    me = await client.get_me()
    return HealthResponse(
        status="ok",
        me={"id": me.id, "username": me.username, "first_name": me.first_name},
    )


@router.post("/groups", response_model=GroupResponse)
async def create_group(
    body: CreateGroupRequest,
    client: Client = Depends(get_client),
) -> GroupResponse:
    chat = await client.create_group(title=body.title, users=body.user_ids)
    return GroupResponse(
        chat_id=chat.id,
        title=chat.title,
        migrated_to_supergroup=chat.type == ChatType.SUPERGROUP,
    )


@router.post("/groups/{chat_id}/invite-link", response_model=InviteLinkResponse)
async def invite_link(
    chat_id: int,
    body: InviteLinkRequest,
    client: Client = Depends(get_client),
) -> InviteLinkResponse:
    if body.expire_seconds is None and body.member_limit is None:
        link = await client.export_chat_invite_link(chat_id)
        return InviteLinkResponse(invite_link=link)

    expire_date = (
        datetime.now(timezone.utc) + timedelta(seconds=body.expire_seconds)
        if body.expire_seconds is not None
        else None
    )
    invite = await client.create_chat_invite_link(
        chat_id,
        expire_date=expire_date,
        member_limit=body.member_limit,
    )
    return InviteLinkResponse(
        invite_link=invite.invite_link,
        expire_date=(
            int(invite.expire_date.timestamp()) if invite.expire_date else None
        ),
        member_limit=invite.member_limit,
    )


@router.post("/groups/{chat_id}/admins", response_model=PromoteResponse)
async def promote(
    chat_id: int,
    body: PromoteRequest,
    client: Client = Depends(get_client),
) -> PromoteResponse:
    # Supergroup/channel ids are <= -1e12 ("-100..."); basic group ids sit in (-1e12, 0).
    if -1_000_000_000_000 < chat_id < 0:
        user_peer = await client.resolve_peer(body.user_id)
        if isinstance(user_peer, raw.types.InputPeerSelf):
            input_user: raw.base.InputUser = raw.types.InputUserSelf()
        else:
            input_user = raw.types.InputUser(
                user_id=user_peer.user_id,
                access_hash=user_peer.access_hash,
            )
        await client.invoke(
            raw.functions.messages.EditChatAdmin(
                chat_id=abs(chat_id),
                user_id=input_user,
                is_admin=True,
            )
        )
    else:
        await client.promote_chat_member(
            chat_id,
            body.user_id,
            privileges=ChatPrivileges(can_manage_chat=True),
        )
    return PromoteResponse(chat_id=chat_id, user_id=body.user_id, promoted=True)
