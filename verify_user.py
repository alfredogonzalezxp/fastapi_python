from app.db.session import SessionLocal
from app.repositories import user_repo
from app.models.course import Course

db = SessionLocal()
user = user_repo.get_user_by_email(db, "firstuser@example.com")
if user:
    print(f"User found: ID={user.id}, Name={user.name}, Role={user.rol}, Email={user.email}")
else:
    print("User not found")
