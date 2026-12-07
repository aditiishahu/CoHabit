from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
  __tablename__ = "users"

  id = Column(Integer, primary_key=True, index=True)
  name = Column(String(100), nullable=False)
  email = Column(String(120), unique=True, index=True, nullable=False)
  password_hash = Column(String(255), nullable=False)
  role = Column(String(20), default="seeker")
  gender = Column(String(20), nullable=False)
  phone = Column(String(20), nullable=True)
  occupation_or_college = Column(String(150), nullable=True)
  bio = Column(Text, nullable=True)
  is_verified = Column(Boolean, default=False)
  verification_badge = Column(String(50), nullable=True)
  created_at = Column(DateTime, default=datetime.utcnow)

  preferences = relationship(
      "LifestylePreference", back_populates="user", uselist=False
  )
  listings = relationship("PGListing", back_populates="owner")


class LifestylePreference(Base):
  __tablename__ = "lifestyle_preferences"

  id = Column(Integer, primary_key=True, index=True)
  user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
  preferred_roommate_gender = Column(String(20), default="same_gender")
  sleep_schedule = Column(String(20), nullable=False)
  diet = Column(String(20), nullable=False)
  cleanliness_level = Column(Integer, default=3)
  smoking = Column(String(20), default="no")
  guests_allowed = Column(String(20), default="weekends")
  budget_min = Column(Integer, nullable=False)
  budget_max = Column(Integer, nullable=False)
  preferred_locality = Column(String(100), index=True, nullable=False)

  user = relationship("User", back_populates="preferences")


class PGListing(Base):
  __tablename__ = "pg_listings"

  id = Column(Integer, primary_key=True, index=True)
  owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
  title = Column(String(150), nullable=False)
  description = Column(Text, nullable=True)
  locality = Column(String(100), index=True, nullable=False)
  pg_type = Column(String(20), nullable=False)
  rent = Column(Integer, nullable=False)
  wifi_cost = Column(Integer, default=0)
  maid_cook_cost = Column(Integer, default=0)
  amenities = Column(String(255), nullable=True)
  available_beds = Column(Integer, default=1)
  is_approved = Column(Boolean, default=True)
  created_at = Column(DateTime, default=datetime.utcnow)

  owner = relationship("User", back_populates="listings")


class MatchRequest(Base):
  __tablename__ = "match_requests"
  __table_args__ = (
      UniqueConstraint("sender_id", "receiver_id", name="unique_match_pair"),
  )

  id = Column(Integer, primary_key=True, index=True)
  sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
  receiver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
  compatibility_score = Column(Float, nullable=False)
  status = Column(String(20), default="pending")
  created_at = Column(DateTime, default=datetime.utcnow)


class Message(Base):
  __tablename__ = "messages"

  id = Column(Integer, primary_key=True, index=True)
  match_id = Column(Integer, ForeignKey("match_requests.id"), nullable=False)
  sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
  content = Column(Text, nullable=False)
  sent_at = Column(DateTime, default=datetime.utcnow)


class VerificationRequest(Base):
  __tablename__ = "verification_requests"

  id = Column(Integer, primary_key=True, index=True)
  user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
  doc_type = Column(String(50), nullable=False)
  file_path = Column(String(255), nullable=True)
  extracted_name = Column(String(100), nullable=True)
  extracted_org = Column(String(150), nullable=True)
  status = Column(String(20), default="pending")
  reviewed_at = Column(DateTime, nullable=True)