from datetime import datetime, timedelta
from typing import Optional
import jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.config import settings
from app.models.user import User, UserRole
from app.models.organization import Organization, PlanType
from app.schemas.auth import UserCreate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        return pwd_context.hash(password)
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        user = await self.get_user_by_email(email)
        if not user:
            return None
        if not self.verify_password(password, user.password_hash):
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        await self.db.commit()
        
        return user
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm="HS256")
        return encoded_jwt
    
    async def create_user(self, user_data: UserCreate) -> User:
        # Check if organization exists, if not create one
        org_name = user_data.organization_name or f"{user_data.name}'s Organization"
        
        # Create organization
        organization = Organization(
            name=org_name,
            plan=PlanType.FREE
        )
        self.db.add(organization)
        await self.db.flush()  # Get the organization ID
        
        # Create user
        hashed_password = self.get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            name=user_data.name,
            password_hash=hashed_password,
            organization_id=organization.id,
            role=UserRole.ADMIN  # First user is admin
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def send_password_reset_email(self, user: User):
        # TODO: Implement email sending
        # Generate reset token
        reset_token = self.create_access_token(
            data={"sub": user.email, "type": "password_reset"},
            expires_delta=timedelta(hours=1)
        )
        
        user.password_reset_token = reset_token
        user.password_reset_expires = datetime.utcnow() + timedelta(hours=1)
        await self.db.commit()
        
        # TODO: Send email with reset token
        pass
    
    async def reset_password(self, token: str, new_password: str) -> bool:
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
            email: str = payload.get("sub")
            token_type: str = payload.get("type")
            
            if email is None or token_type != "password_reset":
                return False
            
            user = await self.get_user_by_email(email)
            if not user or user.password_reset_token != token:
                return False
            
            if user.password_reset_expires < datetime.utcnow():
                return False
            
            # Update password
            user.password_hash = self.get_password_hash(new_password)
            user.password_reset_token = None
            user.password_reset_expires = None
            await self.db.commit()
            
            return True
            
        except jwt.PyJWTError:
            return False
