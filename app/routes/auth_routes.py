from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import User, Student, Instructor
from ..schemas import UserCreate, TipoUsuario
from ..auth import verify_password, create_access_token, get_password_hash
from ..deps_auth import get_current_user

router = APIRouter()


@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    try:
        if db.query(User).filter(User.email.ilike(user.email)).first():
            raise HTTPException(status_code=400, detail="Email já cadastrado")

        new_user = User(
            nome=user.nome,
            apelido=user.apelido,
            email=user.email,
            senha=get_password_hash(user.senha),
            tipo=user.tipo
        )
        db.add(new_user)
        db.flush()  # Garante que new_user.id estará disponível

        # Se for qualquer tipo instrutor (instrutor, professor, mestrando, mestre), cria Instructor
        if user.tipo in [
            TipoUsuario.instrutor,
            TipoUsuario.professor,
            TipoUsuario.mestrando,
            TipoUsuario.mestre
        ]:
            instructor = Instructor(
                user_id=new_user.id,
                tipo=(user.tipo_instrutor.value if user.tipo_instrutor is not None else user.tipo.value)
            )
            db.add(instructor)

        if user.tipo == TipoUsuario.aluno:
            student = Student(
                user_id=new_user.id,
                graduacao=user.graduacao
            )
            db.add(student)

        db.commit()
        db.refresh(new_user)
        return {"message": "Usuário criado com sucesso"}
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao cadastrar usuário: {str(e)}")


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_password(form_data.password, user.senha):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha inválidos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Correção automática: cria registro na tabela instructors se não existir
    from ..models import Instructor
    if user.tipo in [TipoUsuario.instrutor, TipoUsuario.professor, TipoUsuario.mestrando, TipoUsuario.mestre]:
        instructor = db.query(Instructor).filter(Instructor.user_id == user.id).first()
        if not instructor:
            instructor = Instructor(user_id=user.id, tipo=user.tipo)
            db.add(instructor)
            db.commit()

    token = create_access_token({"sub": str(user.id)})

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.get("/me")
def read_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "nome": current_user.nome,
        "email": current_user.email,
        "tipo": current_user.tipo
    }