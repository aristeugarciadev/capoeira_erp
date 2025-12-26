from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

# =========================
# ENUMS
# =========================
class TipoUsuario(str, Enum):
    aluno = "aluno"
    instrutor = "instrutor"
    professor = "professor"
    mestrando = "mestrando"
    mestre = "mestre"

class TipoInstrutor(str, Enum):
    professor = "professor"
    mestrando = "mestrando"
    mestre = "mestre"

class StatusPagamento(str, Enum):
    pendente = "pendente"
    pago = "pago"
    atrasado = "atrasado"

class Faixa(str, Enum):
    branca = "branca"
    azul = "azul"
    roxa = "roxa"
    marrom = "marrom"
    preta = "preta"

# =========================
# USUÁRIO
# =========================
class UserBase(BaseModel):
    nome: str
    apelido: Optional[str] = None
    email: EmailStr
    tipo: TipoUsuario

class UserCreate(UserBase):
    senha: str
    graduacao: Optional[str] = None
    tipo_instrutor: Optional[TipoInstrutor] = None

class UserUpdate(BaseModel):
    nome: Optional[str]
    apelido: Optional[str] = None
    email: Optional[EmailStr]
    senha: Optional[str]
    tipo: Optional[TipoUsuario]

class UserResponse(UserBase):
    id: int
    model_config = {"from_attributes": True}

class UserLogin(BaseModel):
    email: EmailStr
    senha: str

# =========================
# STUDENT
# =========================
class StudentBase(BaseModel):
    nome: str
    email: EmailStr
    data_nascimento: Optional[datetime]

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    nome: Optional[str]
    email: Optional[EmailStr]
    data_nascimento: Optional[datetime]

class StudentResponse(StudentBase):
    id: int
    model_config = {"from_attributes": True}

# =========================
# INSTRUCTOR
# =========================
class InstructorBase(BaseModel):
    nome: str
    email: EmailStr
    tipo: TipoInstrutor

class InstructorCreate(InstructorBase):
    pass

class InstructorUpdate(BaseModel):
    nome: Optional[str]
    email: Optional[EmailStr]
    tipo: Optional[TipoInstrutor]

class InstructorResponse(InstructorBase):
    id: int
    model_config = {"from_attributes": True}

# =========================
# EVENT
# =========================
class EventBase(BaseModel):
    nome: str
    data_inicio: datetime
    data_fim: datetime
    hora: str
    local: Optional[str]

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    nome: Optional[str]
    data_inicio: Optional[datetime]
    data_fim: Optional[datetime]
    hora: Optional[str]
    local: Optional[str]

class EventResponse(EventBase):
    id: int
    instructor_id: Optional[int]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    model_config = {"from_attributes": True}

# =========================
# ENROLLMENT (MATRÍCULA)
# =========================
class EnrollmentBase(BaseModel):
    student_id: int
    event_id: int

class EnrollmentCreate(EnrollmentBase):
    pass

class EnrollmentUpdate(BaseModel):
    student_id: Optional[int]
    event_id: Optional[int]

class EnrollmentResponse(EnrollmentBase):
    id: int
    model_config = {"from_attributes": True}

# =========================
# ATTENDANCE (PRESENÇA)
# =========================
class AttendanceBase(BaseModel):
    student_id: int
    event_id: int
    presente: bool

class AttendanceCreate(AttendanceBase):
    pass

class AttendanceUpdate(BaseModel):
    presente: Optional[bool]

class AttendanceResponse(AttendanceBase):
    id: int
    model_config = {"from_attributes": True}

# =========================
# PAYMENT (PAGAMENTO)
# =========================
class PaymentBase(BaseModel):
    student_id: int
    valor: float
    status: StatusPagamento

class PaymentCreate(PaymentBase):
    pass

class PaymentUpdate(BaseModel):
    valor: Optional[float]
    status: Optional[StatusPagamento]

class PaymentResponse(PaymentBase):
    id: int
    model_config = {"from_attributes": True}

# =========================
# GRADUATION (GRADUAÇÃO)
# =========================
class GraduationBase(BaseModel):
    student_id: int
    faixa: Faixa
    data: datetime

class GraduationCreate(GraduationBase):
    pass

class GraduationUpdate(BaseModel):
    faixa: Optional[Faixa]
    data: Optional[datetime]

class GraduationResponse(GraduationBase):
    id: int
    model_config = {"from_attributes": True}

# aliases para compatibilidade com rotas antigas
GraduationHistoryCreate = GraduationCreate
GraduationHistoryResponse = GraduationResponse
