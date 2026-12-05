
import pytest

from sqlalchemy import select

from fastapi_zero.models import User


@pytest.mark.asyncio
async def test_create_user(session, mock_db_time):
   async with mock_db_time(model=User) as time:
        user = User(username='test', email='test@test', password='secret')

        session.add(user)
        await session.commit()

   user = await session.scalar(select(User).where(User.username == 'test'))

   assert result is not None
   assert result.id == 1
   assert result.username == 'test'
   assert result.email == 'test@test'
   assert result.password == 'secret'