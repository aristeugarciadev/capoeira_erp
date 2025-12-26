
import React, { useEffect, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { reportService, eventService } from '../services/api';

export const Dashboard: React.FC = () => {
    // Estado para exibir/ocultar formulário de evento
    const [showEventForm, setShowEventForm] = useState(false);
    const [eventForm, setEventForm] = useState({
      nome: '',
      data_inicio: '', // yyyy-mm-dd
      data_fim: '',    // yyyy-mm-dd
      hora: '',        // HH:mm
      local: ''
    });
    const [eventMsg, setEventMsg] = useState('');

    const handleEventFormChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      setEventForm({ ...eventForm, [e.target.name]: e.target.value });
    };

    const handleEventSubmit = async (e: React.FormEvent) => {
      e.preventDefault();
      setEventMsg('');
      try {
        // Montar datetime completo para data_inicio e data_fim
        const data_inicio = eventForm.data_inicio && eventForm.hora
          ? new Date(`${eventForm.data_inicio}T${eventForm.hora}:00`)
          : null;
        const data_fim = eventForm.data_fim && eventForm.hora
          ? new Date(`${eventForm.data_fim}T${eventForm.hora}:00`)
          : null;
        if (!data_inicio || !data_fim) {
          setEventMsg('Preencha data e hora corretamente.');
          return;
        }
        await eventService.create({
          nome: eventForm.nome,
          data_inicio: data_inicio.toISOString(),
          data_fim: data_fim.toISOString(),
          hora: eventForm.hora,
          local: eventForm.local
        });
        setEventMsg('Evento cadastrado com sucesso!');
        setEventForm({ nome: '', data_inicio: '', data_fim: '', hora: '', local: '' });
        setShowEventForm(false);
        loadStats();
        loadSchoolEvents();
      } catch (err) {
        setEventMsg('Erro ao cadastrar evento.');
      }
    };
  const { user, logout } = useAuth();
  const [stats, setStats] = useState<any>(null);
  const [schoolEvents, setSchoolEvents] = useState<any[]>([]);

  useEffect(() => {
    loadStats();
    loadSchoolEvents();
  }, []);

  const loadStats = async () => {
    try {
      if (["instrutor", "professor", "mestrando", "mestre"].includes(user?.tipo)) {
        const data = await reportService.getMyInstructorDashboard();
        setStats(data);
      } else {
        const data = await reportService.getMyDashboard();
        setStats(data);
      }
    } catch (error) {
      console.error('Erro ao carregar estatísticas:', error);
    }
  };

  const loadSchoolEvents = async () => {
    try {
      const events = await eventService.getAll();
      setSchoolEvents(events);
    } catch (error) {
      setSchoolEvents([]);
    }
  };

  if (!stats) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-2xl text-gray-600">Carregando...</div>
      </div>
    );
  }

  // Debug: mostrar eventos da escola recebidos
  if (["instrutor", "professor", "mestrando", "mestre"].includes(user?.tipo)) {
    console.log("[DEBUG] stats.proximos_eventos_escola:", stats?.proximos_eventos_escola);
    console.log("[DEBUG] schoolEvents:", schoolEvents);
    if (schoolEvents && schoolEvents.length > 0) {
      schoolEvents.forEach((evento, idx) => {
        console.log(`[DEBUG] Evento[${idx}]:`, evento);
      });
    }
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
          Dashboard {user?.tipo === 'aluno' ? 'do Aluno' : 'do Instrutor'}
        </h2>

        {/* Dashboard para instrutor, professor, mestrando, mestre */}
        {["instrutor", "professor", "mestrando", "mestre"].includes(user?.tipo) ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-lg shadow-lg col-span-2">
              <h3 className="text-2xl font-bold mb-2">👤 {stats.nome}</h3>
              {/* Links de ação para eventos */}
              <div className="mb-2">
                <button
                  className="mr-2 bg-green-600 text-white px-3 py-1 rounded"
                  onClick={() => setShowEventForm((v) => !v)}
                >
                  {showEventForm ? 'Fechar Cadastro de Evento' : 'Cadastrar Evento'}
                </button>
                <span className="mr-2 bg-yellow-500 text-white px-3 py-1 rounded">Atualizar Evento: /events/&#123;id&#125;</span>
                <span className="bg-red-600 text-white px-3 py-1 rounded">Deletar Evento: /events/&#123;id&#125;</span>
              </div>
              {showEventForm && (
                <form className="bg-gray-50 p-4 rounded shadow mb-4" onSubmit={handleEventSubmit}>
                  <div className="mb-2">
                    <label className="block text-sm font-medium">Nome do Evento</label>
                    <input type="text" name="nome" value={eventForm.nome} onChange={handleEventFormChange} className="w-full border rounded px-2 py-1" required />
                  </div>
                  <div className="mb-2">
                    <label className="block text-sm font-medium">Data Início</label>
                    <input type="date" name="data_inicio" value={eventForm.data_inicio} onChange={handleEventFormChange} className="w-full border rounded px-2 py-1" required />
                  </div>
                  <div className="mb-2">
                    <label className="block text-sm font-medium">Data Fim</label>
                    <input type="date" name="data_fim" value={eventForm.data_fim} onChange={handleEventFormChange} className="w-full border rounded px-2 py-1" required />
                  </div>
                  <div className="mb-2">
                    <label className="block text-sm font-medium">Hora</label>
                    <input type="time" name="hora" value={eventForm.hora} onChange={handleEventFormChange} className="w-full border rounded px-2 py-1" required />
                  </div>
                  <div className="mb-2">
                    <label className="block text-sm font-medium">Local (endereço completo)</label>
                    <input type="text" name="local" value={eventForm.local} onChange={handleEventFormChange} className="w-full border rounded px-2 py-1" required />
                  </div>
                  <button type="submit" className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700">Salvar Evento</button>
                  {eventMsg && <div className="mt-2 text-sm text-green-700">{eventMsg}</div>}
                </form>
              )}
              {/* Próximo evento do instrutor */}
              {stats.proximo_evento_instrutor && (
                <div className="mt-4">
                  <h4 className="text-lg font-semibold mb-1">Próximo Evento Meu</h4>
                  <p><strong>{stats.proximo_evento_instrutor.nome}</strong></p>
                  <p>Data: {stats.proximo_evento_instrutor.data_inicio ? new Date(stats.proximo_evento_instrutor.data_inicio).toLocaleDateString() : '-'}{stats.proximo_evento_instrutor.hora ? ' ' + stats.proximo_evento_instrutor.hora : ''}</p>
                  <p>Local: {stats.proximo_evento_instrutor.local}</p>
                </div>
              )}
              {/* Próximo evento da escola */}
              {stats.proximo_evento_escola && (
                <div className="mt-4">
                  <h4 className="text-lg font-semibold mb-1">Próximo Evento da Escola</h4>
                  <p><strong>{stats.proximo_evento_escola.nome}</strong></p>
                  <p>Data: {stats.proximo_evento_escola.data_inicio ? new Date(stats.proximo_evento_escola.data_inicio).toLocaleDateString() : '-'}{stats.proximo_evento_escola.hora ? ' ' + stats.proximo_evento_escola.hora : ''}</p>
                  <p>Local: {stats.proximo_evento_escola.local}</p>
                </div>
              )}
            </div>


            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">📅 Meus Eventos</h3>
              {(stats.proximos_eventos_instrutor && stats.proximos_eventos_instrutor.length > 0
                ? stats.proximos_eventos_instrutor
                : (stats.eventos && stats.eventos.length > 0 ? stats.eventos : [])
                ).length > 0 ? (
                <ul className="space-y-2">
                  {(stats.proximos_eventos_instrutor && stats.proximos_eventos_instrutor.length > 0
                    ? stats.proximos_eventos_instrutor
                    : (stats.eventos && stats.eventos.length > 0 ? stats.eventos : [])
                  ).map((evento: any, idx: number) => {
                    // Não mostrar o próximo evento já destacado acima
                    if (
                      stats.proximo_evento_instrutor &&
                      evento.id === stats.proximo_evento_instrutor.id
                    ) {
                      return null;
                    }
                    return (
                      <li key={idx} className="border-b pb-1">
                        <span className="font-bold">{evento.nome}</span>
                        <span className="text-gray-500"> (
                          {evento.data_inicio ? new Date(evento.data_inicio).toLocaleDateString() : '-'}
                          {evento.hora ? ' ' + evento.hora : ''}
                        )</span>
                        <span className="ml-2">{evento.local}</span>
                      </li>
                    );
                  })}
                </ul>
              ) : (
                <p className="text-gray-500">Nenhum evento encontrado</p>
              )}
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">📋 Alunos</h3>
              {stats.alunos && stats.alunos.length > 0 ? (
                <ul className="space-y-2">
                  {stats.alunos.map((aluno: any) => (
                    <li key={aluno.id} className="border-b pb-1">{aluno.nome} <span className="text-gray-500">({aluno.graduacao || 'Sem graduação'})</span></li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500">Nenhum aluno encontrado</p>
              )}
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">🏫 Eventos da Escola</h3>
              {schoolEvents && schoolEvents.length > 0 ? (
                <ul className="space-y-2">
                  {(() => {
                    // Filtra eventos futuros, ordena por data e remove duplicidade de nome
                    const eventosFuturos = schoolEvents
                      .filter((evento: any) => new Date(evento.data_inicio) >= new Date())
                      .sort((a: any, b: any) => new Date(a.data_inicio).getTime() - new Date(b.data_inicio).getTime());
                    const nomesVistos = new Set();
                    const eventosUnicos = [];
                    for (const evento of eventosFuturos) {
                      if (!nomesVistos.has(evento.nome)) {
                        nomesVistos.add(evento.nome);
                        eventosUnicos.push(evento);
                      }
                      if (eventosUnicos.length === 5) break;
                    }
                    return eventosUnicos.map((evento: any, idx: number) => (
                      <li key={idx} className="border-b pb-1">
                        {evento.nome} <span className="text-gray-500">(
                          {evento.data_inicio ? new Date(evento.data_inicio).toLocaleDateString() : '-'}
                          {evento.hora ? ' ' + evento.hora : ''}
                        )</span>
                        <span className="ml-2">{evento.local}</span>
                      </li>
                    ));
                  })()}
                </ul>
              ) : (
                <p className="text-gray-500">Nenhum evento encontrado</p>
              )}
            </div>
          </div>
        ) : (
          // ...existing code for aluno...
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-lg shadow-lg col-span-2">
              <h3 className="text-2xl font-bold mb-2">👤 {stats.nome}</h3>
              <p className="text-lg text-gray-700 mb-1">Graduação: <span className="font-semibold">{stats.graduacao || 'Não definida'}</span></p>
              <p className="text-lg text-gray-700 mb-1">Professor: <span className="font-semibold">{stats.professor || 'Não definido'}</span></p>
              <p className="text-lg text-gray-700 mb-1">Frequência: <span className="font-semibold">{stats.frequencia}%</span></p>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">📅 Próximo Evento do Professor</h3>
              {stats.proximo_evento_professor ? (
                <>
                  <p className="text-xl font-bold">{stats.proximo_evento_professor.nome}</p>
                  <p className="text-gray-600">{stats.proximo_evento_professor.data_inicio ? new Date(stats.proximo_evento_professor.data_inicio).toLocaleDateString() : '-'}{stats.proximo_evento_professor.hora ? ' ' + stats.proximo_evento_professor.hora : ''}</p>
                  <p className="text-gray-600">Local: {stats.proximo_evento_professor.local || 'Não informado'}</p>
                </>
              ) : (
                <p className="text-gray-500">Nenhum evento encontrado</p>
              )}
            </div>

            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">🏫 Próximos Eventos da Escola</h3>
              {stats.proximos_eventos_escola && stats.proximos_eventos_escola.length > 0 ? (
                <ul className="space-y-2">
                  {(() => {
                    // Filtra eventos futuros, ordena por data e remove duplicidade de nome
                    const eventosFuturos = stats.proximos_eventos_escola
                      .filter((evento: any) => new Date(evento.data_inicio || evento.data) >= new Date())
                      .sort((a: any, b: any) => new Date((a.data_inicio || a.data)).getTime() - new Date((b.data_inicio || b.data)).getTime());
                    const nomesVistos = new Set();
                    const eventosUnicos = [];
                    for (const evento of eventosFuturos) {
                      if (!nomesVistos.has(evento.nome)) {
                        nomesVistos.add(evento.nome);
                        eventosUnicos.push(evento);
                      }
                      if (eventosUnicos.length === 5) break;
                    }
                    return eventosUnicos.map((evento: any, idx: number) => (
                      <li key={idx} className="border-b pb-1">
                        <span className="font-bold">{evento.nome}</span>
                        <span className="text-gray-500"> (
                          {evento.data_inicio ? new Date(evento.data_inicio).toLocaleDateString() : (evento.data ? new Date(evento.data).toLocaleDateString() : '-')}
                          {evento.hora ? ' ' + evento.hora : ''}
                        )</span>
                        <span className="ml-2">{evento.local}</span>
                      </li>
                    ));
                  })()}
                </ul>
              ) : (
                <p className="text-gray-500">Nenhum evento encontrado</p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
