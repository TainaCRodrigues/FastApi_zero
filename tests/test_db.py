import pytest
from sqlalchemy import select

from fastapi_zero.models import User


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
