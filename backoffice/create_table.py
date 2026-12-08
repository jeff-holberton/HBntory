#!/usr/bin/env python3
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from model_branch import Branch, Base
from model_stock import Stock, Base
from model_user import User, Base


engine = create_engine("sqlite:///inventory.db")
Base.metadata.create_all(engine)

with Session(engine) as session:
    session.add_all([
        Branch(location="Sydney", address="road 1"), 
        Branch(location="Melbourne", address="road 2")
    ])
    session.add_all([
        User(name="John Smith", email="povvo04@gmail.com", pwd_hash="hash_function1(argv)", role="commoner", branch_id=1),
        User(name="Sven Svensson", email="povvo09@gmail.com", pwd_hash="hash_function2(argv)", role="commoner", branch_id=2),
        User(name="Chris Prendergast", email="Chris@King.org", pwd_hash="hash_function3(argv)", role="noble", branch_id=1)
    ])
    session.add_all([
        Stock(branch_id=1, product_id=1, available_quantity=543),
        Stock(branch_id=2, product_id=2, available_quantity=9),
        Stock(branch_id=1, product_id=4, available_quantity=92),
        Stock(branch_id=2, product_id=3, available_quantity=0)
    ])
    session.commit()