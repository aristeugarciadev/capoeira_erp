# 🚀 GUIA COMPLETO - Como Habilitar o Frontend

## ⚠️ Você está aqui: Node.js não instalado

Siga os passos abaixo:

---

## 📥 PASSO 1: Instalar Node.js

### Windows

1. **Baixe o Node.js**
   - Acesse: https://nodejs.org/
   - Clique em **"LTS"** (versão recomendada)
   - Baixe o instalador para Windows (.msi)

2. **Instale o Node.js**
   - Execute o instalador baixado
   - Clique em "Next" em todas as etapas
   - **IMPORTANTE**: Marque a opção "Add to PATH"
   - Clique em "Install"
   - Aguarde a instalação

3. **Verifique a instalação**
   - Abra um **NOVO terminal** (feche o antigo)
   - Execute:
   ```bash
   node --version
   npm --version
   ```
   - Deve mostrar as versões (ex: v20.10.0 e 10.2.3)

---

## 🎨 PASSO 2: Criar Arquivos Faltantes do Frontend

Alguns arquivos ainda precisam ser criados. Execute os comandos abaixo:

### 2.1 - Criar tsconfig.json
```bash
cd c:\Users\arist\OneDrive\capoeira_erp\frontend
```

Crie o arquivo `tsconfig.json` com este conteúdo:
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

### 2.2 - Criar tsconfig.node.json
```json
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
```

### 2.3 - Criar index.html
Crie na pasta `frontend/index.html`:
```html
<!DOCTYPE html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ERP Capoeira</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

### 2.4 - Criar postcss.config.js
```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

---

## 🔧 PASSO 3: Criar Componentes Principais

### 3.1 - Criar src/contexts/AuthContext.tsx

```typescript
import React, { createContext, useState, useContext, useEffect } from 'react';
import { authService, User } from '../services/api';

interface AuthContextData {
  user: User | null;
  token: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  loading: boolean;
}

const AuthContext = createContext<AuthContextData>({} as AuthContextData);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      loadUser();
    } else {
      setLoading(false);
    }
  }, [token]);

  const loadUser = async () => {
    try {
      const userData = await authService.getMe();
      setUser(userData);
    } catch (error) {
      logout();
    } finally {
      setLoading(false);
    }
  };

  const login = async (username: string, password: string) => {
    const data = await authService.login({ username, password });
    localStorage.setItem('token', data.access_token);
    setToken(data.access_token);
    await loadUser();
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
```

### 3.2 - Criar src/pages/Login.tsx

```typescript
import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

export const Login: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (error) {
      setError('Email ou senha inválidos');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-red-500 to-orange-600 flex items-center justify-center p-4">
      <div className="bg-white p-8 rounded-lg shadow-2xl w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            🥋 ERP Capoeira
          </h1>
          <p className="text-gray-600">Sistema de Gestão</p>
        </div>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent outline-none"
              placeholder="seu@email.com"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Senha
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent outline-none"
              placeholder="••••••••"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-red-600 text-white py-3 rounded-lg hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium transition-colors"
          >
            {loading ? 'Entrando...' : 'Entrar'}
          </button>
        </form>

        <p className="text-center mt-6 text-sm text-gray-600">
          Não tem conta?{' '}
          <a href="/register" className="text-red-600 hover:underline font-medium">
            Cadastre-se
          </a>
        </p>
      </div>
    </div>
  );
};
```

### 3.3 - Criar src/pages/Dashboard.tsx

```typescript
import React, { useEffect, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { reportService } from '../services/api';

export const Dashboard: React.FC = () => {
  const { user, logout } = useAuth();
  const [stats, setStats] = useState<any>(null);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      if (user?.tipo === 'instrutor') {
        const data = await reportService.getDashboard();
        setStats(data);
      } else {
        const data = await reportService.getMyStatistics();
        setStats(data);
      }
    } catch (error) {
      console.error('Erro ao carregar estatísticas:', error);
    }
  };

  if (!stats) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-2xl text-gray-600">Carregando...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-800">
            🥋 ERP Capoeira
          </h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-600">
              Olá, <strong>{user?.nome}</strong>
            </span>
            <button
              onClick={logout}
              className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
            >
              Sair
            </button>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 py-8">
        <h2 className="text-3xl font-bold mb-6">
          Dashboard {user?.tipo === 'instrutor' ? 'do Instrutor' : 'do Aluno'}
        </h2>

        {user?.tipo === 'instrutor' ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm">Total de Alunos</p>
                  <p className="text-4xl font-bold mt-2">{stats.students?.total || 0}</p>
                </div>
                <div className="text-4xl">👨‍🎓</div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm">Eventos Futuros</p>
                  <p className="text-4xl font-bold mt-2">{stats.events?.upcoming || 0}</p>
                </div>
                <div className="text-4xl">📅</div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm">Receita Total</p>
                  <p className="text-3xl font-bold mt-2 text-green-600">
                    R$ {stats.payments?.total_revenue?.toFixed(2) || '0.00'}
                  </p>
                </div>
                <div className="text-4xl">💰</div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm">Pag. Pendentes</p>
                  <p className="text-4xl font-bold mt-2">{stats.payments?.pending_count || 0}</p>
                </div>
                <div className="text-4xl">⏳</div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm">Atrasados</p>
                  <p className="text-4xl font-bold mt-2 text-red-600">
                    {stats.payments?.overdue_count || 0}
                  </p>
                </div>
                <div className="text-4xl">⚠️</div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm">A Receber</p>
                  <p className="text-3xl font-bold mt-2 text-orange-600">
                    R$ {stats.payments?.pending_revenue?.toFixed(2) || '0.00'}
                  </p>
                </div>
                <div className="text-4xl">💳</div>
              </div>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">📝 Minhas Inscrições</h3>
              <p className="text-5xl font-bold">{stats.enrollments?.total || 0}</p>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">✅ Frequência</h3>
              <p className="text-5xl font-bold text-green-600">
                {stats.attendance?.rate || 0}%
              </p>
              <p className="text-sm text-gray-500 mt-2">
                {stats.attendance?.attended || 0} de {stats.attendance?.total_events || 0} eventos
              </p>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">💰 Pagamentos Pendentes</h3>
              <p className="text-4xl font-bold text-orange-600">
                {stats.payments?.pending_count || 0}
              </p>
              <p className="text-xl text-gray-600 mt-2">
                Total: R$ {stats.payments?.total_debt?.toFixed(2) || '0.00'}
              </p>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">🎓 Graduação Atual</h3>
              <p className="text-3xl font-bold">{stats.graduations?.current || 'Não definida'}</p>
              <p className="text-sm text-gray-500 mt-2">
                {stats.graduations?.total_changes || 0} mudanças registradas
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
```

### 3.4 - Criar src/main.tsx

```typescript
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

### 3.5 - Criar src/App.tsx

```typescript
import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';

const PrivateRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { token, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-2xl text-gray-600">Carregando...</div>
      </div>
    );
  }
  
  return token ? <>{children}</> : <Navigate to="/login" />;
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/dashboard"
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            }
          />
          <Route path="/" element={<Navigate to="/dashboard" />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
```

---

## 🚀 PASSO 4: Instalar Dependências

Abra o terminal na pasta do frontend:

```bash
cd c:\Users\arist\OneDrive\capoeira_erp\frontend
npm install
```

Aguarde a instalação (pode demorar alguns minutos).

---

## ▶️ PASSO 5: Executar o Sistema

### Terminal 1 - Backend
```bash
cd c:\Users\arist\OneDrive\capoeira_erp
del capoeira.db
python -m uvicorn app.main:app --reload
```

Aguarde aparecer: `Application startup complete`

### Terminal 2 - Frontend  
```bash
cd c:\Users\arist\OneDrive\capoeira_erp\frontend
npm run dev
```

Aguarde aparecer: `Local: http://localhost:5173/`

---

## 🌐 PASSO 6: Acessar o Sistema

Abra no navegador: **http://localhost:5173**

### Testar o Login

**Primeiro, crie um usuário via backend:**

Acesse: http://localhost:8000/docs

1. Abra `POST /auth/register`
2. Clique em "Try it out"
3. Cole:
```json
{
  "nome": "Mestre João",
  "email": "joao@test.com",
  "senha": "123456",
  "tipo": "instrutor",
  "tipo_instrutor": "mestre"
}
```
4. Clique em "Execute"

**Depois faça login no frontend:**
- Email: `joao@test.com`
- Senha: `123456`

---

## ✅ CHECKLIST

- [ ] Node.js instalado
- [ ] Todos os arquivos criados
- [ ] `npm install` executado
- [ ] Backend rodando (porta 8000)
- [ ] Frontend rodando (porta 5173)
- [ ] Usuário criado
- [ ] Login funcionando
- [ ] Dashboard carregando

---

## 🆘 Problemas Comuns

### "npm não é reconhecido"
- Reinicie o terminal após instalar Node.js
- Ou reinicie o computador

### "Module not found"
- Execute: `npm install`

### "Port 5173 already in use"
- Mate o processo: `taskkill /F /IM node.exe`
- Tente novamente

### Backend não conecta
- Verifique se está rodando em http://localhost:8000
- Teste acessando http://localhost:8000/docs

---

## 🎉 Pronto!

Agora você tem um sistema completo funcionando com:
- ✅ Backend FastAPI
- ✅ Frontend React moderno
- ✅ Dashboard com estatísticas
- ✅ Autenticação funcional
- ✅ Design profissional

**Divirta-se explorando o sistema!** 🥋
