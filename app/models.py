from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class DoctorProfile(Base):
    __tablename__ = "doctor_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String, default="doctor")
    full_name = Column(String(200), default="Administrator")
    specialty = Column(String(200), default="Medicina General")
    license_number = Column(String(100), default="12345/MX")
    phone = Column(String(50), default="(55) 1234-5678")
    clinic_address = Column(Text, default="Ciudad de México, CDMX")
    logo_url = Column(Text, nullable=True) 
    signature_url = Column(Text, nullable=True) 
    reminder_template = Column(Text, default="Hola {paciente}, le recordamos su cita.")
    templates = relationship("Template", back_populates="doctor")
    patients = relationship("Patient", back_populates="doctor")
    appointments = relationship("Appointment", back_populates="doctor")
    consultations = relationship("Consultation", back_populates="doctor")

class Template(Base):
    __tablename__ = "templates"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id"))
    name = Column(String(200))
    content_payload = Column(Text)
    doctor = relationship("DoctorProfile", back_populates="templates")

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id"))
    name = Column(String(200))
    age = Column(Integer)
    sex = Column(String(50))
    height = Column(Float, default=0.0)
    phone = Column(String(50))
    email = Column(String(100), unique=True)
    password = Column(String, default="1234") 
    doctor = relationship("DoctorProfile", back_populates="patients")
    appointments = relationship("Appointment", back_populates="patient")
    consultations = relationship("Consultation", back_populates="patient")

class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id"))
    patient_id = Column(Integer, ForeignKey("patients.id"))
    date_time = Column(DateTime)
    reason = Column(String(200))
    reminder_sent = Column(Boolean, default=False)
    doctor = relationship("DoctorProfile", back_populates="appointments")
    patient = relationship("Patient", back_populates="appointments")

class Consultation(Base):
    __tablename__ = "consultations"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id"))
    patient_id = Column(Integer, ForeignKey("patients.id"))
    recipe_content = Column(Text)
    date = Column(DateTime, default=datetime.utcnow)
    doctor = relationship("DoctorProfile", back_populates="consultations")
    patient = relationship("Patient", back_populates="consultations")
