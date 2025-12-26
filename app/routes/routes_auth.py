from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .. import models, schemas
from ..auth import get_password_hash, verify_password, create_access_token
from ..deps import get_db

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):

    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    new_user = models.User(
        nome=user.nome,
        email=user.email,
        senha=get_password_hash(user.senha),
        tipo=user.tipo
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    if user.tipo == "instrutor":
        instructor = models.Instructor(
            user_id=new_user.id,
            tipo=user.tipo_instrutor
        )
        db.add(instructor)

    if user.tipo == "aluno":
        student = models.Student(
            user_id=new_user.id,
            graduacao=user.graduacao
        )
        db.add(student)

    db.commit()

    return {"message": "Usuário criado com sucesso"}


@router.post("/login")
def login(data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()

    if not user or not verify_password(data.senha, user.senha):
        raise HTTPException(status_code=401, detail="Credenciais inválidas")

    token = create_access_token({"sub": str(user.id), "tipo": user.tipo})

    return {"access_token": token, "token_type": "bearer"}
