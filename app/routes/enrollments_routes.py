from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app import schemas
from typing import List
from datetime import datetime

from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models, schemas

router = APIRouter(prefix="/enrollments", tags=["Inscrições"])


@router.post("/", response_model=schemas.EnrollmentResponse, status_code=201)
def enroll_in_event(
    enrollment: schemas.EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos podem se inscrever em eventos")
    
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")
    
    event = db.query(models.Event).filter(models.Event.id == enrollment.event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    existing = db.query(models.EventEnrollment).filter(
        models.EventEnrollment.student_id == student.id,
        models.EventEnrollment.event_id == enrollment.event_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Você já está inscrito neste evento")
    
    if event.vagas is not None:
        enrolled_count = db.query(func.count(models.EventEnrollment.id)).filter(
            models.EventEnrollment.event_id == enrollment.event_id,
            models.EventEnrollment.status == "confirmado"
        ).scalar()
        
        if enrolled_count >= event.vagas:
            raise HTTPException(status_code=400, detail="Evento lotado")
    
    new_enrollment = models.EventEnrollment(
        student_id=student.id,
        event_id=enrollment.event_id,
        status="confirmado"
    )
    
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    
    return new_enrollment


@router.get("/my-enrollments", response_model=List[schemas.EnrollmentResponse])
def my_enrollments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos têm inscrições")
    
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")
    
    enrollments = db.query(models.EventEnrollment).filter(
        models.EventEnrollment.student_id == student.id
    ).offset(skip).limit(limit).all()
    
    return enrollments


@router.get("/event/{event_id}", response_model=List[schemas.EnrollmentResponse])
def list_event_enrollments(
    event_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    enrollments = db.query(models.EventEnrollment).filter(
        models.EventEnrollment.event_id == event_id
    ).offset(skip).limit(limit).all()
    
    return enrollments


@router.delete("/{enrollment_id}", status_code=204)
def cancel_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    enrollment = db.query(models.EventEnrollment).filter(
        models.EventEnrollment.id == enrollment_id
    ).first()
    
    if not enrollment:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada")
    
    if current_user.tipo == "aluno":
        student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
        if not student or enrollment.student_id != student.id:
            raise HTTPException(status_code=403, detail="Você não pode cancelar esta inscrição")
    
    enrollment.status = "cancelado"
    db.commit()
    
    return None
