from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal

# --- ПРЕДМЕТЫ / ИНСТРУМЕНТЫ ---
class SubjectCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, example="Домбра")
    base_price: Decimal = Field(..., ge=0, example=5000.00)

class SubjectOut(SubjectCreate):
    subject_id: int

    class Config:
        from_attributes = True


# --- КАБИНЕТЫ / ФИЛИАЛЫ (ЛОКАЦИИ) ---
class LocationCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, example="Каб. 2 (п. Касыма Кайсенова)")

class LocationOut(LocationCreate):
    location_id: int

    class Config:
        from_attributes = True


# --- ПРЕПОДАВАТЕЛИ ---
class TeacherCreate(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50, example="Айгуль")
    last_name: str = Field(..., min_length=2, max_length=50, example="Серикова")
    phone: Optional[str] = Field(None, max_length=20, example="+77011234567")

class TeacherOut(TeacherCreate):
    teacher_id: int

    class Config:
        from_attributes = True


# --- УЧЕНИКИ ---
class StudentCreate(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50, example="Алихан")
    last_name: str = Field(..., min_length=2, max_length=50, example="Нурланов")
    iin: Optional[str] = Field(None, min_length=12, max_length=12, example="120515500123")
    parent_name: Optional[str] = Field(None, max_length=100, example="Нурланов Ерлан")
    parent_phone: Optional[str] = Field(None, max_length=20, example="+77771112233")
    village: Optional[str] = Field(None, max_length=100, example="с. Бозанбай")
    is_exempt: bool = Field(default=False, description="True = льготник (0 тенге)")
    notes: Optional[str] = None

class StudentOut(StudentCreate):
    student_id: int

    class Config:
        from_attributes = True

from datetime import time, date

# --- РАСПИСАНИЕ ---
class ScheduleCreate(BaseModel):
    day_of_week: int = Field(..., ge=1, le=6, description="1 = Пн, 6 = Сб", example=1)
    start_time: time = Field(..., example="14:00:00")
    end_time: time = Field(..., example="14:45:00")
    teacher_id: int = Field(..., example=1)
    student_id: int = Field(..., example=1)
    subject_id: int = Field(..., example=1)
    location_id: int = Field(..., example=1)

class ScheduleOut(ScheduleCreate):
    schedule_id: int
    is_active: bool

    class Config:
        from_attributes = True


# --- ЖУРНАЛ ОБХОДА ЗАВУЧА И ОТРАБОТОК ---
class LessonLogCreate(BaseModel):
    lesson_date: date = Field(..., example="2026-12-11")
    schedule_id: Optional[int] = Field(None, description="ID из расписания (для отработки может быть пустым)")
    teacher_id: int = Field(..., example=1)
    student_id: int = Field(..., example=1)
    status: str = Field(..., pattern="^(Held|Excused|Missed|Makeup)$", example="Held", description="Held, Excused, Missed или Makeup")
    notes: Optional[str] = Field(None, max_length=500, example="Урок проведен по расписанию")

class LessonLogOut(LessonLogCreate):
    log_id: int

    class Config:
        from_attributes = True

from datetime import datetime

# --- БИЛЛИНГ И ОПЛАТЫ ---
class MonthlyFeeOut(BaseModel):
    fee_id: int
    student_id: int
    year: int
    month: int
    total_amount: Decimal
    is_paid: bool
    payment_date: Optional[datetime] = None
    receipt_number: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class ReconcileSummary(BaseModel):
    matched_count: int
    unmatched_rows: list[dict]
    amount_mismatch_rows: list[dict]

# --- АВТОРИЗАЦИЯ И ПОЛЬЗОВАТЕЛИ ---
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, example="admin")
    password: str = Field(..., min_length=4, example="1234")
    role: str = Field(..., pattern="^(Management|Teacher|Student)$", example="Management")


class UserOut(BaseModel):
    user_id: int
    username: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str