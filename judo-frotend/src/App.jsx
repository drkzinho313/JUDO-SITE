import { useEffect, useState } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [inscritos, setInscritos] = useState([])
  const [form, setForm] = useState({ 
    nome: '', nascimento: '', peso: '', genero: 'Masculino', faixa: 'Branca' 
  })

  const buscarInscritos = async () => {
    try {
      const res = await axios.get('http://localhost:8000/inscritos')
      setInscritos(res.data)
    } catch (err) {
      console.error("Erro ao carregar lista", err)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await axios.post('http://localhost:8000/atleta', form)
      alert("Atleta cadastrado com sucesso")
      setForm({ nome: '', nascimento: '', peso: '', genero: 'Masculino', faixa: 'Branca' })
      buscarInscritos()
    } catch (err) {
      alert("Erro: " + (err.response?.data?.detail || "Erro no servidor"))
    }
  }

  const deletarAtleta = async (id) => {
    if (window.confirm("Deseja realmente remover este atleta?")) {
      try {
        await axios.delete(`http://localhost:8000/atleta/${id}`)
        buscarInscritos()
      } catch (err) {
        alert("Erro ao remover")
      }
    }
  }

  useEffect(() => {
    buscarInscritos()
  }, [])

  return (
    <div className="container">
      <header>
        <h1>Gestao de Judo</h1>
      </header>

      <section className="cadastro-section">
        <h2>Nova Inscricao</h2>
        <form onSubmit={handleSubmit} className="form-cadastro">
          <input type="text" placeholder="Nome Completo" value={form.nome} required
            onChange={e => setForm({...form, nome: e.target.value})} />
          
          <input type="date" value={form.nascimento} required
            onChange={e => setForm({...form, nascimento: e.target.value})} />
          
          <input type="number" step="0.1" placeholder="Peso (kg)" value={form.peso} required
            onChange={e => setForm({...form, peso: e.target.value})} />

          <select value={form.genero} onChange={e => setForm({...form, genero: e.target.value})}>
            <option value="Masculino">Masculino</option>
            <option value="Feminino">Feminino</option>
          </select>

          <select value={form.faixa} onChange={e => setForm({...form, faixa: e.target.value})}>
            <option value="Branca">Branca</option>
            <option value="Amarela">Amarela</option>
            <option value="Verde">Verde</option>
            <option value="Roxa">Roxa</option>
            <option value="Marrom">Marrom</option>
            <option value="Preta">Preta</option>
          </select>

          <button type="submit">Cadastrar</button>
        </form>
      </section>

      <section className="lista-section">
        <h2>Atletas Inscritos</h2>
        <div className="grid-atletas">
          {inscritos.map(item => (
            <div key={item.id} className="card-atleta">
              <div className="info">
                <h3>{item.atletas.nome_completo}</h3>
                <p>Faixa: {item.atletas.faixa}</p>
                <p className="tag-categoria">
                  {item.categorias_peso.nome_peso}
                </p>
                <button onClick={() => deletarAtleta(item.atletas.id)} className="btn-delete">
                  Remover
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}

export default App