from sqlalchemy import Column, Integer, String, Numeric
from sqlalchemy.orm import relationship

from app.database.base import Base


class Location(Base):
    __tablename__ = "LOCATION"

    location_id = Column("Location_ID", Integer, primary_key=True, index=True)
    location_name = Column("Location_Name", String(150), nullable=False)
    latitude = Column("Latitude", Numeric(10, 7), nullable=True)
    longitude = Column("Longitude", Numeric(10, 7), nullable=True)

    cameras = relationship("Camera", back_populates="location")
    