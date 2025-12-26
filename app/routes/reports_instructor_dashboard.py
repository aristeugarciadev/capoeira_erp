from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models

router = APIRouter(prefix="/reports", tags=["Relatórios"])

@router.get("/my-instructor-dashboard")
def my_instructor_dashboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    instructor = db.query(models.Instructor).filter(models.Instructor.user_id == current_user.id).first()
    if not instructor:
        raise HTTPException(status_code=403, detail="Apenas usuários com perfil de instrutor podem acessar este dashboard")

    nome = current_user.nome
    alunos = db.query(models.Student).filter(models.Student.instructor_id == instructor.id).all()
    lista_alunos = [
        {
            "id": aluno.id,
            "nome": db.query(models.User).filter(models.User.id == aluno.user_id).first().nome if aluno.user_id else None,
            "graduacao": aluno.graduacao
        }
        for aluno in alunos
    ]
    eventos = db.query(models.Event).filter(models.Event.instructor_id == instructor.id).all()
    lista_eventos = [
        {
            "id": evento.id,
            "nome": evento.nome,
            "data_inicio": evento.data_inicio,
            "data_fim": evento.data_fim,
            "hora": evento.hora,
            "local": evento.local
        }
        for evento in eventos
    ]
    links_eventos = {
        "cadastrar_evento": "/events/",  # POST
        "deletar_evento": "/events/{id}",  # DELETE
        "atualizar_evento": "/events/{id}",  # PUT
    }
    proximo_evento_instrutor = (
        db.query(models.Event)
        .filter(models.Event.instructor_id == instructor.id, models.Event.data_inicio >= datetime.utcnow())
        .order_by(models.Event.data_inicio.asc())
        .first()
    )
    proximo_evento_instrutor_dict = None
    if proximo_evento_instrutor:
        proximo_evento_instrutor_dict = {
            "id": proximo_evento_instrutor.id,
            "nome": proximo_evento_instrutor.nome,
            "data_inicio": proximo_evento_instrutor.data_inicio,
            "data_fim": proximo_evento_instrutor.data_fim,
            "hora": proximo_evento_instrutor.hora,
            "local": proximo_evento_instrutor.local
        }
    proximo_evento_escola = (
        db.query(models.Event)
        .filter(models.Event.instructor_id == None, models.Event.data_inicio >= datetime.utcnow())
        .order_by(models.Event.data_inicio.asc())
        .first()
    )
    proximo_evento_escola_dict = None
    if proximo_evento_escola:
        proximo_evento_escola_dict = {
            "id": proximo_evento_escola.id,
            "nome": proximo_evento_escola.nome,
            "data_inicio": proximo_evento_escola.data_inicio,
            "data_fim": proximo_evento_escola.data_fim,
            "hora": proximo_evento_escola.hora,
            "local": proximo_evento_escola.local
        }
    return {
        "nome": nome,
        "alunos": lista_alunos,
        "eventos": lista_eventos,
        "links_eventos": links_eventos,
        "proximo_evento_instrutor": proximo_evento_instrutor_dict,
        "proximo_evento_escola": proximo_evento_escola_dict
    }
