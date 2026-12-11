from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/schedule", tags=["Schedule & Attendance Logs"])


# --- 1. СОЗДАНИЕ СЛОТА РАСПИСАНИЯ С ЗАЩИТОЙ ОТ НАКЛАДОК ---
@router.post("/", response_model=schemas.ScheduleOut)
def create_schedule_slot(slot: schemas.ScheduleCreate, db: Session = Depends(get_db)):
    if slot.start_time >= slot.end_time:
        raise HTTPException(status_code=400, detail="Время начала должно быть раньше времени окончания")

    # Проверяем существование связанных сущностей
    if not db.query(models.Teacher).filter(models.Teacher.teacher_id == slot.teacher_id).first():
        raise HTTPException(status_code=404, detail="Указанный преподаватель не найден")
    if not db.query(models.Student).filter(models.Student.student_id == slot.student_id).first():
        raise HTTPException(status_code=404, detail="Указанный ученик не найден")
    if not db.query(models.Subject).filter(models.Subject.subject_id == slot.subject_id).first():
        raise HTTPException(status_code=404, detail="Указанный предмет не найден")
    if not db.query(models.Location).filter(models.Location.location_id == slot.location_id).first():
        raise HTTPException(status_code=404, detail="Указанный кабинет/филиал не найден")

    # Базовый фильтр пересечений по времени в тот же день недели
    time_overlap = [
        models.Schedule.is_active == True,
        models.Schedule.day_of_week == slot.day_of_week,
        models.Schedule.start_time < slot.end_time,
        models.Schedule.end_time > slot.start_time,
    ]

    # Проверка 1: Занят ли ученик (ученик не может быть на двух уроках одновременно)
    student_conflict = db.query(models.Schedule).filter(
        *time_overlap,
        models.Schedule.student_id == slot.student_id
    ).first()
    if student_conflict:
        raise HTTPException(status_code=400, detail="Конфликт: у ученика уже стоит другой урок в это время")

    # Проверка 2: Занят ли кабинет (разрешаем только если это та же группа: тот же учитель, предмет и время)
    room_conflicts = db.query(models.Schedule).filter(
        *time_overlap,
        models.Schedule.location_id == slot.location_id
    ).all()
    for rc in room_conflicts:
        is_same_group = (
            rc.teacher_id == slot.teacher_id and
            rc.subject_id == slot.subject_id and
            rc.start_time == slot.start_time and
            rc.end_time == slot.end_time
        )
        if not is_same_group:
            raise HTTPException(
                status_code=400,
                detail="Конфликт: кабинет занят другим уроком или другим преподавателем в это время"
            )

    # Проверка 3: Занят ли преподаватель (разрешаем только в рамках той же группы в том же кабинете)
    teacher_conflicts = db.query(models.Schedule).filter(
        *time_overlap,
        models.Schedule.teacher_id == slot.teacher_id
    ).all()
    for tc in teacher_conflicts:
        is_same_group = (
            tc.location_id == slot.location_id and
            tc.subject_id == slot.subject_id and
            tc.start_time == slot.start_time and
            tc.end_time == slot.end_time
        )
        if not is_same_group:
            raise HTTPException(
                status_code=400,
                detail="Конфликт: преподаватель уже ведёт другой урок или занят в другом кабинете"
            )
    db_slot = models.Schedule(**slot.model_dump(), is_active=True)
    db.add(db_slot)
    db.commit()
    db.refresh(db_slot)
    return db_slot


# --- 2. ПРОСМОТР РАСПИСАНИЯ С ФИЛЬТРАМИ ---
@router.get("/", response_model=List[schemas.ScheduleOut])
def get_schedule(
    day_of_week: Optional[int] = None,
    teacher_id: Optional[int] = None,
    student_id: Optional[int] = None,
    location_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Schedule).filter(models.Schedule.is_active == True)

    if day_of_week is not None:
        query = query.filter(models.Schedule.day_of_week == day_of_week)
    if teacher_id is not None:
        query = query.filter(models.Schedule.teacher_id == teacher_id)
    if student_id is not None:
        query = query.filter(models.Schedule.student_id == student_id)
    if location_id is not None:
        query = query.filter(models.Schedule.location_id == location_id)

    return query.order_by(models.Schedule.day_of_week, models.Schedule.start_time).all()


# --- 3. УДАЛЕНИЕ / ДЕАКТИВАЦИЯ СЛОТА РАСПИСАНИЯ ---
@router.delete("/{schedule_id}")
def deactivate_schedule_slot(schedule_id: int, db: Session = Depends(get_db)):
    slot = db.query(models.Schedule).filter(models.Schedule.schedule_id == schedule_id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Запись в расписании не найдена")

    slot.is_active = False
    db.commit()
    return {"status": "deactivated", "schedule_id": schedule_id}


# --- 4. ОБХОД ЗАВУЧА: ФИКСАЦИЯ ИЛИ ПЕРЕЗАПИСЬ СТАТУСА УРОКА ЗА ДАТУ ---
@router.post("/logs/", response_model=schemas.LessonLogOut)
def create_or_update_lesson_log(log_data: schemas.LessonLogCreate, db: Session = Depends(get_db)):
    schedule_slot = db.query(models.Schedule).filter(
        models.Schedule.schedule_id == log_data.schedule_id
    ).first()
    if not schedule_slot:
        raise HTTPException(status_code=404, detail="Указанный слот расписания не найден")

    # Если завуч уже отмечал этот урок в указанную дату — обновляем статус и заметку
    existing_log = db.query(models.LessonLog).filter(
        models.LessonLog.schedule_id == log_data.schedule_id,
        models.LessonLog.lesson_date == log_data.lesson_date
    ).first()

    if existing_log:
        existing_log.status = log_data.status
        existing_log.notes = log_data.notes
        db.commit()
        db.refresh(existing_log)
        return existing_log

    new_log = models.LessonLog(**log_data.model_dump())
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    return new_log


# --- 5. ПРОСМОТР ЖУРНАЛА ОБХОДА И ПОСЕЩАЕМОСТИ ---
@router.get("/logs/", response_model=List[schemas.LessonLogOut])
def get_lesson_logs(
    lesson_date: Optional[date] = None,
    schedule_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.LessonLog)

    if lesson_date is not None:
        query = query.filter(models.LessonLog.lesson_date == lesson_date)
    if schedule_id is not None:
        query = query.filter(models.LessonLog.schedule_id == schedule_id)

    return query.order_by(models.LessonLog.lesson_date.desc()).all()