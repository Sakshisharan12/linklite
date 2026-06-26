import re
import uuid
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from app.config.settings import settings


class LinkBase(BaseModel):
    original_url: str = Field(..., description="The target URL to redirect to")

    @field_validator("original_url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validates that the original URL is in a valid HTTP/HTTPS format."""
        v_stripped = v.strip()
        url_regex = re.compile(
            r"^(https?):\/\/"  # http:// or https://
            r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|"  # domain...
            r"localhost|"  # localhost...
            r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"  # ...or ip
            r"(?::\d+)?"  # optional port
            r"(?:\/?|[/?]\S+)$", re.IGNORECASE
        )
        if not url_regex.match(v_stripped):
            raise ValueError("Invalid URL format. Must begin with http:// or https://")
        return v_stripped


class LinkCreate(LinkBase):
    custom_alias: Optional[str] = Field(
        None,
        min_length=3,
        max_length=50,
        description="Optional custom short URL path (alphanumeric, dashes, underscores)"
    )
    password: Optional[str] = Field(
        None,
        min_length=4,
        description="Optional password protecting the redirect link"
    )
    expires_at: Optional[datetime] = Field(
        None,
        description="Optional explicit UTC expiration timestamp"
    )

    @field_validator("custom_alias")
    @classmethod
    def validate_custom_alias(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v_stripped = v.strip()
        if not re.match(r"^[a-zA-Z0-9_-]+$", v_stripped):
            raise ValueError("Custom alias must contain only letters, numbers, hyphens, and underscores")
        return v_stripped


class LinkUpdate(BaseModel):
    original_url: Optional[str] = None
    is_active: Optional[bool] = None
    expires_at: Optional[datetime] = None


class LinkResponse(LinkBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    short_code: str
    custom_alias: Optional[str]
    expires_at: Optional[datetime]
    is_active: bool
    created_at: datetime
    is_password_protected: bool = False
    short_url: str = ""

    @model_validator(mode="before")
    @classmethod
    def resolve_dynamic_fields(cls, data: Any) -> Any:
        if data is None:
            return data
        if isinstance(data, dict):
            code_to_use = data.get("custom_alias") or data.get("short_code")
            if code_to_use:
                data["short_url"] = f"{settings.SHORT_LINK_BASE_URL}/{code_to_use}"
            data["is_password_protected"] = bool(data.get("password_hash") or data.get("is_password_protected"))
        else:
            code_to_use = getattr(data, "custom_alias", None) or getattr(data, "short_code", None)
            if code_to_use:
                setattr(data, "short_url", f"{settings.SHORT_LINK_BASE_URL}/{code_to_use}")
            setattr(data, "is_password_protected", bool(getattr(data, "password_hash", None)))
        return data


class LinkUnlock(BaseModel):
    password: str = Field(..., description="The password to unlock the link")
