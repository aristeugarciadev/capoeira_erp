# ERP Capoeira v2.0

Sistema de gerenciamento **completo** para academias e grupos de Capoeira.

## 🎯 Funcionalidades

✅ **Sistema Completo Implementado:**
- ✅ CRUD de usuários (alunos e instrutores)
- ✅ CRUD de eventos
- ✅ **Inscrições em eventos** com controle de vagas
- ✅ **Controle de presença** em eventos
- ✅ **Sistema financeiro** (mensalidades e pagamentos)
- ✅ **Histórico de graduações**
- ✅ **Relatórios e estatísticas** avançados
- ✅ Dashboard administrativo
- ✅ Autenticação JWT
- ✅ Paginação e filtros
- ✅ Permissões por tipo de usuário

**54 endpoints ativos | 8 tabelas | 9 módulos**

## Instalação

1. Clone o repositório
2. Crie um ambiente virtual:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Configure as variáveis de ambiente:
- Copie `.env.example` para `.env`
- **IMPORTANTE**: Altere a `SECRET_KEY` em produção

5. Execute o servidor:
```bash
uvicorn app.main:app --reload
```

## Acesso

- API: http://127.0.0.1:8000
- Documentação Swagger: http://127.0.0.1:8000/docs
- Redoc: http://127.0.0.1:8000/redoc

## Estrutura do Projeto

```
capoeira_erp/
├── app/
│   ├── routes/
│   │   ├── auth_routes.py    # Rotas de autenticação
│   │   └── routes_events.py  # Rotas de eventos
│   ├── auth.py               # Funções de autenticação
│   ├── config.py             # Configurações (env)
│   ├── database.py           # Conexão com banco
│   ├── deps.py               # Dependências gerais
│   ├── deps_auth.py          # Dependências de auth
│   ├── models.py             # Modelos do banco
│   ├── schemas.py            # Schemas Pydantic
│   └── main.py               # App principal
├── .env                      # Variáveis de ambiente
├── .env.example              # Exemplo de variáveis
├── requirements.txt          # Dependências
└── README.md                 # Este arquivo
```

## Tipos de Usuário

### Aluno
- Campo obrigatório: `graduacao`
- Campos opcionais: -

### Instrutor
- Campo obrigatório: `tipo_instrutor` (professor, mestrando, mestre)
- Campos opcionais: -

## API Endpoints

### 🔐 Autenticação (3)
- `POST /auth/register` - Cadastrar usuário
- `POST /auth/login` - Login (retorna token JWT)
- `GET /auth/me` - Dados do usuário autenticado

### 👨‍🎓 Alunos (6)
- CRUD completo + filtros + paginação

### 👨‍🏫 Instrutores (8)
- CRUD completo + alunos vinculados + eventos

### 📅 Eventos (5)
- CRUD completo + filtros + controle de vagas

### 📝 Inscrições (4) - NOVO
- Inscrever-se em eventos
- Controle de vagas automático
- Listar inscrições

### ✅ Presença (6) - NOVO
- Registrar presença em eventos
- Histórico de frequência
- Estatísticas de presença

### 💰 Pagamentos (7) - NOVO
- Criar mensalidades
- Marcar como pago
- Relatório de inadimplentes
- Controle financeiro completo

### 🎓 Graduações (4) - NOVO
- Histórico de mudanças
- Vínculo com batizados
- Evolução do aluno

### 📊 Relatórios (6) - NOVO
- Dashboard geral
- Estatísticas por aluno
- Estatísticas por evento
- Taxa de presença
- Distribuição de graduações

**📖 Documentações detalhadas:**
- [CRUD Básico](CRUD_DOCUMENTATION.md)
- [Fase 3 Completa](FASE3_COMPLETA.md)

## Segurança

✅ Senhas com hash bcrypt
✅ Tokens JWT
✅ SECRET_KEY em variável de ambiente
✅ CORS configurado
✅ Validação de dados com Pydantic

## Variáveis de Ambiente

```env
SECRET_KEY=sua_chave_secreta_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=sqlite:///./capoeira.db
```

## 🚀 Próximas Funcionalidades (Backlog)

- [ ] Upload de fotos de perfil
- [ ] Notificações por email
- [ ] Exportação de relatórios (PDF, Excel)
- [ ] Sistema de comentários em eventos
- [ ] Chat entre alunos e instrutores
- [ ] App mobile (React Native)
- [ ] Integração com gateways de pagamento
- [ ] Sistema de certificados digitais

## Tecnologias

- **Framework**: FastAPI
- **ORM**: SQLAlchemy
- **Banco**: SQLite (dev) / PostgreSQL (prod)
- **Autenticação**: JWT
- **Validação**: Pydantic v2
