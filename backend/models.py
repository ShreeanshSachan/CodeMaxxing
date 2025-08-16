# backend/models.py
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Union, Any
from datetime import datetime

'''
                                Authentication Module
'''

# Model for the data a user sends to the signup endpoint
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    idToken: str

# Model representing a user document in Firestore
class UserInDB(BaseModel):
    username: str
    email: EmailStr
    role: str = "student"
    created_at: datetime
    submissions: Optional[List[str]] = []
    solved_problems: List[str]
    attempted_problems: List[str]

'''
                                    Problems Module
'''
class Example(BaseModel):
    input: Union[str, dict, list,Any]
    output: Union[str, dict, list,Any]
    explanation: Optional[str] = None

# The main problem model
class Problem(BaseModel):
    id: str
    title: str
    difficulty: str
    description: str
    examples: List[Example]
    constraints: List[str]
    topics: List[str]
    hints: List[str]