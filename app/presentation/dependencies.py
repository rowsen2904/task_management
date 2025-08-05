from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dependency_injector.wiring import Provide, inject

from app.application.use_cases.auth import AuthUseCases
from app.core.container import Container
from app.domain.entities.user import User
from app.domain.exceptions import InvalidCredentialsException

security = HTTPBearer()


@inject
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_use_cases: AuthUseCases = Depends(Provide[Container.auth_use_cases])
) -> User:
    """Get current authenticated user."""
    try:
        user = await auth_use_cases.get_current_user(credentials.credentials)
        return user
    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
