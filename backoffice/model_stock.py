#!/usr/bin/python3

"""
Makes a model Stock class
"""

from sqlalchemy import Column, Integer, String
from model_branch import Base


class Stock(Base):
    """
    Represents a Stock in an SQL database
    """

    __tablename__ = "stock"

    id = Column(Integer, primary_key=True, nullable=False)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    available_quantity = Column(Integer, nullable=False)


    # Checks if changing stock below 0
    @validate("stock")
    def validate_stock(self, key, value):
        if value < 0:
            raise ValueError("Stock cannot be negative")
        return value