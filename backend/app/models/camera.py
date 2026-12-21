from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database.base import Base


class Camera(Base):
    __tablename__ = "CAMERA"

    camera_id = Column("Camera_ID", Integer, primary_key=True, index=True)
    camera_name = Column("Camera_Name", String(100), nullable=False)
    location_id = Column(
        "Location_ID",
        Integer,
        ForeignKey("LOCATION.Location_ID"),
        nullable=False
    )
    orientation = Column("Orientation", String(50), nullable=True)
    connection_info = Column("Connection_Info", String(255), nullable=True)
    status = Column("Status", String(20), nullable=False, default="Active")

    location = relationship("Location", back_populates="cameras")