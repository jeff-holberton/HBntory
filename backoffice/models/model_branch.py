#!/usr/bin/python3

"""
Makes a model Branch class
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Branch(Base):
    """
    Represents a Branch in an SQL database
    """

    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, nullable=False)
    location = Column(String(128), nullable=False)
    address = Column(String(128), nullable=False)
