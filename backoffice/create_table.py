#!/usr/bin/env python3
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import Base, Branch

engine = create_engine("sqlite:///inventory.db")
Base.metadata.create_all(engine)

with Session(engine) as session:
    session.add_all([Branch(name="Sydney"), Branch(name="Melbourne")])
    session.commit()