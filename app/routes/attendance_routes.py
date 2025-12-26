from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models, schemas

router = APIRouter(prefix="/attendance", tags=["Presença"])


@router.post("/event/{event_id}", response_model=schemas.AttendanceResponse, status_code=201)
def register_attendance(
    event_id: int,
    attendance: schemas.AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem registrar presença")
    
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    instructor = db.query(models.Instructor).filter(
        models.Instructor.user_id == current_user.id
    ).first()
    
    if event.instructor_id != instructor.id:
        raise HTTPException(status_code=403, detail="Você não é o instrutor responsável por este evento")
    
    student = db.query(models.Student).filter(models.Student.id == attendance.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    existing = db.query(models.Attendance).filter(
        models.Attendance.student_id == attendance.student_id,
        models.Attendance.event_id == event_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Presença já registrada para este aluno neste evento")
    
    new_attendance = models.Attendance(
        student_id=attendance.student_id,
        event_id=event_id,
        presente=attendance.presente,
        observacoes=attendance.observacoes
    )
    
    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)
    
    return new_attendance


@router.get("/event/{event_id}", response_model=List[schemas.AttendanceResponse])
def list_event_attendance(
    event_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    attendances = db.query(models.Attendance).filter(
        models.Attendance.event_id == event_id
    ).offset(skip).limit(limit).all()
    
    return attendances


@router.get("/student/{student_id}", response_model=List[schemas.AttendanceResponse])
def list_student_attendance(
    student_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    attendances = db.query(models.Attendance).filter(
        models.Attendance.student_id == student_id
    ).offset(skip).limit(limit).all()
    
    return attendances


@router.get("/my-attendance", response_model=List[schemas.AttendanceResponse])
def my_attendance(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos podem ver sua própria presença")
    
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")
    
    attendances = db.query(models.Attendance).filter(
        models.Attendance.student_id == student.id
    ).offset(skip).limit(limit).all()
    
    return attendances


@router.put("/{attendance_id}", response_model=schemas.AttendanceResponse)
def update_attendance(
    attendance_id: int,
    attendance_update: schemas.AttendanceUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem atualizar presença")
    
    attendance = db.query(models.Attendance).filter(
        models.Attendance.id == attendance_id
    ).first()
    
    if not attendance:
        raise HTTPException(status_code=404, detail="Registro de presença não encontrado")
    
    event = db.query(models.Event).filter(models.Event.id == attendance.event_id).first()
    instructor = db.query(models.Instructor).filter(
        models.Instructor.user_id == current_user.id
    ).first()
    
    if event.instructor_id != instructor.id:
        raise HTTPException(status_code=403, detail="Você não é o instrutor responsável")
    
    if attendance_update.presente is not None:
        attendance.presente = attendance_update.presente
    
    if attendance_update.observacoes is not None:
        attendance.observacoes = attendance_update.observacoes
    
    db.commit()
    db.refresh(attendance)
    
    return attendance


@router.delete("/{attendance_id}", status_code=204)
def delete_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem deletar presença")
    
    attendance = db.query(models.Attendance).filter(
        models.Attendance.id == attendance_id
    ).first()
    
    if not attendance:
        raise HTTPException(status_code=404, detail="Registro de presença não encontrado")
    
    event = db.query(models.Event).filter(models.Event.id == attendance.event_id).first()
    instructor = db.query(models.Instructor).filter(
        models.Instructor.user_id == current_user.id
    ).first()
    
    if event.instructor_id != instructor.id:
        raise HTTPException(status_code=403, detail="Você não é o instrutor responsável")
    
    db.delete(attendance)
    db.commit()
    
    return None
