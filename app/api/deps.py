"""
Dependencies module.

This file defines reusable dependencies that can be injected into API path operations.
Its primary responsibilities include:
1.  **Authentication**: Defining the OAuth2 scheme (`oauth2_scheme`).
2.  **Security**: Verifying JWT tokens and retrieving the current active user (`get_current_user`).
3.  **Database**: Managing database sessions (via `get_db`).
"""
from typing import Generator, Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core import config, security
from app.repositories.user_repo import get_user_by_email
from app.schemas.user import TokenData

# OAuth2PasswordBearer is a class that defines the flow for retrieving the token.
# "tokenUrl" tells the frontend (and Swagger UI) which endpoint to call to get the token (login).
# When used as a dependency, it extracts the Bearer token from the Authorization header.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/users/login")

# verify_token / get_current_user
# This function is the "Security Guard" of your API.
# It is used as a dependency in other endpoints (like /me) to ensure the user is logged in.
#
# Arguments:
# 1. token: Annotated[str, Depends(oauth2_scheme)]
#    - This tells FastAPI: "Go find the 'Authorization' header in the request."
#    - "Extract the string value (the token) from it."
#    - "Pass that string here as the 'token' argument."
#
# 2. db: Session = Depends(get_db)
#    - This gets a database session so we can query the database to find the user.
"""
this function is the "Security Guard" of your API.
It is used as a dependency in other endpoints (like /me) to ensure the user is logged in.
Its uses in some endpoint to check if the user is logged in.

For example.
No guard is needed in Login, signup, health_check.

and protected endpoints need the guard. is /me,
and in cpurses in create_course and read_courses. Is necesary.
(see the comments in courses.py).

"""
def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, config.settings.SECRET_KEY, algorithms=[config.settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception
    user = get_user_by_email(db, email=token_data.email)
    if user is None:
        raise credentials_exception
    return user
