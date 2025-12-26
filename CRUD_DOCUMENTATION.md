# CRUD Completo - ERP Capoeira

## 📋 Resumo de Endpoints

### 🔐 Autenticação (`/auth`)
- `POST /auth/register` - Cadastrar novo usuário
- `POST /auth/login` - Login (retorna JWT)
- `GET /auth/me` - Dados do usuário autenticado

### 👨‍🎓 Alunos (`/students`)
- `POST /students/` - Criar aluno
- `GET /students/` - Listar alunos (com filtros e paginação)
- `GET /students/{student_id}` - Buscar aluno por ID
- `PUT /students/{student_id}` - Atualizar aluno
- `DELETE /students/{student_id}` - Deletar aluno
- `GET /students/me/profile` - Perfil do aluno autenticado

### 👨‍🏫 Instrutores (`/instructors`)
- `POST /instructors/` - Criar instrutor
- `GET /instructors/` - Listar instrutores (com filtros e paginação)
- `GET /instructors/{instructor_id}` - Buscar instrutor por ID
- `GET /instructors/{instructor_id}/students` - Alunos do instrutor
- `GET /instructors/{instructor_id}/events` - Eventos do instrutor
- `PUT /instructors/{instructor_id}` - Atualizar instrutor
- `DELETE /instructors/{instructor_id}` - Deletar instrutor
- `GET /instructors/me/profile` - Perfil do instrutor autenticado

### 📅 Eventos (`/events`)
- `POST /events/` - Criar evento
- `GET /events/` - Listar eventos (com filtros e paginação)
- `GET /events/{event_id}` - Buscar evento por ID
- `PUT /events/{event_id}` - Atualizar evento
- `DELETE /events/{event_id}` - Deletar evento

---

## 📖 Documentação Detalhada

### 1. Alunos

#### Criar Aluno
```http
POST /students/?user_id=1
Authorization: Bearer {token}
Content-Type: application/json

{
  "graduacao": "Branca",
  "instructor_id": 1  // opcional
}
```

#### Listar Alunos (com filtros)
```http
GET /students/?skip=0&limit=10&graduacao=Branca&instructor_id=1
Authorization: Bearer {token}
```

**Parâmetros de query:**
- `skip` - Paginação (padrão: 0)
- `limit` - Limite por página (padrão: 100, máx: 100)
- `graduacao` - Filtrar por graduação (busca parcial)
- `instructor_id` - Filtrar por instrutor

#### Buscar Aluno
```http
GET /students/1
Authorization: Bearer {token}
```

#### Atualizar Aluno
```http
PUT /students/1
Authorization: Bearer {token}
Content-Type: application/json

{
  "graduacao": "Amarela",
  "instructor_id": 2
}
```

#### Deletar Aluno
```http
DELETE /students/1
Authorization: Bearer {token}
```
**Obs:** Apenas instrutores podem deletar alunos

#### Meu Perfil de Aluno
```http
GET /students/me/profile
Authorization: Bearer {token}
```
**Obs:** Apenas usuários do tipo "aluno" podem acessar

---

### 2. Instrutores

#### Criar Instrutor
```http
POST /instructors/?user_id=2
Authorization: Bearer {token}
Content-Type: application/json

{
  "tipo": "professor"  // professor | mestrando | mestre
}
```

#### Listar Instrutores (com filtros)
```http
GET /instructors/?skip=0&limit=10&tipo=mestre
Authorization: Bearer {token}
```

**Parâmetros de query:**
- `skip` - Paginação
- `limit` - Limite por página
- `tipo` - Filtrar por tipo (professor, mestrando, mestre)

#### Buscar Instrutor
```http
GET /instructors/1
Authorization: Bearer {token}
```

#### Listar Alunos do Instrutor
```http
GET /instructors/1/students?skip=0&limit=10
Authorization: Bearer {token}
```

#### Listar Eventos do Instrutor
```http
GET /instructors/1/events?skip=0&limit=10
Authorization: Bearer {token}
```

#### Atualizar Instrutor
```http
PUT /instructors/1
Authorization: Bearer {token}
Content-Type: application/json

{
  "tipo": "mestre"
}
```
**Obs:** Apenas o próprio instrutor pode se atualizar

#### Deletar Instrutor
```http
DELETE /instructors/1
Authorization: Bearer {token}
```
**Obs:** Apenas o próprio instrutor pode se deletar

#### Meu Perfil de Instrutor
```http
GET /instructors/me/profile
Authorization: Bearer {token}
```
**Obs:** Apenas usuários do tipo "instrutor"

---

### 3. Eventos

#### Criar Evento
```http
POST /events/
Authorization: Bearer {token}
Content-Type: application/json

{
  "titulo": "Batizado 2024",
  "descricao": "Batizado e troca de cordas",
  "data_inicio": "2024-12-20T10:00:00",
  "data_fim": "2024-12-20T18:00:00",
  "local": "Ginásio Municipal"
}
```
**Obs:** Apenas instrutores podem criar eventos

#### Listar Eventos (com filtros)
```http
GET /events/?skip=0&limit=10&titulo=Batizado&local=Ginásio&instructor_id=1
Authorization: Bearer {token}
```

**Parâmetros de query:**
- `skip` - Paginação
- `limit` - Limite por página
- `titulo` - Filtrar por título (busca parcial)
- `local` - Filtrar por local (busca parcial)
- `data_inicio` - Eventos após esta data
- `data_fim` - Eventos antes desta data
- `instructor_id` - Filtrar por instrutor

#### Buscar Evento
```http
GET /events/1
Authorization: Bearer {token}
```

#### Atualizar Evento
```http
PUT /events/1
Authorization: Bearer {token}
Content-Type: application/json

{
  "titulo": "Batizado 2024 - ATUALIZADO",
  "local": "Novo local"
}
```
**Obs:** Apenas o instrutor criador pode atualizar

#### Deletar Evento
```http
DELETE /events/1
Authorization: Bearer {token}
```
**Obs:** Apenas o instrutor criador pode deletar

---

## 🔒 Regras de Permissão

### Alunos
- ✅ Podem ver seu próprio perfil
- ✅ Podem ver lista de alunos/instrutores/eventos
- ❌ Não podem deletar alunos
- ❌ Não podem criar/editar/deletar eventos

### Instrutores
- ✅ Podem criar eventos
- ✅ Podem editar/deletar seus próprios eventos
- ✅ Podem deletar alunos
- ✅ Podem ver alunos vinculados a eles
- ✅ Podem atualizar seu próprio perfil

---

## 📊 Paginação

Todos os endpoints de listagem suportam paginação:

```http
GET /students/?skip=0&limit=20
```

- `skip` - Número de registros a pular (offset)
- `limit` - Quantidade de registros por página (máximo: 100)

**Exemplo:**
- Página 1: `skip=0&limit=10`
- Página 2: `skip=10&limit=10`
- Página 3: `skip=20&limit=10`

---

## 🔍 Filtros

### Alunos
- `graduacao` - Busca parcial (ex: "Bran" encontra "Branca")
- `instructor_id` - ID exato do instrutor

### Instrutores
- `tipo` - Enum exato (professor, mestrando, mestre)

### Eventos
- `titulo` - Busca parcial
- `local` - Busca parcial
- `data_inicio` - Filtra eventos >= data
- `data_fim` - Filtra eventos <= data
- `instructor_id` - ID exato do instrutor

---

## ⚠️ Validações

### Eventos
- ✅ `data_fim` deve ser posterior a `data_inicio`
- ✅ Apenas instrutores podem criar
- ✅ Apenas o criador pode editar/deletar

### Alunos
- ✅ Usuário deve ser do tipo "aluno"
- ✅ Não pode ter perfil de aluno duplicado

### Instrutores
- ✅ Usuário deve ser do tipo "instrutor"
- ✅ Não pode ter perfil de instrutor duplicado
- ✅ Tipo deve ser: professor, mestrando ou mestre

---

## 🧪 Exemplo de Fluxo Completo

### 1. Registrar usuário aluno
```bash
POST /auth/register
{
  "nome": "João Silva",
  "email": "joao@example.com",
  "senha": "senha123",
  "tipo": "aluno",
  "graduacao": "Branca"
}
```

### 2. Login
```bash
POST /auth/login
{
  "username": "joao@example.com",
  "password": "senha123"
}
# Retorna: { "access_token": "eyJ...", "token_type": "bearer" }
```

### 3. Ver meu perfil
```bash
GET /auth/me
Authorization: Bearer eyJ...
```

### 4. Ver meu perfil de aluno
```bash
GET /students/me/profile
Authorization: Bearer eyJ...
```

### 5. Listar eventos disponíveis
```bash
GET /events/?skip=0&limit=10
Authorization: Bearer eyJ...
```
