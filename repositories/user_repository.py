from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from typing import Optional, List, Dict, Any
from datetime import datetime,timedelta  

from ..models.user import User, UserRole
from ..core.security import get_password_hash, verify_password

class UserRepository:
    """Repository for User database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ========== CREATE ==========
    def create_user(self, username: str, email: str, password: str, 
                   full_name: str = None, role: UserRole = UserRole.VIEWER) -> User:
        """Create a new user."""
        # Check if username or email exists
        if self.get_user_by_username(username):
            raise ValueError(f"Username '{username}' already exists")
        if self.get_user_by_email(email):
            raise ValueError(f"Email '{email}' already exists")
        
        user = User(
            username=username,
            email=email,
            password_hash=get_password_hash(password),
            full_name=full_name,
            role=role
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    # ========== READ ==========
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return self.db.query(User).filter(User.username == username).first()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.db.query(User).filter(User.email == email).first()
    
    def get_all_users(self, skip: int = 0, limit: int = 100, 
                      active_only: bool = False, 
                      search: str = None) -> List[User]:
        """Get all users with pagination and search."""
        query = self.db.query(User)
        
        if active_only:
            query = query.filter(User.is_active == True)
        
        if search:
            query = query.filter(
                or_(
                    User.username.ilike(f"%{search}%"),
                    User.email.ilike(f"%{search}%"),
                    User.full_name.ilike(f"%{search}%")
                )
            )
        
        return query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    
    def get_users_by_role(self, role: UserRole) -> List[User]:
        """Get users by role."""
        return self.db.query(User).filter(User.role == role).all()
    
    def get_active_users(self) -> List[User]:
        """Get all active users."""
        return self.db.query(User).filter(User.is_active == True).all()
    
    def get_user_count(self, active_only: bool = False) -> int:
        """Get total number of users."""
        query = self.db.query(User)
        if active_only:
            query = query.filter(User.is_active == True)
        return query.count()
    
    # ========== UPDATE ==========
    def update_user(self, user_id: int, update_data: Dict[str, Any]) -> Optional[User]:
        """Update user information."""
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        # Check for unique constraints
        if 'username' in update_data and update_data['username'] != user.username:
            if self.get_user_by_username(update_data['username']):
                raise ValueError(f"Username '{update_data['username']}' already exists")
        
        if 'email' in update_data and update_data['email'] != user.email:
            if self.get_user_by_email(update_data['email']):
                raise ValueError(f"Email '{update_data['email']}' already exists")
        
        for key, value in update_data.items():
            if key == 'password':
                setattr(user, 'password_hash', get_password_hash(value))
            elif hasattr(user, key):
                setattr(user, key, value)
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def update_last_login(self, user_id: int) -> Optional[User]:
        """Update user's last login time."""
        user = self.get_user_by_id(user_id)
        if user:
            user.last_login = datetime.utcnow()
            self.db.commit()
            self.db.refresh(user)
        return user
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> bool:
        """Change user password."""
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        if not verify_password(old_password, user.password_hash):
            return False
        
        user.password_hash = get_password_hash(new_password)
        self.db.commit()
        return True
    
    def toggle_user_active(self, user_id: int) -> Optional[User]:
        """Toggle user active status."""
        user = self.get_user_by_id(user_id)
        if user:
            user.is_active = not user.is_active
            self.db.commit()
            self.db.refresh(user)
        return user
    
    # ========== DELETE ==========
    def delete_user(self, user_id: int) -> bool:
        """Delete a user."""
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        self.db.delete(user)
        self.db.commit()
        return True
    
    # ========== STATISTICS ==========
    def get_user_stats(self) -> Dict[str, Any]:
        """Get user statistics."""
        total = self.db.query(User).count()
        active = self.db.query(User).filter(User.is_active == True).count()
        inactive = total - active
        
        admin_count = self.db.query(User).filter(User.role == UserRole.ADMIN).count()
        operator_count = self.db.query(User).filter(User.role == UserRole.OPERATOR).count()
        viewer_count = self.db.query(User).filter(User.role == UserRole.VIEWER).count()
        
        # Get users created in last 7 days
        week_ago = datetime.utcnow() - timedelta(days=7)
        new_users = self.db.query(User).filter(User.created_at >= week_ago).count()
        
        return {
            'total_users': total,
            'active_users': active,
            'inactive_users': inactive,
            'admin_count': admin_count,
            'operator_count': operator_count,
            'viewer_count': viewer_count,
            'new_users_last_week': new_users
        }
    
    # ========== AUTHENTICATION ==========
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user by username and password."""
        user = self.get_user_by_username(username)
        if not user:
            return None
        if not user.is_active:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user
