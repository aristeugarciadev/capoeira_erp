from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional

from .. import models, schemas
from ..deps import get_db
from ..deps_auth import get_current_user

router = APIRouter(prefix="/events", tags=["Eventos"])


# =========================
# FUNÇÃO AUXILIAR DE PERMISSÃO
# =========================

def exigir_instrutor(db: Session, user: models.User) -> models.Instructor:
    instructor = db.query(models.Instructor).filter(
        models.Instructor.user_id == user.id
    ).first()

    if not instructor:
        raise HTTPException(
            status_code=403,
            detail="Apenas instrutores, professores, mestrandos ou mestres podem realizar esta ação"
        )

    return instructor


# =========================
# CREATE EVENT
# =========================

@router.post("/", response_model=schemas.EventResponse, status_code=201)
def create_event(
    event: schemas.EventCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = exigir_instrutor(db, current_user)

    if event.data_fim <= event.data_inicio:
        raise HTTPException(
            status_code=400,
            detail="data_fim deve ser posterior à data_inicio"
        )

    new_event = models.Event(
        nome=event.nome,
        data_inicio=event.data_inicio,
        data_fim=event.data_fim,
        hora=event.hora,
        local=event.local,
        instructor_id=instructor.id
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


# =========================
# LIST EVENTS (TODOS VEEM)
# =========================

@router.get("/", response_model=List[schemas.EventResponse])
def list_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    titulo: Optional[str] = None,
    local: Optional[str] = None,
    data_inicio: Optional[datetime] = None,
    data_fim: Optional[datetime] = None,
    instructor_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Event)

    if titulo:
        query = query.filter(models.Event.titulo.ilike(f"%{titulo}%"))

    if local:
        query = query.filter(models.Event.local.ilike(f"%{local}%"))

    if data_inicio:
        query = query.filter(models.Event.data_inicio >= data_inicio)

    if data_fim:
        query = query.filter(models.Event.data_fim <= data_fim)

    if instructor_id:
        query = query.filter(models.Event.instructor_id == instructor_id)

    return query.offset(skip).limit(limit).all()


# =========================
# GET EVENT BY ID
# =========================

@router.get("/{event_id}", response_model=schemas.EventResponse)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")

    return event


# =========================
# UPDATE EVENT
# =========================

@router.put("/{event_id}", response_model=schemas.EventResponse)
def update_event(
    event_id: int,
    event_update: schemas.EventUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = exigir_instrutor(db, current_user)

    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")

    if event.instructor_id != instructor.id:
        raise HTTPException(
            status_code=403,
            detail="Você não tem permissão para atualizar este evento"
        )

    if event_update.titulo is not None:
        event.titulo = event_update.titulo

    if event_update.descricao is not None:
        event.descricao = event_update.descricao

    if event_update.data_inicio is not None:
        event.data_inicio = event_update.data_inicio

    if event_update.data_fim is not None:
        if event_update.data_inicio and event_update.data_fim <= event_update.data_inicio:
            raise HTTPException(
                status_code=400,
                detail="data_fim deve ser posterior à data_inicio"
            )
        event.data_fim = event_update.data_fim

    if event_update.local is not None:
        event.local = event_update.local

    if event_update.vagas is not None:
        event.vagas = event_update.vagas

    db.commit()
    db.refresh(event)

    return event


# =========================
# DELETE EVENT
# =========================

@router.delete("/{event_id}", status_code=204)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = exigir_instrutor(db, current_user)

    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")

    if event.instructor_id != instructor.id:
        raise HTTPException(
            status_code=403,
            detail="Você não tem permissão para deletar este evento"
        )

    db.delete(event)
    db.commit()

    return None

    
