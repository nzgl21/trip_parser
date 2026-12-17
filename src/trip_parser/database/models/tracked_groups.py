from sqlalchemy import Boolean, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from trip_parser.database.base import Base


class TrackedGroup(Base):
    __tablename__ = "tracked_groups"

    __table_args__ = (
        UniqueConstraint(
            "provider",
            "provider_group_id",
            name="uq_tracked_groups_provider_group_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    provider: Mapped[str] = mapped_column(String(20), index=True)

    provider_group_id: Mapped[str] = mapped_column(String(100), index=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
