from datetime import datetime, timedelta
from typing import Any, Dict
from uuid import UUID

from jose import JWTError, jwt

from app.domain.exceptions import InvalidCredentialsException


class TokenManager:
    """JWT token manager."""
    
    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
        refresh_token_expire_days: int = 7
    ):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
        self.refresh_token_expire_days = refresh_token_expire_days
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """Create access token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({
            "exp": expire,
            "type": "access"
        })
        
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
    
    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """Create refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        
        to_encode.update({
            "exp": expire,
            "type": "refresh"
        })
        
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
    
    def decode_token(self, token: str, token_type: str = "access") -> Dict[str, Any]:
        """Decode and validate token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Verify token type
            if payload.get("type") != token_type:
                raise InvalidCredentialsException("Invalid token type")
            
            return payload
        
        except JWTError:
            raise InvalidCredentialsException("Could not validate credentials")
    
    def extract_user_id_from_token(self, token: str) -> UUID:
        """Extract user ID from token."""
        payload = self.decode_token(token)
        user_id = payload.get("user_id")
        
        if user_id is None:
            raise InvalidCredentialsException("Token does not contain user ID")
        
        try:
            return UUID(user_id)
        except ValueError:
            raise InvalidCredentialsException("Invalid user ID format in token")
    
    def extract_email_from_token(self, token: str) -> str:
        """Extract email from token."""
        payload = self.decode_token(token)
        email = payload.get("email")
        
        if email is None:
            raise InvalidCredentialsException("Token does not contain email")
        
        return email
    
    def is_token_expired(self, token: str) -> bool:
        """Check if token is expired."""
        try:
            self.decode_token(token)
            return False
        except InvalidCredentialsException:
            return True