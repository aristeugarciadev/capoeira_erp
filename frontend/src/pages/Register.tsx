import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../services/api';

const Register = () => {
  const [nome, setNome] = useState('');
  const [email, setEmail] = useState('');
  const [senha, setSenha] = useState('');
  const [tipo, setTipo] = useState('aluno');
  const [graduacao, setGraduacao] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const navigate = useNavigate();

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (!nome || !email || !senha) {
      setError('Por favor, preencha todos os campos.');
      return;
    }

    try {
      await api.post('/auth/register', {
        nome,
        email,
        senha,
        tipo,
        graduacao: tipo === 'aluno' ? graduacao : undefined,
      });
      setSuccess('Cadastro realizado com sucesso! Você será redirecionado para o login.');
      setTimeout(() => {
        navigate('/login');
      }, 2000);
    } catch (err) {
      setError('Erro ao cadastrar. Verifique os dados e tente novamente.');
      console.error(err);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 flex flex-col justify-center items-center text-white">
      <div className="bg-gray-800 p-8 rounded-lg shadow-lg w-full max-w-md">
        <h2 className="text-3xl font-bold mb-6 text-center">Cadastro</h2>
        {error && <p className="bg-red-500 text-white p-3 rounded mb-4">{error}</p>}
        {success && <p className="bg-green-500 text-white p-3 rounded mb-4">{success}</p>}
        <form onSubmit={handleRegister}>
          <div className="mb-4">
            <label className="block text-gray-400 mb-2" htmlFor="nome">Nome</label>
            <input
              type="text"
              id="nome"
              value={nome}
              onChange={(e) => setNome(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded py-2 px-3 focus:outline-none focus:border-blue-500"
            />
          </div>
          <div className="mb-4">
            <label className="block text-gray-400 mb-2" htmlFor="email">Email</label>
            <input
              type="email"
              id="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded py-2 px-3 focus:outline-none focus:border-blue-500"
            />
          </div>
          <div className="mb-4">
            <label className="block text-gray-400 mb-2" htmlFor="senha">Senha</label>
            <input
              type="password"
              id="senha"
              value={senha}
              onChange={(e) => setSenha(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded py-2 px-3 focus:outline-none focus:border-blue-500"
            />
          </div>
          <div className="mb-4">
            <label className="block text-gray-400 mb-2" htmlFor="tipo">Tipo de Usuário</label>
            <select
              id="tipo"
              value={tipo}
              onChange={(e) => setTipo(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded py-2 px-3 focus:outline-none focus:border-blue-500"
            >
              <option value="aluno">Aluno</option>
              <option value="instrutor">Instrutor</option>
              <option value="professor">Professor</option>
              <option value="mestrando">Mestrando</option>
              <option value="mestre">Mestre</option>
            </select>
          </div>
          {tipo === 'aluno' && (
            <div className="mb-4">
              <label className="block text-gray-400 mb-2" htmlFor="graduacao">Graduação</label>
              <input
                type="text"
                id="graduacao"
                value={graduacao}
                onChange={(e) => setGraduacao(e.target.value)}
                className="w-full bg-gray-700 border border-gray-600 rounded py-2 px-3 focus:outline-none focus:border-blue-500"
              />
            </div>
          )}
          <button type="submit" className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded focus:outline-none focus:shadow-outline">
            Cadastrar
          </button>
        </form>
        <p className="text-center text-gray-400 mt-6">
          Já tem uma conta? <Link to="/login" className="text-blue-400 hover:underline">Faça login</Link>
        </p>
      </div>
    </div>
  );
};

export default Register;
