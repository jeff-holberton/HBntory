"""The shared database connection for the web app."""
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

DATABASE_PATH = "backoffice/data/inventory.db"
engine = create_engine(f"sqlite:///{DATABASE_PATH}")


def start_session():
	"""Open a new database session."""
	return Session(engine)
