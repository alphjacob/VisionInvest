from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database.base import Base


class User(Base):
    __tablename__ = "USER"

    user_id = Column("User_ID", Integer, primary_key=True, index=True)
    name = Column("Name", String(100), nullable=False)
    email = Column("Email", String(100), nullable=False, unique=True)
    password = Column("Password", String(255), nullable=False)
    status = Column("Status", String(20), nullable=False, default="Active")
    role_id = Column("Role_ID", Integer, ForeignKey("ROLE.Role_ID"), nullable=False)

    role = relationship("Role", back_populates="users")