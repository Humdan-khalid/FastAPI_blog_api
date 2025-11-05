from sqlmodel import SQLModel , create_engine
from dotenv import load_dotenv
import os
load_dotenv()

database_url = os.getenv("DATABASE_URL")

ENGINE = create_engine(database_url , echo = True)

def create_tables():
    SQLModel.metadata.create_all(ENGINE)
    