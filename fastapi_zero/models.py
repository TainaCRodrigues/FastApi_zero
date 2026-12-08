from enum import Enum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class TodoState(str, Enum):
    draft = 'draft'
    todo = 'todo'
    doing = 'doing'
    done = 'done'
    trash = 'trash'


class User(Base):
    __tablename__ = 'users'

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    ativo = Column(Boolean, default=True)

    created_at = Column(
        DateTime,
        default=func.now(),
    )
    update = Column(
        DateTime,
        default=func.now(),
    )

    todos = relationship(
        'todos',
        back_populates='user',
        cascade='all,delete-orphan',
        lazy='selectin',
    )


class Todo(Base):
    __tablename__ = 'todos'

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    title = Column(String, nullable=False)
    description = Column(String, nullable=False)

    state = Column(
        SQLAlchemyEnum(TodoState),
        default=TodoState.draft,
        nullable=False,
    )

    user_id = Column(
        Integer,
        ForeignKey('users.id'),
        nullable=False,
    )

    user = relationship(
        'User',
        back_populates='todos',
    )
