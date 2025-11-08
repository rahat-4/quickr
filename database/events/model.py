from sqlalchemy import (
    Column,
    ForeignKey,
    Table,
)
from ..table.fields import String, Text, Integer, Float, Boolean, JSON, Date, DateTime
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy import Enum as SQLAEnum
from sqlalchemy.orm import relationship, foreign
from ..table import Table as BaseTable
from database.appdb.connector import basedb
from database.table import Base
from .choices import (
    ConditionType,
    LogicalOperator,
    StepStatus,
    ResponseType,
    QueryRowsSortType,
)


class Event(Base, BaseTable):
    __tablename__ = "event"
    __database__ = basedb

    name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    id = Column(Integer, primary_key=True, autoincrement=True)

    database_id = Column(
        Integer, ForeignKey("database.id"), nullable=False
    )  # Database ID
    target = Column(String(100), nullable=False)  # Name of the target model
    identifier = Column(String(50), nullable=False)  # Event type, e.g., "after_delete"
    action = Column(
        String(100), nullable=False
    )  # action where the event will be triggered

    database = relationship("Database", backref="events", foreign_keys=[database_id])

    def __repr__(self):
        return f"<EventListener(target={self.target}, identifier={self.identifier}, fn={self.fn})>"
