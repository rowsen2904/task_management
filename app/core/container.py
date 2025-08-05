from dependency_injector import containers, providers

from app.application.services.auth_service import AuthService
from app.application.services.task_service import TaskService
from app.application.use_cases.auth import AuthUseCases
from app.application.use_cases.tasks import TaskUseCases
from app.core.config import settings
from app.infrastructure.database.connection import get_async_session
from app.infrastructure.repositories.task_repository import TaskRepository
from app.infrastructure.repositories.user_repository import UserRepository
from app.infrastructure.security.password_hasher import PasswordHasher
from app.infrastructure.security.token_manager import TokenManager


class Container(containers.DeclarativeContainer):
    """Dependency injection container."""
    
    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.presentation.api.auth",
            "app.presentation.api.tasks"
        ]
    )
    
    # Configuration
    config = providers.Object(settings)
    
    # Database
    database_session = providers.Resource(get_async_session)
    
    # Security
    password_hasher = providers.Singleton(PasswordHasher)
    token_manager = providers.Singleton(
        TokenManager,
        secret_key=config.provided.jwt_secret_key,
        algorithm=config.provided.jwt_algorithm,
        access_token_expire_minutes=config.provided.jwt_access_token_expire_minutes,
        refresh_token_expire_days=config.provided.jwt_refresh_token_expire_days
    )
    
    # Repositories
    user_repository = providers.Factory(
        UserRepository,
        session=database_session
    )
    
    task_repository = providers.Factory(
        TaskRepository,
        session=database_session
    )
    
    # Services
    auth_service = providers.Factory(
        AuthService,
        user_repository=user_repository,
        password_hasher=password_hasher,
        token_manager=token_manager
    )
    
    task_service = providers.Factory(
        TaskService,
        task_repository=task_repository
    )
    
    # Use Cases
    auth_use_cases = providers.Factory(
        AuthUseCases,
        auth_service=auth_service,
        user_repository=user_repository
    )
    
    task_use_cases = providers.Factory(
        TaskUseCases,
        task_service=task_service,
        task_repository=task_repository
    )