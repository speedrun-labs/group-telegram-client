from typing import Any, Union

from pydantic import BaseModel, Field

UserRef = Union[int, str]


class CreateGroupRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    user_ids: list[UserRef] = Field(min_length=1)


class GroupResponse(BaseModel):
    chat_id: int
    title: str
    migrated_to_supergroup: bool


class InviteLinkRequest(BaseModel):
    expire_seconds: int | None = Field(default=None, ge=1)
    member_limit: int | None = Field(default=None, ge=1, le=99999)


class InviteLinkResponse(BaseModel):
    invite_link: str
    expire_date: int | None = None
    member_limit: int | None = None


class PromoteRequest(BaseModel):
    user_id: UserRef


class PromoteResponse(BaseModel):
    chat_id: int
    user_id: UserRef
    promoted: bool


class HealthResponse(BaseModel):
    status: str
    me: dict[str, Any]
