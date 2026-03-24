from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User
from passlib.context import CryptContext
from jose import jwt
import os
import hashlib

router = APIRouter()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = "carbon_secret_key_2024"
ALGORITHM = "HS256"

class RegisterData(BaseModel):
    name: str
    email: str
    password: str

class LoginData(BaseModel):
    email: str
    password: str

def hash_password(password: str):
    # If password is longer than 72 bytes, hash it first (bcrypt limit)
    if len(password.encode('utf-8')) > 72:
        password = hashlib.sha256(password.encode('utf-8')).hexdigest()
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str):
    # Handle case where password was pre-hashed
    if len(plain.encode('utf-8')) > 72:
        plain = hashlib.sha256(plain.encode('utf-8')).hexdigest()
    return pwd_context.verify(plain, hashed)

def create_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/register")
def register(data: RegisterData, db: Session = Depends(get_db)):
    # Check if email already exists
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    new_user = User(
        name=data.name,
        email=data.email,
        password=hash_password(data.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    token = create_token({"id": new_user.id, "email": new_user.email})
    return {
        "success": True,
        "name": new_user.name,
        "email": new_user.email,
        "token": token
    }

@router.post("/login")
def login(data: LoginData, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_token({"id": user.id, "email": user.email})
    return {
        "success": True,
        "name": user.name,
        "email": user.email,
        "token": token  # ← make sure this is here
    }