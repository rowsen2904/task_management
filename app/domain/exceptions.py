class DomainException(Exception):
    """Base domain exception."""
    pass


class UserNotFoundException(DomainException):
    """Raised when user is not found."""
    pass


class UserAlreadyExistsException(DomainException):
    """Raised when user already exists."""
    pass


class InvalidCredentialsException(DomainException):
    """Raised when credentials are invalid."""
    pass


class TaskNotFoundException(DomainException):
    """Raised when task is not found."""
    pass


class UnauthorizedTaskAccessException(DomainException):
    """Raised when user tries to access task they don't own."""
    pass


class InvalidTaskDataException(DomainException):
    """Raised when task data is invalid."""
    pass
