from pydantic import BaseModel, EmailStr
from typing import List, Optional
from app.schemas.course import CourseResponse

class UserBase(BaseModel):
    email: EmailStr
    is_active: Optional[bool] = True

class UserCreate(UserBase):
    password: str
    name: str
    rol: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    rol: Optional[str] = None

class UserResponse(UserBase):
    id: int
    name: str
    rol: str
    courses: List[CourseResponse] = []

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
