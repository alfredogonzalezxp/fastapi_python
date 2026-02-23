from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, user: UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = User(email=user.email, password=hashed_password, name=user.name, rol=user.rol)
    db.add(db_user)  
    # db.commit(): "Save to Disk"
    # This officially writes the changes to the database. Without this,
    # the new user would be lost when the request ends.
    db.commit()
    db.refresh(db_user)
    return db_user
"""
db.query(User):
"Select * from users..."
This tells SQLAlchemy to start building a SELECT statement 
targeting the table associated with the User model.

This adds an offset clause. It tells the database to skip 
the first skip number of rows (e.g., if skip is 10, it 
ignores the first 10 rows).
    
.offset(skip):
"...OFFSET :skip"
This adds an offset clause. It tells the database to skip 
the first skip number of rows (e.g., if skip is 10, it 
ignores the first 10 rows). This corresponds to the skip 
parameter you passed from the API endpoint.

.limit(limit):
"...LIMIT :limit"
This adds a limit clause. It tells the database to stop 
fetching after limit number of rows (e.g., if limit is 100, 
it returns a maximum of 100 rows).

.all():
Execute and Fetch
This is the command that actually sends the generated SQL 
to the database, executes it, retreives all the matching 
rows, and converts them into a list of Python User objects.

In SQL terms, this line generates and executes a query that 
looks something like this:

sql
SELECT * FROM users OFFSET 0 LIMIT 100;
"""
def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).offset(skip).limit(limit).all()

def update_user(db: Session, user_id: int, user_update: UserUpdate):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return None
    # model_dump(exclude_unset=True) only returns fields the client actually sent,
    # so fields not included in the request body won't be overwritten.
    update_data = user_update.model_dump(exclude_unset=True)
    # If the password is being updated, hash it before saving
    if "password" in update_data:
        update_data["password"] = get_password_hash(update_data["password"])
    for field, value in update_data.items():
        setattr(db_user, field, value)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return None
    db.delete(db_user)
    db.commit()
    return db_user
