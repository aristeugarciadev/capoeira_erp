# 🚀 Guia Rápido - ERP Capoeira v2.0

## Início Rápido (5 minutos)

### 1. Instale as dependências
```bash
pip install -r requirements.txt
```

### 2. Configure o ambiente
```bash
# Copie o arquivo de exemplo
copy .env.example .env

# IMPORTANTE: Altere a SECRET_KEY em produção!
```

### 3. Inicie o servidor
```bash
python -m uvicorn app.main:app --reload
```

### 4. Acesse a documentação
Abra no navegador: **http://127.0.0.1:8000/docs**

---

## 📱 Fluxo Básico de Uso

### Como Instrutor

#### 1. Cadastre-se
```http
POST /auth/register
{
  "nome": "Mestre João",
  "email": "joao@capoeira.com",
  "senha": "senha123",
  "tipo": "instrutor",
  "tipo_instrutor": "mestre"
}
```

#### 2. Faça Login
```http
POST /auth/login
{
  "username": "joao@capoeira.com",
  "password": "senha123"
}
# Copie o access_token retornado
```

#### 3. Crie um Evento
```http
POST /events/
Authorization: Bearer {seu_token}
{
  "titulo": "Batizado 2024",
  "descricao": "Evento anual de batizado e troca de cordas",
  "data_inicio": "2024-12-25T10:00:00",
  "data_fim": "2024-12-25T18:00:00",
  "local": "Ginásio Municipal",
  "vagas": 50
}
```

#### 4. Veja o Dashboard
```http
GET /reports/dashboard
Authorization: Bearer {seu_token}
```

### Como Aluno

#### 1. Cadastre-se
```http
POST /auth/register
{
  "nome": "Maria Silva",
  "email": "maria@example.com",
  "senha": "senha123",
  "tipo": "aluno",
  "graduacao": "Branca"
}
```

#### 2. Faça Login
```http
POST /auth/login
{
  "username": "maria@example.com",
  "password": "senha123"
}
```

#### 3. Veja Eventos Disponíveis
```http
GET /events/
Authorization: Bearer {seu_token}
```

#### 4. Inscreva-se em um Evento
```http
POST /enrollments/
Authorization: Bearer {seu_token}
{
  "event_id": 1
}
```

#### 5. Veja Suas Estatísticas
```http
GET /reports/my-statistics
Authorization: Bearer {seu_token}
```

---

## 🎯 Casos de Uso Principais

### 1. Gestão de Mensalidades

**Instrutor cria cobrança:**
```http
POST /payments/student/1
Authorization: Bearer {token_instrutor}
{
  "valor": 150.00,
  "data_vencimento": "2024-12-30T00:00:00",
  "tipo": "mensalidade",
  "descricao": "Mensalidade dezembro 2024"
}
```

**Aluno consulta:**
```http
GET /payments/my-payments
Authorization: Bearer {token_aluno}
```

**Instrutor marca como pago:**
```http
PUT /payments/1/pay
Authorization: Bearer {token_instrutor}
```

### 2. Controle de Presença

**Instrutor registra presença:**
```http
POST /attendance/event/1
Authorization: Bearer {token_instrutor}
{
  "student_id": 5,
  "presente": true,
  "observacoes": "Ótimo desempenho"
}
```

**Aluno consulta frequência:**
```http
GET /attendance/my-attendance
Authorization: Bearer {token_aluno}
```

**Ver taxa de presença:**
```http
GET /reports/attendance-rate/student/5
Authorization: Bearer {token}
```

### 3. Evolução de Graduação

**Instrutor registra mudança:**
```http
POST /graduation-history/student/5
Authorization: Bearer {token_instrutor}
{
  "graduacao_nova": "Amarela",
  "evento_batizado": "Batizado 2024",
  "observacoes": "Excelente evolução"
}
```

**Aluno vê histórico:**
```http
GET /graduation-history/my-history
Authorization: Bearer {token_aluno}
```

---

## 📊 Endpoints Mais Úteis

### Para Instrutores

| Endpoint | Descrição |
|----------|-----------|
| `GET /reports/dashboard` | Visão geral do sistema |
| `GET /reports/students-by-graduation` | Distribuição de graduações |
| `GET /payments/overdue` | Alunos inadimplentes |
| `GET /instructors/{id}/students` | Seus alunos |
| `GET /instructors/{id}/events` | Seus eventos |

### Para Alunos

| Endpoint | Descrição |
|----------|-----------|
| `GET /reports/my-statistics` | Suas estatísticas completas |
| `GET /payments/my-payments` | Suas mensalidades |
| `GET /enrollments/my-enrollments` | Eventos inscritos |
| `GET /attendance/my-attendance` | Sua frequência |
| `GET /graduation-history/my-history` | Sua evolução |

---

## 🔧 Filtros e Paginação

### Paginação
Todos os endpoints de listagem suportam:
```
?skip=0&limit=20
```

### Filtros de Eventos
```
GET /events/?titulo=Batizado&local=Ginásio&skip=0&limit=10
```

### Filtros de Alunos
```
GET /students/?graduacao=Branca&instructor_id=1
```

### Filtros de Pagamentos
```
GET /payments/student/5?status=pendente
```

---

## 🎨 Interface Swagger

A melhor forma de explorar a API é através do Swagger UI:

**http://127.0.0.1:8000/docs**

### Como usar:

1. Clique em "Authorize" no topo
2. Faça login em `/auth/login`
3. Copie o `access_token`
4. Cole no campo de autorização
5. Teste qualquer endpoint!

---

## 🔒 Dicas de Segurança

### Desenvolvimento
```env
SECRET_KEY=CAPOEIRA_SUPER_SECRET_CHANGE_IN_PRODUCTION
```

### Produção
```bash
# Gere uma chave segura
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Use no .env
SECRET_KEY=sua_chave_super_secreta_aqui
```

---

## 🐛 Solução de Problemas

### Erro 401 Unauthorized
- ✅ Verifique se fez login
- ✅ Copie o token completo
- ✅ Cole no campo "Authorization" com prefixo "Bearer "

### Erro 403 Forbidden
- ✅ Verifique se tem permissão (aluno vs instrutor)
- ✅ Alguns endpoints são exclusivos para instrutores

### Erro 422 Validation Error
- ✅ Verifique os campos obrigatórios
- ✅ Confirme os tipos de dados (int, string, datetime)
- ✅ Valide enums (tipo_instrutor, status, etc)

### Banco de dados corrompido
```bash
del capoeira.db
python -m uvicorn app.main:app --reload
```

---

## 📚 Documentação Completa

- **README.md** - Visão geral
- **CRUD_DOCUMENTATION.md** - Endpoints básicos
- **FASE3_COMPLETA.md** - Funcionalidades avançadas
- **CHANGELOG_FASE1.md** - Correções de segurança
- **CHANGELOG_CRUD.md** - Implementação CRUD

---

## 🎓 Glossário

- **Graduação**: Nível da corda do aluno (Branca, Amarela, Verde, etc)
- **Tipo Instrutor**: Professor, Mestrando ou Mestre
- **Batizado**: Evento onde alunos trocam de graduação
- **Inscrição**: Aluno se cadastra em um evento
- **Presença**: Registro de comparecimento em evento
- **Mensalidade**: Pagamento recorrente do aluno

---

## ⚡ Performance

### Otimizações Implementadas
- ✅ Índices em campos chave (email, id)
- ✅ Paginação padrão (100 registros)
- ✅ Queries otimizadas com SQLAlchemy
- ✅ Relacionamentos com lazy loading

### Limites
- Máximo por página: 100 registros
- Timeout padrão: 120 segundos

---

## 🎉 Próximos Passos

Agora que você tem o sistema rodando:

1. ✅ Crie alguns usuários de teste
2. ✅ Cadastre eventos
3. ✅ Teste inscrições
4. ✅ Registre presenças
5. ✅ Explore os relatórios
6. ✅ Veja o dashboard

**Boa gestão da sua academia!** 🥋
