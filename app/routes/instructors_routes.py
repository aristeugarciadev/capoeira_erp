from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import schemas

from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models, schemas

router = APIRouter(prefix="/instructors", tags=["Instrutores"])


@router.post("/", response_model=schemas.InstructorResponse, status_code=201)
def create_instructor(
    instructor: schemas.InstructorCreate,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    if user.tipo != "instrutor":
        raise HTTPException(status_code=400, detail="Usuário não é do tipo instrutor")
    
    if db.query(models.Instructor).filter(models.Instructor.user_id == user_id).first():
        raise HTTPException(status_code=400, detail="Instrutor já cadastrado para este usuário")
    
    new_instructor = models.Instructor(
        user_id=user_id,
        tipo=instructor.tipo
    )
    db.add(new_instructor)
    db.commit()
    db.refresh(new_instructor)
    
    return new_instructor


@router.get("/", response_model=List[schemas.InstructorResponse])
def list_instructors(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    tipo: Optional[schemas.TipoInstrutor] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Instructor)
    
    if tipo:
        query = query.filter(models.Instructor.tipo == tipo)
    
    instructors = query.offset(skip).limit(limit).all()
    return instructors


@router.get("/{instructor_id}", response_model=schemas.InstructorResponse)
def get_instructor(
    instructor_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = db.query(models.Instructor).filter(models.Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    
    return instructor


@router.get("/{instructor_id}/students", response_model=List[schemas.StudentResponse])
def get_instructor_students(
    instructor_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = db.query(models.Instructor).filter(models.Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    
    students = db.query(models.Student).filter(
        models.Student.instructor_id == instructor_id
    ).offset(skip).limit(limit).all()
    
    return students


@router.get("/{instructor_id}/events", response_model=List[schemas.EventResponse])
def get_instructor_events(
    instructor_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = db.query(models.Instructor).filter(models.Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    
    events = db.query(models.Event).filter(
        models.Event.instructor_id == instructor_id
    ).offset(skip).limit(limit).all()
    
    return events


@router.put("/{instructor_id}", response_model=schemas.InstructorResponse)
def update_instructor(
    instructor_id: int,
    instructor_update: schemas.InstructorUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = db.query(models.Instructor).filter(models.Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    
    if current_user.id != instructor.user_id and current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Sem permissão para atualizar este instrutor")
    
    if instructor_update.tipo is not None:
        instructor.tipo = instructor_update.tipo
    
    db.commit()
    db.refresh(instructor)
    
    return instructor


@router.delete("/{instructor_id}", status_code=204)
def delete_instructor(
    instructor_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = db.query(models.Instructor).filter(models.Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    
    if current_user.id != instructor.user_id:
        raise HTTPException(status_code=403, detail="Sem permissão para deletar este instrutor")
    
    db.delete(instructor)
    db.commit()
    
    return None


@router.get("/me/profile", response_model=schemas.InstructorResponse)
def get_my_instructor_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem acessar este endpoint")
    
    instructor = db.query(models.Instructor).filter(models.Instructor.user_id == current_user.id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="Perfil de instrutor não encontrado")
    
    return instructor
