from typing import Optional
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from . import auth, models
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="CoHabit - PG Roommate Finder API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class UserRegister(BaseModel):
  name: str
  email: EmailStr
  password: str
  role: str = "seeker"
  gender: str
  phone: Optional[str] = None
  occupation_or_college: Optional[str] = None


class UserLogin(BaseModel):
  email: EmailStr
  password: str


@app.get("/api/health")
def health_check():
  return {"status": "connected", "database": "pg_finder_db ready"}


@app.post("/api/auth/register")
def register(user_data: UserRegister, db: Session = Depends(get_db)):
  existing = (
      db.query(models.User).filter(models.User.email == user_data.email).first()
  )
  if existing:
    raise HTTPException(status_code=400, detail="Email already registered")

  new_user = models.User(
      name=user_data.name,
      email=user_data.email,
      password_hash=auth.hash_password(user_data.password),
      role=user_data.role,
      gender=user_data.gender,
      phone=user_data.phone,
      occupation_or_college=user_data.occupation_or_college,
  )
  db.add(new_user)
  db.commit()
  db.refresh(new_user)

  token = auth.create_access_token(
      {"user_id": new_user.id, "role": new_user.role}
  )
  return {
      "access_token": token,
      "token_type": "bearer",
      "user": {
          "id": new_user.id,
          "name": new_user.name,
          "role": new_user.role,
          "gender": new_user.gender,
      },
  }


@app.post("/api/auth/login")
def login(credentials: UserLogin, db: Session = Depends(get_db)):
  user = (
      db.query(models.User)
      .filter(models.User.email == credentials.email)
      .first()
  )
  if not user or not auth.verify_password(
      credentials.password, user.password_hash
  ):
    raise HTTPException(status_code=401, detail="Invalid email or password")

  token = auth.create_access_token({"user_id": user.id, "role": user.role})
  return {
      "access_token": token,
      "token_type": "bearer",
      "user": {
          "id": user.id,
          "name": user.name,
          "role": user.role,
          "gender": user.gender,
      },
  }