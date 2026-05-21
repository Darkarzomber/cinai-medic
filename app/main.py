from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import os
from pydantic import BaseModel
from .database import engine, Base, get_db, SessionLocal
from . import models

Base.metadata.create_all(bind=engine)
app = FastAPI()

# Configuración CORS para que funcione en internet
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.mount("/static", StaticFiles(directory="static"), name="static")

class LoginRequest(BaseModel): email: str; password: str
class PatientCreate(BaseModel): name: str; age: int; sex: str; phone: str; email: str
class ApptCreate(BaseModel): patient_id: int; date_time: datetime; reason: str
class ConsultationCreate(BaseModel): patient_id: int; recipe_content: str
class TemplateCreate(BaseModel): name: str; content_payload: str
class ProfileUpdate(BaseModel): full_name: str; specialty: str; license_number: str; phone: str; clinic_address: str
class ImagePayload(BaseModel): image_b64: str 

def seed_users():
    db = SessionLocal()
    if not db.query(models.DoctorProfile).filter_by(email="admin@medscript.com").first():
        db.add(models.DoctorProfile(user_id="admin_01", email="admin@medscript.com", password="1234", role="admin"))
    doc = db.query(models.DoctorProfile).filter_by(email="zombiezomber888@gmail.com").first()
    if not doc:
        doc = models.DoctorProfile(
            user_id="doc_888", email="zombiezomber888@gmail.com", password="1234", role="doctor", 
            full_name="Dr. Hernández Tejeda Manuel", specialty="Medicina General",
            license_number="256781345/MX", phone="(+52) 1 993 205 8765",
            clinic_address="310 Santos Degollado- Paraiso,Tabasco"
        )
        db.add(doc); db.commit(); db.refresh(doc)
        
        plantillas = [
            models.Template(doctor_id=doc.id, name="Infección Respiratoria Leve", content_payload="1. Paracetamol 500mg: Tomar 1 tableta cada 8 horas por 5 días en caso de fiebre o dolor.\n2. Loratadina 10mg: Tomar 1 tableta cada 24 horas por 5 días.\n3. Vitamina C: 1 tableta efervescente al día.\n\nIndicaciones: Reposo relativo, abundantes líquidos y evitar cambios bruscos de temperatura."),
            models.Template(doctor_id=doc.id, name="Enfermedad Ácido Péptica (Gastritis)", content_payload="1. Omeprazol 20mg: Tomar 1 cápsula 30 minutos antes del desayuno por 14 días.\n2. Magaldrato con Dimeticona (Suspensión): Tomar 1 cucharada (10ml) 1 hora después de cada comida y al acostarse.\n\nIndicaciones: Dieta blanda. Evitar irritantes, picantes, grasas, café y refrescos."),
            models.Template(doctor_id=doc.id, name="Infección Gastrointestinal", content_payload="1. Ciprofloxacino 500mg: Tomar 1 tableta cada 12 horas por 5 días.\n2. Butilhioscina/Metamizol: Tomar 1 tableta cada 8 horas en caso de cólico fuerte.\n3. Electrolitos orales: Tomar a libre demanda para evitar deshidratación.\n\nIndicaciones: Dieta astringente (arroz, manzana, pollo hervido), evitar lácteos.")
        ]
        db.add_all(plantillas); db.commit()

    pat = db.query(models.Patient).filter_by(email="amantesdelapiedra@gmail.com").first()
    if not pat:
        db.add(models.Patient(doctor_id=doc.id, name="Eliam Hernandez Hernadez", age=25, sex="Masculino", email="amantesdelapiedra@gmail.com", password="1234", phone="555-0000"))
    db.commit(); db.close()

seed_users()

@app.get("/")
def home():
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/static/index.html")

@app.post("/api/auth/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(email=data.email, password=data.password).first()
    if doc: return {"user_id": doc.user_id, "email": doc.email, "role": doc.role, "full_name": doc.full_name, "id": doc.id}
    pat = db.query(models.Patient).filter_by(email=data.email, password=data.password).first()
    if pat: return {"user_id": str(pat.id), "patient_id": pat.id, "email": pat.email, "role": "patient", "full_name": pat.name}
    raise HTTPException(status_code=401, detail="Error")

@app.get("/api/profile/{user_id}")
def get_prof(user_id: str, db: Session = Depends(get_db)): return db.query(models.DoctorProfile).filter_by(user_id=user_id).first()

@app.put("/api/profile/{user_id}")
def update_prof(user_id: str, data: ProfileUpdate, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    for k, v in data.dict().items(): setattr(doc, k, v)
    db.commit(); return {"msg": "OK"}

@app.post("/api/profile/{user_id}/upload-logo")
def upload_logo(user_id: str, payload: ImagePayload, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    doc.logo_url = payload.image_b64
    db.commit(); return {"logo_url": doc.logo_url}

@app.post("/api/profile/{user_id}/upload-signature")
def upload_sig(user_id: str, payload: ImagePayload, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    doc.signature_url = payload.image_b64
    db.commit(); return {"signature_url": doc.signature_url}

@app.get("/api/patients/{user_id}")
def get_patients(user_id: str, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    return db.query(models.Patient).filter_by(doctor_id=doc.id).all()

@app.post("/api/patients/{user_id}")
def add_patient(user_id: str, data: PatientCreate, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    db.add(models.Patient(**data.dict(), doctor_id=doc.id, password="1234")); db.commit(); return {"msg": "OK"}

@app.get("/api/templates/{user_id}")
def get_tpls(user_id: str, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    return db.query(models.Template).filter_by(doctor_id=doc.id).all()

@app.post("/api/templates/{user_id}")
def add_tpl(user_id: str, data: TemplateCreate, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    db.add(models.Template(**data.dict(), doctor_id=doc.id)); db.commit(); return {"msg": "OK"}

@app.get("/api/consultations/{user_id}")
def get_cons(user_id: str, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    cons = db.query(models.Consultation).filter_by(doctor_id=doc.id).order_by(models.Consultation.date.desc()).all()
    return [{"id": c.id, "date": c.date, "recipe_content": c.recipe_content, "patient_name": c.patient.name} for c in cons]

@app.post("/api/consultations/{user_id}")
def add_cons(user_id: str, data: ConsultationCreate, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    db.add(models.Consultation(**data.dict(), doctor_id=doc.id)); db.commit(); return {"msg": "OK"}

@app.get("/api/appointments/{user_id}")
def get_appts(user_id: str, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    appts = db.query(models.Appointment).filter_by(doctor_id=doc.id).all()
    return [{"id": a.id, "date_time": a.date_time, "reason": a.reason, "patient_name": a.patient.name, "reminder_sent": a.reminder_sent} for a in appts]

@app.post("/api/appointments/{user_id}")
def add_appt(user_id: str, data: ApptCreate, db: Session = Depends(get_db)):
    doc = db.query(models.DoctorProfile).filter_by(user_id=user_id).first()
    db.add(models.Appointment(**data.dict(), doctor_id=doc.id)); db.commit(); return {"msg": "OK"}

@app.get("/api/portal/consultations/{patient_id}")
def get_portal_cons(patient_id: int, db: Session = Depends(get_db)):
    cons = db.query(models.Consultation).filter_by(patient_id=patient_id).order_by(models.Consultation.date.desc()).all()
    return [{"id": c.id, "date": c.date, "recipe_content": c.recipe_content, "doctor_name": c.doctor.full_name} for c in cons]

@app.get("/api/portal/appointments/{patient_id}")
def get_portal_appts(patient_id: int, db: Session = Depends(get_db)):
    appts = db.query(models.Appointment).filter_by(patient_id=patient_id).order_by(models.Appointment.date_time.desc()).all()
    return [{"id": a.id, "date_time": a.date_time, "reason": a.reason, "doctor_name": a.doctor.full_name} for a in appts]
