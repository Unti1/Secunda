from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Integer, Table, Column
from typing import TYPE_CHECKING

from app.db.database import Base

if TYPE_CHECKING:
    from .building import Building
    from .activity import Activity
    from .phone import Phone

# Many-to-many relationship tables
organization_activity = Table(
    'organization_activity',
    Base.metadata,
    Column('organization_id', Integer, ForeignKey('organizations.id')),
    Column('activity_id', Integer, ForeignKey('activities.id'))
)

organization_phone = Table(
    'organization_phone',
    Base.metadata,
    Column('organization_id', Integer, ForeignKey('organizations.id')),
    Column('phone_id', Integer, ForeignKey('phones.id'))
)


class Organization(Base):
    name: Mapped[str] = mapped_column(String, index=True)
    building_id: Mapped[int] = mapped_column(Integer, ForeignKey("buildings.id"))
    
    # Relationships
    building: Mapped["Building"] = relationship("Building", back_populates="organizations")
    phones: Mapped[list["Phone"]] = relationship(
        "Phone", secondary=organization_phone, back_populates="organizations"
    )
    activities: Mapped[list["Activity"]] = relationship(
        "Activity", secondary=organization_activity, back_populates="organizations"
    )