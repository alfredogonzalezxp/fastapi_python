from sqlalchemy.orm import Session

from app.core import config
from app.api import deps
from app.repositories import user_repo
from app.schemas.user import UserCreate

def init_db(db: Session) -> None:
    # Check if the user already exists
    user = user_repo.get_user_by_email(db, email="firstuser@example.com")
    if not user:
        user_in = UserCreate(
            email="firstuser@example.com",
            password="firstuser123", # Ideally this should be from env or safer
            name="First User",
            rol="admin"
        )
        user = user_repo.create_user(db, user=user_in)
        print(f"User created: {user.email}")
    else:
        print(f"User already exists: {user.email}")
