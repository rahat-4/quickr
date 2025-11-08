"""
Title: Update base class
Author: Mainul Islam Rahat
Datetime: 24-09-2024 11:55 am
dependencies: 
"""

from sqlalchemy import *
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Common base for all models
Base = declarative_base()

URL = "sqlite+aiosqlite:///./database/appdb/app.db"

# Async engines
engine = create_async_engine(URL, echo=None)

SessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
