from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Integer

from app.db.database import Base


class Activity(Base):
    name: Mapped[str] = mapped_column(String, index=True)
    parent_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("activities.id"))
    level: Mapped[int] = mapped_column(Integer, default=1)
    
    # Self-referential relationship for tree structure
    parent: Mapped["Activity | None"] = relationship(
        "Activity", remote_side="Activity.id", back_populates="children"
    )
    children: Mapped[list["Activity"]] = relationship(
        "Activity", back_populates="parent"
    )
    
    # Many-to-many relationship with organizations
    organizations: Mapped[list["Organization"]] = relationship(
        "Organization", secondary="organization_activity", back_populates="activities"
    )