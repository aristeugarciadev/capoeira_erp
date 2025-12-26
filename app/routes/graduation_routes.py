from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models, schemas

router = APIRouter(prefix="/graduation-history", tags=["Histórico de Graduações"])


@router.post("/student/{student_id}", response_model=schemas.GraduationResponse, status_code=201)

def record_graduation_change(
    student_id: int,
    graduation: schemas.GraduationHistoryCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem registrar mudanças de graduação")
    
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    new_history = models.GraduationHistory(
        student_id=student_id,
        graduacao_anterior=student.graduacao,
        graduacao_nova=graduation.graduacao_nova,
        evento_batizado=graduation.evento_batizado,
        observacoes=graduation.observacoes
    )
    
    student.graduacao = graduation.graduacao_nova
    
    db.add(new_history)
    db.commit()
    db.refresh(new_history)
    
    return new_history


@router.get("/student/{student_id}", response_model=List[schemas.GraduationResponse])
def list_student_graduation_history(
    student_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    history = db.query(models.GraduationHistory).filter(
        models.GraduationHistory.student_id == student_id
    ).order_by(models.GraduationHistory.data_mudanca.desc()).offset(skip).limit(limit).all()
    
    return history


@router.get("/my-history", response_model=List[schemas.GraduationResponse])
def my_graduation_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos podem ver seu histórico de graduações")
    
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")
    
    history = db.query(models.GraduationHistory).filter(
        models.GraduationHistory.student_id == student.id
    ).order_by(models.GraduationHistory.data_mudanca.desc()).offset(skip).limit(limit).all()
    
    return history


@router.delete("/{history_id}", status_code=204)
def delete_graduation_history(
    history_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem deletar histórico")
    
    history = db.query(models.GraduationHistory).filter(
        models.GraduationHistory.id == history_id
    ).first()
    
    if not history:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    
    db.delete(history)
    db.commit()
    
    return None
