import os
import traceback
from pathlib import Path

# Use a test sqlite DB for isolation
os.environ['DATABASE_URL'] = 'sqlite:///./test_capoeira.db'

from app.database import engine, SessionLocal, Base
from app.routes.auth_routes import register
from app.schemas import UserCreate, TipoUsuario
from app.models import User, Student, Instructor


def prepare_db():
    # Delete the old test DB if it exists
    db_file = Path('test_capoeira.db')
    if db_file.exists():
        db_file.unlink()
    Base.metadata.create_all(bind=engine)


def run_tests():
    prepare_db()
    db = SessionLocal()

    # Test data
    payloads = {
        "aluno": {
            "nome": "Aluno Teste",
            "email": "aluno@test.com",
            "tipo": TipoUsuario.aluno,
            "senha": "password123",
            "graduacao": "Corda Crua"
        },
        "instrutor": {
            "nome": "Instrutor Teste",
            "email": "instrutor@test.com",
            "tipo": TipoUsuario.instrutor,
            "senha": "password123",
        },
        "professor": {
            "nome": "Professor Teste",
            "email": "professor@test.com",
            "tipo": TipoUsuario.professor,
            "senha": "password123",
        },
        "mestrando": {
            "nome": "Mestrando Teste",
            "email": "mestrando@test.com",
            "tipo": TipoUsuario.mestrando,
            "senha": "password123",
        },
        "mestre": {
            "nome": "Mestre Teste",
            "email": "mestre@test.com",
            "tipo": TipoUsuario.mestre,
            "senha": "password123",
        }
    }

    print("--- Running Registration Tests ---")
    try:
        for name, payload in payloads.items():
            print(f"\n--- Registering {name.capitalize()} ---")
            user_create = UserCreate(**payload)
            register_result = register(user_create, db)
            print("OK:", register_result)

        # Verification
        print("\n--- Verifying created users in DB ---")

        # Verify Aluno
        aluno_db = db.query(User).filter(User.email == "aluno@test.com").first()
        if aluno_db:
            print(f"OK: Found Aluno in DB: {aluno_db.nome} ({aluno_db.email}) with tipo: {aluno_db.tipo}")
            student_details = db.query(Student).filter(Student.user_id == aluno_db.id).first()
            if student_details:
                print(f"OK: Found Student details: Graduacao - {student_details.graduacao}")
            else:
                print("FAIL: Could not find student details for Aluno")
        else:
            print("FAIL: Aluno not found in DB")

        # Verify Instructor-like users
        instructor_roles = ["instrutor", "professor", "mestrando", "mestre"]
        for role in instructor_roles:
            user_db = db.query(User).filter(User.email == f"{role}@test.com").first()
            if user_db:
                print(f"OK: Found {role.capitalize()} in DB: {user_db.nome} ({user_db.email}) with tipo: {user_db.tipo}")
                instructor_details = db.query(Instructor).filter(Instructor.user_id == user_db.id).first()
                if instructor_details:
                    print(f"OK: Found Instructor details for {role.capitalize()}")
                else:
                    print(f"FAIL: Could not find instructor details for {role.capitalize()}")
            else:
                print(f"FAIL: {role.capitalize()} not found in DB")


    except Exception:
        traceback.print_exc()
    finally:
        db.close()
        print("\n--- Tests Finished ---")


if __name__ == '__main__':
    run_tests()
