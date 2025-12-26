from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import schemas
from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models, schemas

router = APIRouter(prefix="/students", tags=["Alunos"])


@router.post("/", response_model=schemas.StudentResponse, status_code=201)
def create_student(
    student: schemas.StudentCreate,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    if user.tipo != "aluno":
        raise HTTPException(status_code=400, detail="Usuário não é do tipo aluno")
    
    if db.query(models.Student).filter(models.Student.user_id == user_id).first():
        raise HTTPException(status_code=400, detail="Aluno já cadastrado para este usuário")
    
    if student.instructor_id:
        instructor = db.query(models.Instructor).filter(models.Instructor.id == student.instructor_id).first()
        if not instructor:
            raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    
    new_student = models.Student(
        user_id=user_id,
        graduacao=student.graduacao,
        instructor_id=student.instructor_id
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    
    return new_student


@router.get("/", response_model=List[schemas.StudentResponse])
def list_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    graduacao: Optional[str] = None,
    instructor_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Student)
    
    if graduacao:
        query = query.filter(models.Student.graduacao.contains(graduacao))
    
    if instructor_id:
        query = query.filter(models.Student.instructor_id == instructor_id)
    
    students = query.offset(skip).limit(limit).all()
    return students


@router.get("/{student_id}", response_model=schemas.StudentResponse)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    return student


@router.put("/{student_id}", response_model=schemas.StudentResponse)
def update_student(
    student_id: int,
    student_update: schemas.StudentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    if student_update.graduacao is not None:
        student.graduacao = student_update.graduacao
    
    if student_update.instructor_id is not None:
        instructor = db.query(models.Instructor).filter(models.Instructor.id == student_update.instructor_id).first()
        if not instructor:
            raise HTTPException(status_code=404, detail="Instrutor não encontrado")
        student.instructor_id = student_update.instructor_id
    
    db.commit()
    db.refresh(student)
    
    return student


@router.delete("/{student_id}", status_code=204)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem deletar alunos")
    
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    db.delete(student)
    db.commit()
    
    return None


@router.get("/me/profile", response_model=schemas.StudentResponse)
def get_my_student_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos podem acessar este endpoint")
    
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")
    
    return student
