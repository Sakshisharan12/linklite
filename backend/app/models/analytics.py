import uuid
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Click(Base):
    """Click Model representing short URL click/redirect analytics."""
    __tablename__ = "clicks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    link_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("links.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    browser: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True
    )
    os: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True
    )
    device: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True
    )
    country: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )
    referrer: Mapped[str] = mapped_column(
        String(255),
        nullable=True
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True
    )

    # Relationships
    link: Mapped["Link"] = relationship(
        "Link",
        back_populates="clicks"
    )
