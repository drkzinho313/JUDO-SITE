from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
import uvicorn

url: str = "https://uyjvpxctvbrqmvnryczo.supabase.co" 
key: str = "sb_publishable_icSbV88WJO-9p7dmgVyRQQ_e9FXP5QO" 
supabase: Client = create_client(url, key)

app = FastAPI(title="Sistema de Gestao de Judo API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AtletaSchema(BaseModel):
    nome: str
    nascimento: str
    peso: float
    genero: str
    faixa: str
    academia_id: int = 1

def buscar_categoria(data_nasc_str, peso, genero):
    try:
        ano_atual = 2026 
        ano_nascimento = int(data_nasc_str.split('-')[0])
        idade_comp = ano_atual - ano_nascimento

        classe_res = supabase.table("classes").select("*")\
            .lte("idade_min", idade_comp)\
            .gte("idade_max", idade_comp).execute()

        if not classe_res.data:
            return None, "Idade fora das classes permitidas."

        classe = classe_res.data[0]
        peso_res = supabase.table("categorias_peso").select("*")\
            .eq("classe_id", classe['id'])\
            .eq("genero", genero)\
            .gte("peso_max", peso)\
            .order("peso_max", desc=False).limit(1).execute()

        if not peso_res.data:
            return None, "Peso acima do limite da categoria."

        return {
            "cat_id": peso_res.data[0]['id'], 
            "classe_nome": classe['nome'],
            "cat_nome": peso_res.data[0]['nome_peso']
        }, None
    except Exception as e:
        return None, str(e)

@app.get("/inscritos")
async def listar_inscritos():
    try:
        query = supabase.table("inscricoes").select("""
            id,
            atletas ( id, nome_completo, faixa ),
            categorias_peso ( nome_peso, classe_id )
        """).execute()
        return query.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/atleta")
async def criar_atleta(atleta: AtletaSchema):
    info, erro = buscar_categoria(atleta.nascimento, atleta.peso, atleta.genero)
    if erro:
        raise HTTPException(status_code=400, detail=erro)

    try:
        res = supabase.table("atletas").insert({
            "nome_completo": atleta.nome,
            "nascimento": atleta.nascimento,
            "genero": atleta.genero,
            "faixa": atleta.faixa,
            "academia_id": atleta.academia_id
        }).execute()

        if res.data:
            atleta_id = res.data[0]['id']
            supabase.table("inscricoes").insert({
                "atleta_id": atleta_id,
                "categoria_id": info['cat_id']
            }).execute()
            return {"status": "sucesso", "atleta_id": atleta_id, "categoria": info}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro no cadastro: {e}")

@app.delete("/atleta/{atleta_id}")
async def deletar_atleta(atleta_id: int):
    try:
        supabase.table("inscricoes").delete().eq("atleta_id", atleta_id).execute()
        res = supabase.table("atletas").delete().eq("id", atleta_id).execute()
        
        if res.data:
            return {"status": "sucesso", "mensagem": f"Atleta {atleta_id} removido."}
        else:
            raise HTTPException(status_code=404, detail="Atleta nao encontrado.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)