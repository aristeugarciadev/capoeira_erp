from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import UserCreate, UserResponse, TipoUsuario
from app.models import User, Student, Instructor
from app.database import get_db
from app.security import get_password_hash

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    # =========================
    # Verifica email duplicado
    # =========================
    email_exists = db.query(User).filter(User.email == user.email).first()
    if email_exists:
        raise HTTPException(
            status_code=400,
            detail="Email já cadastrado"
        )

    # =========================
    # Cria usuário
    # =========================
    db_user = User(
        nome=user.nome,
        email=user.email,
        tipo=user.tipo,
        senha_hash=get_password_hash(user.senha)
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # =========================
    # Regras por tipo
    # =========================

    if user.tipo == TipoUsuario.aluno:
        if not user.graduacao:
            raise HTTPException(
                status_code=400,
                detail="Aluno precisa de graduação"
            )

        student = Student(
            user_id=db_user.id,
            graduacao=user.graduacao
        )
        db.add(student)

    elif user.tipo == TipoUsuario.instrutor:
        if not user.tipo_instrutor:
            raise HTTPException(
                status_code=400,
                detail="Instrutor precisa de tipo_instrutor"
            )

        instructor = Instructor(
            user_id=db_user.id,
            tipo=user.tipo_instrutor
        )
        db.add(instructor)

    # =========================
    # Finaliza transação
    # =========================
    db.commit()

    return db_user
