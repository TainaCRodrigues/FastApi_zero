from dataclasses import asdict

import pytest
from sqlalchemy import select

from fastapi_zero.models import Todo, TodoState, User


@pytest.mark.asyncio
async def test_create_user(session, mock_db_time):
    with mock_db_time(model=User):
        user = User(username='test', email='test@test', password='secret')

        session.add(user)
        await session.commit()

    user = await session.scalar(select(User).where(User.username == 'test'))

    assert user is not None
    assert user.id == 1
    assert user.username == 'test'
    assert user.email == 'test@test'
    assert user.password == 'secret'


@pytest.mark.asyncio
async def test_create_todo(session, user):
    todo = Todo(
        title='Test Todo',
        description='Test Desc',
        state=TodoState.draft,
        user_id=user.id,
    )

    session.add(todo)
    await session.commit()

    todo = await session.scalar(select(Todo))

    assert asdict(todo) == {
        'description': 'Test Desc',
        'id': 1,
        'state': 'draft',
        'title': 'Test Todo',
        'user_id': 1,
    }


@pytest.mark.asyncio
async def test_user_todo_relationship(session, user: User):
    todo = Todo(
        title='Test Todo',
        description='Test Desc',
        state='draft',
        user_id=user.id,
    )

    session.add(todo)
    await session.commit()
    await session.refresh(user)

    user = await session.scalar(select(User).where(User.id == user.id))

    assert user.todos == [todo]
