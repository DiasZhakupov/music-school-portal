from typing import List
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app import models, schemas
from app.routers import schedule, billing, auth

import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(title="Music School Portal API", version="0.1.0")

os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse("app/static/index.html")

app.include_router(auth.router)
app.include_router(schedule.router)
app.include_router(billing.router)

@app.get("/db-check", tags=["System"])
def check_db_connection(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT COUNT(*) FROM dbo.Users")).scalar()
    return {"status": "connected", "users_count": result}


# --- ПРЕДМЕТЫ / ИНСТРУМЕНТЫ ---
@app.post("/subjects/", response_model=schemas.SubjectOut, tags=["Subjects"])
def create_subject(subject: schemas.SubjectCreate, db: Session = Depends(get_db)):
    db_subject = models.Subject(**subject.model_dump())
    db.add(db_subject)
    db.commit()
    db.refresh(db_subject)
    return db_subject


@app.get("/subjects/", response_model=List[schemas.SubjectOut], tags=["Subjects"])
def get_subjects(db: Session = Depends(get_db)):
    return db.query(models.Subject).all()


# --- КАБИНЕТЫ / ФИЛИАЛЫ (ЛОКАЦИИ) ---
@app.post("/locations/", response_model=schemas.LocationOut, tags=["Locations"])
def create_location(location: schemas.LocationCreate, db: Session = Depends(get_db)):
    db_location = models.Location(**location.model_dump())
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location


@app.get("/locations/", response_model=List[schemas.LocationOut], tags=["Locations"])
def get_locations(db: Session = Depends(get_db)):
    return db.query(models.Location).all()


# --- ПРЕПОДАВАТЕЛИ ---
@app.post("/teachers/", response_model=schemas.TeacherOut, tags=["Teachers"])
def create_teacher(teacher: schemas.TeacherCreate, db: Session = Depends(get_db)):
    db_teacher = models.Teacher(**teacher.model_dump())
    db.add(db_teacher)
    db.commit()
    db.refresh(db_teacher)
    return db_teacher


@app.get("/teachers/", response_model=List[schemas.TeacherOut], tags=["Teachers"])
def get_teachers(db: Session = Depends(get_db)):
    return db.query(models.Teacher).all()


# --- УЧЕНИКИ ---
@app.post("/students/", response_model=schemas.StudentOut, tags=["Students"])
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    # Проверка на дубликат ИИН, если он передан
    if student.iin:
        existing = db.query(models.Student).filter(models.Student.iin == student.iin).first()
        if existing:
            raise HTTPException(status_code=400, detail="Ученик с таким ИИН уже существует в базе")

    db_student = models.Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


@app.get("/students/", response_model=List[schemas.StudentOut], tags=["Students"])
def get_students(search: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Student)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (models.Student.last_name.ilike(pattern)) |
            (models.Student.first_name.ilike(pattern)) |
            (models.Student.iin.ilike(pattern))
        )
    return query.all()