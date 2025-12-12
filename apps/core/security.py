from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt, JWTError
from django.conf import settings
from typing import Dict, Optional

# Password hasher configuration
pwd_context = CryptContext(
    schemes=["bcrypt"],  # Use bcrypt algorithm
    deprecated="auto"
)

class SecurityService:
    """
    Handles all security operations: passwords and JWT tokens
    
    Simple explanation: This is like a security guard who:
    - Checks if passwords match (verify_password)
    - Locks passwords safely (get_password_hash)
    - Issues access cards (create_access_token)
    - Validates access cards (decode_access_token)
    """
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """
        Hash a password for secure storage
        
        Example: "MyPassword123" → "$2b$12$randomhashstring..."
        Why? So if database is hacked, passwords are unreadable
        """
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Check if password matches the stored hash
        
        Example: Check if "MyPassword123" matches stored hash
        Returns True if match, False if not
        """
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(data: Dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create JWT token (like an access card with expiry)
        
        What goes in the token:
        - User's email
        - Organization ID
        - Expiry time
        
        Example output: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
        """
        to_encode = data.copy()
        
        # Set expiry time
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.JWT_EXPIRY_MINUTES
            )
        
        to_encode.update({"exp": expire})
        
        # Encode the token
        encoded_jwt = jwt.encode(
            to_encode,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        
        return encoded_jwt
    
    @staticmethod
    def decode_access_token(token: str) -> Optional[Dict]:
        """
        Decode and validate JWT token
        
        Returns the data if valid, None if invalid/expired
        """
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            return payload
        except JWTError:
            return None