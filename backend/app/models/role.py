from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database.base import Base


class Role(Base):
    __tablename__ = "ROLE"

    role_id = Column("Role_ID", Integer, primary_key=True, index=True)
    role_name = Column("Role_Name", String(50), nullable=False)
    description = Column("Description", String(255), nullable=True)

    users = relationship("User", back_populates="role")