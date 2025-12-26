

from .database import Base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    apelido = Column(String(100), nullable=True)
    email = Column(String(120), unique=True, index=True, nullable=False)
    senha = Column(String(128), nullable=False)
    tipo = Column(String(20), nullable=False)  # aluno | instrutor | professor | mestrando | mestre
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    instructor = relationship(
        "Instructor",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    student = relationship(
        "Student",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )


class Instructor(Base):
    __tablename__ = "instructors"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    tipo = Column(String(20), nullable=False)  # professor | mestrando | mestre

    user = relationship("User", back_populates="instructor")
    students = relationship("Student", back_populates="instructor")
    # events = relationship("Event", back_populates="instructor")  # Removido: Event não existe


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    instructor_id = Column(Integer, ForeignKey("instructors.id"), nullable=True)
    graduacao = Column(String(50), nullable=True)

    user = relationship("User", back_populates="student")
    instructor = relationship("Instructor", back_populates="students")


# =========================
# EVENT ENROLLMENT
# =========================
class EventEnrollment(Base):
    __tablename__ = "event_enrollments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    event_id = Column(Integer, nullable=False)  # Ajuste se tiver tabela de eventos
    enrolled_at = Column(DateTime, default=datetime.utcnow)

    # relationships podem ser ajustadas conforme necessário
    # student = relationship("Student", back_populates="enrollments")
    # event = relationship("Event", back_populates="enrollments")

# =========================
# ATTENDANCE
# =========================
class Attendance(Base):
    __tablename__ = "attendances"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    event_id = Column(Integer, nullable=True)  # Ajuste se tiver tabela de eventos
    date = Column(DateTime, nullable=False)
    present = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)

    # relationships podem ser ajustadas conforme necessário
    # student = relationship("Student", back_populates="attendances")
    # event = relationship("Event", back_populates="attendances")

# =========================
# EVENT
# =========================
class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    data_inicio = Column(DateTime, nullable=False)
    data_fim = Column(DateTime, nullable=False)
    hora = Column(String(10), nullable=False)
    local = Column(String(200), nullable=True)
    instructor_id = Column(Integer, ForeignKey("instructors.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)
