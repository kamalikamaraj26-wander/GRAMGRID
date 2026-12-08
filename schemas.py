from pydantic import BaseModel, EmailStr, Field
from typing import Literal
class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    role: Literal["VILLAGER", "WORKER"] = "VILLAGER"
class LoginIn(BaseModel):
    email: EmailStr
    password: str
class ComplaintIn(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=5, max_length=4000)
    category: Literal["GARBAGE","DRAINAGE","WATER","ROADS","STREETLIGHTS","SANITATION","PUBLIC_ASSETS","ENVIRONMENT"]
    location_text: str = Field(min_length=2, max_length=255)
class AssignIn(BaseModel):
    worker_id: int
    priority: Literal["LOW","NORMAL","HIGH","URGENT"] = "NORMAL"
class WorkUpdateIn(BaseModel):
    status: Literal["ACCEPTED","IN_PROGRESS","SUBMITTED_FOR_REVIEW","REWORK_REQUIRED"]
    note: str = Field(default="", max_length=2000)
class AssetIn(BaseModel):
    asset_code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=140)
    category: str = Field(min_length=2, max_length=40)
    location_text: str = Field(min_length=2, max_length=255)
