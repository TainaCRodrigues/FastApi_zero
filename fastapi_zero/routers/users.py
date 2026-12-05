from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException,Query
from typing import Annotated
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from fastapi_zero.database import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_zero.models import User
from fastapi_zero.schemas import (
    FilterPage,
    Message,
    UserList,
    UserPublic,
    UserSchemas,
)
from fastapi_zero.security import (
    get_current_user,
    get_password_hash,
)

app = APIRouter(prefix='/users', tags=['users'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User,Depends(get_current_user)]


@app.post('/', status_code=201, response_model=UserPublic)
async def create_users(user: UserSchemas,session: Session):
    db_user = await session.scalar(
        select(User).where(
            (User.username == user.username) | (User.email == user.email)
        )
    )

    if db_user:
        if db_user.username == user.username:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail='Username already exists',
            )
        elif db_user.email == user.email:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail='Email already exists',
            )

    db_user = User(
        username=user.username,
        email=user.email,
        password=get_password_hash(user.password),
    )

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)

    return db_user


@app.get('/', response_model=UserList)
async def read_users(
    session: Session,
    current_user: CurrentUser, 
    filter_users : Annotated[FilterPage,Query()]
):
    query = await session.scalars(
        select(User).limit(filter_users.limit).offset(filter_users.offset)
        )
    user = query.all()

    return {'users': user}


@app.put('/{user_id}', response_model=UserPublic)
async def update_user(
     user_id: int,
     user: UserSchemas,
     session: Session,
     current_user: CurrentUser
    ):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Not enough permissions'
        )
    try:
        current_user.email = user.email
        current_user.username = user.username
        current_user.password = get_password_hash(user.password)

        session.add(current_user)
        await session.commit()
        await session.refresh(current_user)

        return current_user
    except IntegrityError:
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail='Username or Email already exits'
        )


@app.delete('/{user_id}', response_model=Message)
async def delete_user(
    user_id: int,
    session:Session,
    current_user: CurrentUser
    ):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Not enough permissions'
        )
    await session.delete(current_user)
    await session.commit()
    return {'message': 'User deleted'}
