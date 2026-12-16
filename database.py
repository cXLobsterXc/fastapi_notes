import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Берем URL из переменной окружения. Если её нет (локальный запуск) — используем localhost.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:123098@localhost:5432/notes_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)