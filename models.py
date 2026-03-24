from sqlalchemy import Column, Integer, String, Numeric, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

class CarbonEntry(Base):
    __tablename__ = "carbon_entries"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    activity_type = Column(String(100))
    description = Column(Text)
    amount = Column(Numeric)
    unit = Column(String(50))
    co2_equivalent = Column(Numeric)
    source = Column(String(50))
    recorded_at = Column(TIMESTAMP, server_default=func.now())