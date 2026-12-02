import os

DEFAULT_DATABASE_URL = "sqlite:///./vehicles.db"

DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
