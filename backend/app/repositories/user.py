from sqlalchemy.orm import Session
from app.models.user import User
from app.models.profile import Profile
from app.core.security import get_password_hash, verify_password
from typing import Optional
import uuid


class UserRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, email: str, phone: str, password: str, full_name: str) -> User:
        user_id = str(uuid.uuid4())
        hashed_password = get_password_hash(password)
        
        user = User(
            id=user_id,
            email=email,
            phone=phone,
            hashed_password=hashed_password,
            full_name=full_name
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        # Create profile
        profile = Profile(
            id=str(uuid.uuid4()),
            user_id=user_id
        )
        self.db.add(profile)
        self.db.commit()
        
        return user
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()
    
    def get_user_by_phone(self, phone: str) -> Optional[User]:
        return self.db.query(User).filter(User.phone == phone).first()
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        user = self.get_user_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    def update_user(self, user: User) -> User:
        self.db.commit()
        self.db.refresh(user)
        return user
