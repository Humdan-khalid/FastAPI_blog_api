from sqlmodel import SQLModel , Field
from typing import Optional
from pydantic import EmailStr
from pydantic import BaseModel
from passlib.context import CryptContext    
from datetime import datetime


pwd_context = CryptContext(
    schemes = ["bcrypt"],
    deprecated = "auto",
    bcrypt__rounds = 12
)

def hash_password(password: str)->str:
    if password is None:
        raise ValueError("Password cannot be None!")
    return pwd_context.hash(str(password))

def verify_password(plain_password: str , hashed_password: str)->bool:
    try:
        return pwd_context.verify(plain_password , hashed_password)
    except ValueError:
        return False


class Users(SQLModel , table = True):
    id: Optional[int] = Field(default = None , primary_key = True)
    name: str = Field(nullable = False)
    father_name: str = Field(nullable = False)
    age: int
    email: EmailStr = Field(nullable = False , unique = True , index = True)
    password: str = Field(nullable = False)

class Signup(SQLModel):
    name: str 
    father_name: str 
    age: int
    email: EmailStr 
    password: str

class Login(SQLModel):
    email: EmailStr = Field(nullable = False)
    password: str = Field(nullable = False)


class Posts(SQLModel , table = True):
    id: Optional[int] = Field(default = None , primary_key = True)
    name : str = Field(nullable=False)
    title: str = Field(nullable = False)
    content: str = Field(nullable = True)
    created_at: datetime = Field(default_factory = datetime.now)
    updated_at: datetime = Field(default_factory = datetime.now)
    user_id: int = Field(foreign_key="users.id")

class Blog(SQLModel):
    title: str = Field(nullable = False)
    content: str = Field(nullable = True)

class UpdatePost(SQLModel):
    title: Optional[str] = Field(default = None)
    content: Optional[str] = Field(default = None)

class Comments(SQLModel , table = True):
    id: Optional[int] = Field(default = None , primary_key = True)
    name: str = Field(nullable = False)
    comment: str = Field(nullable = False)
    user_id: int = Field(foreign_key="users.id")
    post_id: int = Field(foreign_key="posts.id")

class CommentsCreate(SQLModel):
    post_id: int
    comment: str