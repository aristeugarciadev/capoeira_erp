# CHANGELOG - FASE 1: Correções Críticas

## ✅ Alterações Realizadas

### 1. Segurança - SECRET_KEY
**Antes:**
- SECRET_KEY hardcoded no código (`app/auth.py`)
- Risco: qualquer pessoa pode gerar tokens

**Depois:**
- ✅ Criado `app/config.py` com pydantic-settings
- ✅ SECRET_KEY movida para `.env`
- ✅ Criado `.env.example` como template
- ✅ Adicionado `.gitignore` para não commitar `.env`

**Arquivos alterados:**
- `app/auth.py` - Importa settings ao invés de constantes
- `app/database.py` - Usa DATABASE_URL do config
- `app/deps_auth.py` - Usa SECRET_KEY e ALGORITHM do config
- Criados: `app/config.py`, `.env`, `.env.example`, `.gitignore`

---

### 2. Gestão de Sessão do Banco de Dados
**Antes:**
```python
db = SessionLocal()
user = db.query(...)
db.close()  # ❌ Não garante fechamento em caso de erro
```

**Depois:**
```python
def get_current_user(token: str, db: Session = Depends(get_db)):
    # ✅ Sessão gerenciada pelo FastAPI (fecha automaticamente)
    user = db.query(...)
```

**Arquivo alterado:**
- `app/deps_auth.py` - Usa injeção de dependência

---

### 3. Validação de Tipos com Enums
**Antes:**
- `tipo: str` - Aceitava qualquer valor
- `tipo_instrutor: str` - Aceitava qualquer valor

**Depois:**
- ✅ `tipo: TipoUsuario` - Apenas "aluno" ou "instrutor"
- ✅ `tipo_instrutor: TipoInstrutor` - Apenas "professor", "mestrando" ou "mestre"
- ✅ Validações customizadas:
  - Aluno DEVE ter `graduacao`
  - Instrutor DEVE ter `tipo_instrutor`
  - Validação cruzada entre campos

**Arquivo alterado:**
- `app/schemas.py` - Adicionados Enums e validators

---

### 4. Validação de Datas
**Antes:**
- `data_fim` podia ser antes de `data_inicio`

**Depois:**
- ✅ `data_fim` deve ser posterior a `data_inicio`

**Arquivo alterado:**
- `app/schemas.py` - Validator em EventCreate

---

### 5. CORS Habilitado
**Antes:**
- Sem CORS - frontends não podiam acessar

**Depois:**
- ✅ CORS habilitado para todos os domínios
- ✅ Configurável para produção

**Arquivo alterado:**
- `app/main.py` - Middleware CORS

---

### 6. Deprecated datetime.utcnow()
**Antes:**
```python
datetime.utcnow()  # ⚠️ Deprecated
```

**Depois:**
```python
datetime.now(timezone.utc)  # ✅ Recomendado
```

**Arquivos alterados:**
- `app/auth.py` - create_access_token()
- `app/models.py` - User.created_at default

---

## 📦 Dependências Adicionadas

- `python-dotenv==1.0.0` - Para carregar .env
- `pydantic-settings==2.1.0` - Já estava, mas agora é usado

---

## 🎯 Resultado

### Antes:
❌ SECRET_KEY exposta
❌ Vazamento de conexões
❌ Aceita dados inválidos
❌ Sem CORS
❌ Usa código deprecated

### Depois:
✅ SECRET_KEY segura em .env
✅ Sessões gerenciadas corretamente
✅ Validação rigorosa de dados
✅ CORS habilitado
✅ Código atualizado

---

## 🚀 Como Usar

1. **Configure o ambiente:**
```bash
cp .env.example .env
# Edite .env e altere SECRET_KEY para produção
```

2. **Instale dependências:**
```bash
pip install -r requirements.txt
```

3. **Execute:**
```bash
uvicorn app.main:app --reload
```

4. **Teste:**
- Swagger: http://127.0.0.1:8000/docs
- Teste criar usuário com tipo inválido (deve dar erro 422)
- Teste criar evento com data_fim < data_inicio (deve dar erro)

---

## ⚠️ ATENÇÃO - PRODUÇÃO

Antes de colocar em produção:

1. ✅ Altere SECRET_KEY no .env (use gerador de chaves seguras)
2. ✅ Configure CORS para domínios específicos (não "*")
3. ✅ Use PostgreSQL ao invés de SQLite
4. ✅ Configure HTTPS
5. ✅ Adicione rate limiting
6. ✅ Configure logs adequados
