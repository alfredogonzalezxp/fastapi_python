from sqlalchemy.orm import Session
from app.repositories import user_repo
from app.schemas.user import UserCreate, UserUpdate

def create_user(db: Session, user: UserCreate):
    # Check if user exists
    db_user = user_repo.get_user_by_email(db, email=user.email)
    if db_user:
        raise ValueError("Email already registered")
    return user_repo.create_user(db=db, user=user)

def update_user(db: Session, user_id: int, user_update: UserUpdate):
    db_user = user_repo.update_user(db=db, user_id=user_id, user_update=user_update)
    if not db_user:
        raise ValueError("User not found")
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = user_repo.delete_user(db=db, user_id=user_id)
    if not db_user:
        raise ValueError("User not found")
    return db_user
