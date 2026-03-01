from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
import uuid

from database import SessionLocal, engine, Base
from models import User, Event, Registration
from services import hash_password

Base.metadata.create_all(bind=engine)

app = FastAPI()

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# DB Session
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# Schemas
# -----------------------------
class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class EventCreate(BaseModel):
    title: str
    description: str
    capacity: int


class RegisterEvent(BaseModel):
    user_id: uuid.UUID


# -----------------------------
# Root
# -----------------------------
@app.get("/")
def root():
    return {"message": "Event Registration API running"}


# -----------------------------
# Create User
# -----------------------------
@app.post("/users")
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    existing = db.query(User).filter(User.email == user.email).first()

    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    new_user = User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
    "id": new_user.id,
    "name": new_user.name,
    "email": new_user.email
    }


# -----------------------------
# Create Event
# -----------------------------
@app.post("/events")
def create_event(event: EventCreate, db: Session = Depends(get_db)):

    new_event = Event(
        title=event.title,
        description=event.description,
        capacity=event.capacity
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


# -----------------------------
# Get Events
# -----------------------------
@app.get("/events")
def get_events(db: Session = Depends(get_db)):

    events = db.query(Event).all()

    return events


# -----------------------------
# Register User for Event
# -----------------------------
@app.post("/events/{event_id}/register")
def register_event(event_id: uuid.UUID, data: RegisterEvent, db: Session = Depends(get_db)):

    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    user = db.query(User).filter(User.id == data.user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Count registrations
    count = db.query(Registration).filter(
        Registration.event_id == event_id
    ).count()

    if count >= event.capacity:
        raise HTTPException(status_code=400, detail="Event is full")

    # prevent duplicate registration
    existing = db.query(Registration).filter(
        Registration.event_id == event_id,
        Registration.user_id == data.user_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="User already registered")

    registration = Registration(
        user_id=data.user_id,
        event_id=event_id
    )

    db.add(registration)
    db.commit()

    return {"message": "Registration successful"}


# -----------------------------
# See Registrations for Event
# -----------------------------
@app.get("/events/{event_id}/registrations")
def event_registrations(event_id: uuid.UUID, db: Session = Depends(get_db)):

    registrations = db.query(Registration).filter(
        Registration.event_id == event_id
    ).all()

    return registrations