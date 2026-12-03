from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_auth_service, get_current_user
from app.services.auth import AuthService, EmailAlreadyExistsError, InvalidCredentialsError
from app.schemas.users import TokenSchema, UserCreateSchema, UserLoginSchema, UserSchema
from app.models.user import UserORM


router = APIRouter(prefix='/auth', tags=['auth'])


@router.post('/register', status_code=status.HTTP_201_CREATED, response_model=TokenSchema)
async def user_register(payload: UserCreateSchema, auth_service: AuthService = Depends(get_auth_service)):
    try:
        return await auth_service.register(payload)
    except EmailAlreadyExistsError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Эта почта уже занята.')


@router.post('/login', status_code=status.HTTP_200_OK, response_model=TokenSchema)
async def user_login(payload: UserLoginSchema, auth_service: AuthService = Depends(get_auth_service)):
    try:
        return await auth_service.login(payload)
    except InvalidCredentialsError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Неверная почта или пароль')


@router.get("/me", response_model=UserSchema)
async def get_me(current_user: UserORM = Depends(get_current_user)) -> UserORM:
    return current_user
