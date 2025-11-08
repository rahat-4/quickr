from sqlalchemy import Column, ForeignKey, Table, UniqueConstraint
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


class GroupLogic(BaseTable):
    __tablename__ = "group_logic"
    __database__ = basedb

    group_id = Column(
        Integer, ForeignKey("group.id", ondelete="CASCADE"), primary_key=True
    )
    logic_id = Column(
        Integer, ForeignKey("logic.id", ondelete="CASCADE"), primary_key=True
    )

    __table_args__ = (UniqueConstraint("group_id", "logic_id", name="_group_logic_uc"),)


class GroupGroup(BaseTable):
    __tablename__ = "group_group"
    __database__ = basedb

    parent_group_id = Column(
        Integer, ForeignKey("group.id", ondelete="CASCADE"), primary_key=True
    )
    child_group_id = Column(
        Integer, ForeignKey("group.id", ondelete="CASCADE"), primary_key=True
    )


class Logic(BaseTable):
    __tablename__ = "logic"
    __database__ = basedb

    name = Column(Text, nullable=False)
    field_id = Column(
        Integer, ForeignKey("field.id", ondelete="CASCADE"), nullable=True
    )
    logical_operator = Column(SQLAEnum(LogicalOperator), nullable=False)
    data = Column(JSON, nullable=True)

    field = relationship("Field", backref="logics")


class Group(BaseTable):
    __tablename__ = "group"
    __database__ = basedb

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    operator = Column(SQLAEnum(ConditionType), nullable=False)

    logic = relationship(
        "Logic",
        secondary=GroupLogic.__table__,
        backref="group_associations",
        # lazy="joined",
        cascade="all, delete",
        passive_deletes=True,
    )

    child_groups = relationship(
        "Group",
        secondary=GroupGroup.__table__,
        primaryjoin=id == foreign(GroupGroup.__table__.c.parent_group_id),
        secondaryjoin=id == foreign(GroupGroup.__table__.c.child_group_id),
        # lazy="joined",
        cascade="all, delete",
        passive_deletes=True,
    )


class QueryBuilder(BaseTable):
    __tablename__ = "query_builder"
    __database__ = basedb

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    steps = relationship(
        "QueryStep",
        back_populates="queryBuilder",
        cascade="all, delete",
    )

    def __str__(self):
        return self.name


class QueryStep(BaseTable):
    __tablename__ = "query_step"
    __database__ = basedb

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True,
    )
    queryBuilder_id = Column(
        Integer, ForeignKey("query_builder.id", ondelete="CASCADE")
    )
    model_id = Column(Integer, ForeignKey("model.id", ondelete="CASCADE"))
    filtering_id = Column(
        Integer, ForeignKey("group.id", ondelete="SET NULL"), nullable=True
    )

    sortColumn = Column(ARRAY(String), nullable=True)
    selectColumn = Column(ARRAY(String), nullable=True)
    excludeColumn = Column(ARRAY(String), nullable=True)
    excludeRows = Column(JSON, nullable=True)
    select_related = Column(ARRAY(String), nullable=True)
    sortOrder = Column(SQLAEnum(QueryRowsSortType), nullable=True, default=None)
    limit = Column(Integer, nullable=True)

    step_order = Column(Integer, nullable=False)
    responseType = Column(SQLAEnum(ResponseType), default=ResponseType.EXISTS)
    responseData = Column(JSON, nullable=True)

    status = Column(SQLAEnum(StepStatus), default=StepStatus.PENDING)

    queryBuilder = relationship("QueryBuilder", back_populates="steps")
    filtering = relationship("Group", backref="queryset_group")
    model = relationship("Model", backref="query_step_models")

    def __str__(self):
        return f"Step {self.step_order} for {self.queryBuilder.name}"
