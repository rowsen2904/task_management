from fastapi import APIRouter, Depends, HTTPException, status
from dependency_injector.wiring import Provide, inject

from app.application.use_cases.auth import AuthUseCases, LoginRequest, RefreshTokenRequest, RegisterUserRequest
from app.core.container import Container
from app.domain.entities.user import User
from app.domain.exceptions import InvalidCredentialsException, UserAlreadyExistsException
from app.presentation.dependencies import get_current_user
from app.presentation.schemas.auth import (
    AccessTokenResponseSchema,
    TokenRefreshSchema,
    TokenResponseSchema,
    UserCreateSchema,
    UserLoginSchema,
    UserResponseSchema,
)

auth_router = APIRouter(prefix="/auth", tags=["Authentication"])


@auth_router.post("/register", response_model=TokenResponseSchema, status_code=status.HTTP_201_CREATED)
@inject
async def register(
    user_data: UserCreateSchema,
    auth_use_cases: AuthUseCases = Depends(Provide[Container.auth_use_cases])
):
    try:
        request = RegisterUserRequest(email=user_data.email, password=user_data.password)
        user, tokens = await auth_use_cases.register_user(request)
        
        access_token, refresh_token = tokens
        
        return TokenResponseSchema(
            access_token=access_token,
            refresh_token=refresh_token
        )
    
    except UserAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


@auth_router.post("/login", response_model=TokenResponseSchema)
@inject
async def login(
    credentials: UserLoginSchema,
    auth_use_cases: AuthUseCases = Depends(Provide[Container.auth_use_cases])
):
    try:
        request = LoginRequest(email=credentials.email, password=credentials.password)
        user, tokens = await auth_use_cases.login_user(request)
        
        access_token, refresh_token = tokens
        
        return TokenResponseSchema(
            access_token=access_token,
            refresh_token=refresh_token
        )
    
    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@auth_router.post("/refresh", response_model=AccessTokenResponseSchema)
@inject
async def refresh_token(
    refresh_data: TokenRefreshSchema,
    auth_use_cases: AuthUseCases = Depends(Provide[Container.auth_use_cases])
):
    try:
        request = RefreshTokenRequest(refresh_token=refresh_data.refresh_token)
        access_token = await auth_use_cases.refresh_token(request)
        
        return AccessTokenResponseSchema(access_token=access_token)
    
    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@auth_router.get("/me", response_model=UserResponseSchema)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    return UserResponseSchema(
        id=current_user.id,
        email=current_user.email,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )