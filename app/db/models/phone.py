from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String

from app.db.database import Base


class Phone(Base):
    number: Mapped[str] = mapped_column(String, unique=True, index=True)
    
    # Many-to-many relationship with organizations
    organizations: Mapped[list["Organization"]] = relationship(
        "Organization", secondary="organization_phone", back_populates="phones"
    )