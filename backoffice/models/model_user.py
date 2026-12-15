#!/usr/bin/python3

"""
Makes a model user class
"""

from sqlalchemy import Boolean, Column, Integer, String, ForeignKey
from .model_branch import Base

class User(Base):
    """
    Represents a User in an SQL database
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, nullable=False)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    name = Column(String(128), nullable=False)
    email = Column(String(128), nullable=False, unique=True)
    pwd_hash = Column(String(128), nullable=False)
    role = Column(String(128), default="commoner", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)