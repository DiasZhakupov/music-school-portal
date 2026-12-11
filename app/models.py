from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Time, Numeric, ForeignKey, Text
from app.database import Base


class User(Base):
    __tablename__ = "Users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # 'Management', 'Teacher', 'Student'
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class Teacher(Base):
    __tablename__ = "Teachers"

    teacher_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("Users.user_id"), nullable=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=True)


class Student(Base):
    __tablename__ = "Students"

    student_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("Users.user_id"), nullable=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    iin = Column(String(12), nullable=True, index=True)
    parent_name = Column(String(100), nullable=True)
    parent_phone = Column(String(20), nullable=True)
    village = Column(String(100), nullable=True)
    is_exempt = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, nullable=True)


class Subject(Base):
    __tablename__ = "Subjects"

    subject_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    base_price = Column(Numeric(10, 2), default=0.00, nullable=False)


class TeacherSubject(Base):
    __tablename__ = "Teacher_Subjects"

    teacher_id = Column(Integer, ForeignKey("Teachers.teacher_id"), primary_key=True)
    subject_id = Column(Integer, ForeignKey("Subjects.subject_id"), primary_key=True)


class Location(Base):
    __tablename__ = "Locations"

    location_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)


class Schedule(Base):
    __tablename__ = "Schedules"

    schedule_id = Column(Integer, primary_key=True, index=True)
    day_of_week = Column(Integer, nullable=False)  # 1-6
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    teacher_id = Column(Integer, ForeignKey("Teachers.teacher_id"), nullable=False)
    student_id = Column(Integer, ForeignKey("Students.student_id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("Subjects.subject_id"), nullable=False)
    location_id = Column(Integer, ForeignKey("Locations.location_id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)


class LessonLog(Base):
    __tablename__ = "Lesson_Logs"

    log_id = Column(Integer, primary_key=True, index=True)
    lesson_date = Column(Date, nullable=False)
    schedule_id = Column(Integer, ForeignKey("Schedules.schedule_id"), nullable=True)
    teacher_id = Column(Integer, ForeignKey("Teachers.teacher_id"), nullable=False)
    student_id = Column(Integer, ForeignKey("Students.student_id"), nullable=False)
    status = Column(String(20), nullable=False)  # 'Held', 'Excused', 'Missed', 'Makeup'
    notes = Column(String(500), nullable=True)
    marked_by_user_id = Column(Integer, ForeignKey("Users.user_id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class MonthlyFee(Base):
    __tablename__ = "MonthlyFees"

    fee_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("Students.student_id"), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    total_amount = Column(Numeric(10, 2), default=0.00, nullable=False)
    is_paid = Column(Boolean, default=False, nullable=False)
    payment_date = Column(DateTime, nullable=True)
    receipt_number = Column(String(100), nullable=True)
    notes = Column(String(255), nullable=True)