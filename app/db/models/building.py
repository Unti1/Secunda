from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Float

from app.db.database import Base


class Building(Base):
    address: Mapped[str] = mapped_column(String, index=True)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    
    # Relationships
    organizations: Mapped[list["Organization"]] = relationship(
        "Organization", back_populates="building"
    )