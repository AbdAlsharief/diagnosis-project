"""Database models for patients and visits."""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base


class Patient(Base):
    """Patient model storing comprehensive medical profile."""
    
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=True)
    password = Column(String(255), nullable=True)
    age = Column(Integer)
    gender = Column(String(50))
    blood_type = Column(String(10))
    allergies = Column(Text)
    chronic_conditions = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationship to visits
    visits = relationship("Visit", back_populates="patient", cascade="all, delete-orphan")
    
    # Index on created_at for efficient queries
    __table_args__ = (
        Index('idx_created_at', 'created_at'),
    )


class Visit(Base):
    """Visit model storing diagnosis sessions and results."""
    
    __tablename__ = "visits"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    symptoms = Column(Text, nullable=False)
    raw_assessment = Column(LONGTEXT)
    possible_conditions = Column(Text)  # JSON string
    red_flags = Column(Text)  # JSON string
    recommendation = Column(Text)
    urgency = Column(String(50))
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationship to patient
    patient = relationship("Patient", back_populates="visits")
    
    # Indexes for efficient queries
    __table_args__ = (
        Index('idx_patient_id', 'patient_id'),
        Index('idx_visit_created_at', 'created_at'),
    )
