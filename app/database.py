from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import psycopg
from psycopg.rows import dict_row

from app.config import settings

SQLALCHEMY_DATABASE_URL = (f'postgresql://{settings.database_username}:{settings.database_password}'
                           f'@{settings.database_hostname}:{settings.database_port}/{settings.database_name}')

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

#Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#Connection to the postgres database
# try:
#     conn = psycopg.connect("dbname=fastapi user=postgres password=admin ")
#     cursor = conn.cursor(row_factory=psycopg.rows.dict_row)
#     print("Connected to PostgresSQL successfully")
# except Exception as error:
#     print("Connection to PostgresSQL failed")
#     print("Error: ", error)

