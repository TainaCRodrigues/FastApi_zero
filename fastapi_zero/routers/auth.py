from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from fastapi_zero.database import get_session
from fastapi_zero.models import User
from fastapi_zero.security import (
    create_access_token,
    verify_password,
)

app = APIRouter(prefix='/auth', tags=['auth'])
Session = Annotated[AsyncSession,Depends(get_session)]
Oauth2Form = Annotated[OAuth2PasswordRequestForm,Depends()]


@app.post('/token')
async def login_for_acess_token(
    form_data: Oauth2Form,
    session: Session,
):
    user = await session.scalar(select(User).where(User.email == form_data.username))
    if not user:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or password',
        )
    if not verify_password(form_data.password, user.passwrod):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or password',
        )
    acess_token = create_access_token({'sub': user.email})
    return {'acess_token': acess_token, 'token_type': 'Bearer'}
