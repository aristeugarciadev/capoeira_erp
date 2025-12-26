from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone

from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models, schemas

router = APIRouter(prefix="/payments", tags=["Pagamentos"])


@router.post("/student/{student_id}", response_model=schemas.PaymentResponse, status_code=201)
def create_payment(
    student_id: int,
    payment: schemas.PaymentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem criar cobranças")
    
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    new_payment = models.Payment(
        student_id=student_id,
        valor=payment.valor,
        data_vencimento=payment.data_vencimento,
        tipo=payment.tipo,
        descricao=payment.descricao,
        status="pendente"
    )
    
    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)
    
    return new_payment


@router.get("/student/{student_id}", response_model=List[schemas.PaymentResponse])
def list_student_payments(
    student_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status: Optional[schemas.StatusPagamento] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    if current_user.tipo == "aluno":
        user_student = db.query(models.Student).filter(
            models.Student.user_id == current_user.id
        ).first()
        if not user_student or user_student.id != student_id:
            raise HTTPException(status_code=403, detail="Você só pode ver seus próprios pagamentos")
    
    query = db.query(models.Payment).filter(models.Payment.student_id == student_id)
    
    if status:
        query = query.filter(models.Payment.status == status.value)
    
    payments = query.offset(skip).limit(limit).all()
    return payments


@router.get("/my-payments", response_model=List[schemas.PaymentResponse])
def my_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status: Optional[schemas.StatusPagamento] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos podem ver seus pagamentos")
    
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")
    
    query = db.query(models.Payment).filter(models.Payment.student_id == student.id)
    
    if status:
        query = query.filter(models.Payment.status == status.value)
    
    payments = query.offset(skip).limit(limit).all()
    return payments


@router.put("/{payment_id}/pay", response_model=schemas.PaymentResponse)
def mark_as_paid(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem marcar pagamentos")
    
    payment = db.query(models.Payment).filter(models.Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    
    payment.status = "pago"
    payment.data_pagamento = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(payment)
    
    return payment


@router.put("/{payment_id}", response_model=schemas.PaymentResponse)
def update_payment_status(
    payment_id: int,
    payment_update: schemas.PaymentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem atualizar pagamentos")
    
    payment = db.query(models.Payment).filter(models.Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    
    if payment_update.status:
        payment.status = payment_update.status.value
    
    if payment_update.data_pagamento:
        payment.data_pagamento = payment_update.data_pagamento
    
    db.commit()
    db.refresh(payment)
    
    return payment


@router.delete("/{payment_id}", status_code=204)
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem deletar pagamentos")
    
    payment = db.query(models.Payment).filter(models.Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    
    db.delete(payment)
    db.commit()
    
    return None


@router.get("/overdue", response_model=List[schemas.PaymentResponse])
def list_overdue_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem ver pagamentos atrasados")
    
    now = datetime.now(timezone.utc)
    
    payments = db.query(models.Payment).filter(
        models.Payment.status == "pendente",
        models.Payment.data_vencimento < now
    ).offset(skip).limit(limit).all()
    
    return payments
