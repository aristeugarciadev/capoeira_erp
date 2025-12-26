


# Imports únicos e router único
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import Dict, Any
from datetime import datetime, timezone, timedelta
from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models

router = APIRouter(prefix="/reports", tags=["Relatórios"])



# --- FIM DAS OUTRAS ROTAS ---

# Dashboard para instrutor, professor, mestrando e mestre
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
    # Próximos 5 eventos do instrutor, ordenados por data
    proximos_eventos_instrutor = db.query(models.Event).filter(
        models.Event.instructor_id == instructor.id,
        models.Event.data_inicio >= datetime.utcnow()
    ).order_by(models.Event.data_inicio.asc()).limit(5).all()
    lista_proximos_eventos_instrutor = [
        {
            "id": evento.id,
            "nome": evento.nome,
            "data_inicio": evento.data_inicio,
            "hora": evento.hora,
            "local": evento.local
        }
        for evento in proximos_eventos_instrutor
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
            "data": proximo_evento_instrutor.data_inicio,
            "local": proximo_evento_instrutor.local
        }
    # Próximos 5 eventos da escola (sem instrutor), ordenados por data
    proximos_eventos_escola = db.query(models.Event).filter(
        models.Event.instructor_id == None,
        models.Event.data_inicio >= datetime.utcnow()
    ).order_by(models.Event.data_inicio.asc()).limit(5).all()
    lista_proximos_eventos_escola = [
        {
            "id": evento.id,
            "nome": evento.nome,
            "data_inicio": evento.data_inicio,
            "hora": evento.hora,
            "local": evento.local
        }
        for evento in proximos_eventos_escola
    ]
    return {
        "nome": nome,
        "alunos": lista_alunos,
        "proximos_eventos_instrutor": lista_proximos_eventos_instrutor,
        "proximos_eventos_escola": lista_proximos_eventos_escola,
        "links_eventos": links_eventos,
        "proximo_evento_instrutor": proximo_evento_instrutor_dict
    }

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import Dict, Any
from datetime import datetime, timezone, timedelta

from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models

router = APIRouter(prefix="/reports", tags=["Relatórios"])


@router.get("/my-dashboard")
def my_dashboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos podem acessar este dashboard")

    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")

    # Nome e graduação
    nome = current_user.nome
    graduacao = student.graduacao

    # Professor
    professor_nome = None
    if student.instructor_id:
        instrutor = db.query(models.Instructor).filter(models.Instructor.id == student.instructor_id).first()
        if instrutor:
            prof_user = db.query(models.User).filter(models.User.id == instrutor.user_id).first()
            if prof_user:
                professor_nome = prof_user.nome

    # Frequência de aula
    total_aulas = db.query(models.Attendance).filter(models.Attendance.student_id == student.id).count()
    presencas = db.query(models.Attendance).filter(models.Attendance.student_id == student.id, models.Attendance.present == True).count()
    frequencia = round((presencas / total_aulas) * 100, 2) if total_aulas > 0 else 0.0

    # Próximo evento do professor
    proximo_evento_prof = None
    if student.instructor_id:
        proximo_evento_prof = db.query(models.Event).filter(
            models.Event.instructor_id == student.instructor_id,
            models.Event.data_inicio > datetime.now()
        ).order_by(models.Event.data_inicio.asc()).first()
        if proximo_evento_prof:
            proximo_evento_prof = {
                "nome": proximo_evento_prof.nome,
                "data": proximo_evento_prof.data_inicio,
                "local": proximo_evento_prof.local
            }


    # Próximos 5 eventos da escola (qualquer instrutor)
    proximos_eventos_escola = db.query(models.Event).filter(
        models.Event.data_inicio > datetime.now()
    ).order_by(models.Event.data_inicio.asc()).limit(5).all()
    lista_proximos_eventos_escola = [
        {
            "nome": evento.nome,
            "data": evento.data_inicio,
            "hora": evento.hora,
            "local": evento.local
        }
        for evento in proximos_eventos_escola
    ]

    return {
        "nome": nome,
        "graduacao": graduacao,
        "professor": professor_nome,
        "frequencia": frequencia,
        "proximo_evento_professor": proximo_evento_prof,
        "proximos_eventos_escola": lista_proximos_eventos_escola
    }


@router.get("/dashboard")
def dashboard_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem acessar relatórios")
    
    total_students = db.query(func.count(models.Student.id)).scalar()
    total_events = db.query(func.count(models.Event.id)).scalar()
    
    now = datetime.now(timezone.utc)
    upcoming_events = db.query(func.count(models.Event.id)).filter(
        models.Event.data_inicio > now
    ).scalar()
    
    pending_payments = db.query(func.count(models.Payment.id)).filter(
        models.Payment.status == "pendente"
    ).scalar()
    
    overdue_payments = db.query(func.count(models.Payment.id)).filter(
        models.Payment.status == "pendente",
        models.Payment.data_vencimento < now
    ).scalar()
    
    total_revenue = db.query(func.sum(models.Payment.valor)).filter(
        models.Payment.status == "pago"
    ).scalar() or 0
    
    pending_revenue = db.query(func.sum(models.Payment.valor)).filter(
        models.Payment.status == "pendente"
    ).scalar() or 0
    
    return {
        "students": {
            "total": total_students
        },
        "events": {
            "total": total_events,
            "upcoming": upcoming_events
        },
        "payments": {
            "pending_count": pending_payments,
            "overdue_count": overdue_payments,
            "total_revenue": total_revenue,
            "pending_revenue": pending_revenue
        }
    }


@router.get("/students-by-graduation")
def students_by_graduation(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem acessar relatórios")
    
    results = db.query(
        models.Student.graduacao,
        func.count(models.Student.id).label('count')
    ).group_by(models.Student.graduacao).all()
    
    return {
        "data": [{"graduacao": r[0], "count": r[1]} for r in results]
    }


@router.get("/attendance-rate/student/{student_id}")
def student_attendance_rate(
    student_id: int,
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
            raise HTTPException(status_code=403, detail="Você só pode ver suas próprias estatísticas")
    
    total_attendance = db.query(func.count(models.Attendance.id)).filter(
        models.Attendance.student_id == student_id
    ).scalar()
    
    present_count = db.query(func.count(models.Attendance.id)).filter(
        models.Attendance.student_id == student_id,
        models.Attendance.presente == True
    ).scalar()
    
    rate = (present_count / total_attendance * 100) if total_attendance > 0 else 0
    
    return {
        "student_id": student_id,
        "total_events": total_attendance,
        "attended": present_count,
        "missed": total_attendance - present_count,
        "attendance_rate": round(rate, 2)
    }


@router.get("/my-statistics")
def my_statistics(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "aluno":
        raise HTTPException(status_code=403, detail="Apenas alunos podem ver suas estatísticas")
    
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Perfil de aluno não encontrado")
    
    total_enrollments = db.query(func.count(models.EventEnrollment.id)).filter(
        models.EventEnrollment.student_id == student.id
    ).scalar()
    
    total_attendance = db.query(func.count(models.Attendance.id)).filter(
        models.Attendance.student_id == student.id
    ).scalar()
    
    present_count = db.query(func.count(models.Attendance.id)).filter(
        models.Attendance.student_id == student.id,
        models.Attendance.presente == True
    ).scalar()
    
    attendance_rate = (present_count / total_attendance * 100) if total_attendance > 0 else 0
    
    pending_payments = db.query(func.count(models.Payment.id)).filter(
        models.Payment.student_id == student.id,
        models.Payment.status == "pendente"
    ).scalar()
    
    total_debt = db.query(func.sum(models.Payment.valor)).filter(
        models.Payment.student_id == student.id,
        models.Payment.status == "pendente"
    ).scalar() or 0
    
    graduation_changes = db.query(func.count(models.GraduationHistory.id)).filter(
        models.GraduationHistory.student_id == student.id
    ).scalar()
    
    return {
        "enrollments": {
            "total": total_enrollments
        },
        "attendance": {
            "total_events": total_attendance,
            "attended": present_count,
            "missed": total_attendance - present_count,
            "rate": round(attendance_rate, 2)
        },
        "payments": {
            "pending_count": pending_payments,
            "total_debt": total_debt
        },
        "graduations": {
            "total_changes": graduation_changes,
            "current": student.graduacao
        }
    }


@router.get("/event/{event_id}/statistics")
def event_statistics(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    total_enrollments = db.query(func.count(models.EventEnrollment.id)).filter(
        models.EventEnrollment.event_id == event_id,
        models.EventEnrollment.status == "confirmado"
    ).scalar()
    
    total_attendance = db.query(func.count(models.Attendance.id)).filter(
        models.Attendance.event_id == event_id
    ).scalar()
    
    present_count = db.query(func.count(models.Attendance.id)).filter(
        models.Attendance.event_id == event_id,
        models.Attendance.presente == True
    ).scalar()
    
    attendance_rate = (present_count / total_attendance * 100) if total_attendance > 0 else 0
    
    vagas_disponiveis = None
    if event.vagas:
        vagas_disponiveis = event.vagas - total_enrollments
    
    return {
        "event_id": event_id,
        "event_title": event.titulo,
        "enrollments": {
            "total": total_enrollments,
            "vagas_total": event.vagas,
            "vagas_disponiveis": vagas_disponiveis
        },
        "attendance": {
            "registered": total_attendance,
            "present": present_count,
            "absent": total_attendance - present_count,
            "rate": round(attendance_rate, 2)
        }
    }


@router.get("/instructor/{instructor_id}/statistics")
def instructor_statistics(
    instructor_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.tipo != "instrutor":
        raise HTTPException(status_code=403, detail="Apenas instrutores podem acessar este relatório")
    
    instructor = db.query(models.Instructor).filter(models.Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    
    total_students = db.query(func.count(models.Student.id)).filter(
        models.Student.instructor_id == instructor_id
    ).scalar()
    
    total_events = db.query(func.count(models.Event.id)).filter(
        models.Event.instructor_id == instructor_id
    ).scalar()
    
    now = datetime.now(timezone.utc)
    upcoming_events = db.query(func.count(models.Event.id)).filter(
        models.Event.instructor_id == instructor_id,
        models.Event.data_inicio > now
    ).scalar()
    
    return {
        "instructor_id": instructor_id,
        "students": {
            "total": total_students
        },
        "events": {
            "total": total_events,
            "upcoming": upcoming_events
        }
    }
