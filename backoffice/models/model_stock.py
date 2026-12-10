#!/usr/bin/python3

"""
Makes a model Stock class
"""

from sqlalchemy import Column, Integer, String, ForeignKey, CheckConstraint
from .model_branch import Base


class Stock(Base):
    """
    Represents a Stock in an SQL database
    """

    __tablename__ = "stock"
    __table_args__ = (
        CheckConstraint("available_quantity >= 0", name="ck_quantity_not_negative"),
    )

    product_id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), primary_key=True)
    available_quantity = Column(Integer, default=0, nullable=False)

