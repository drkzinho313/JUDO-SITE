import os
from supabase import create_client, Client

url: str = "https://uyjvpxctvbrqmvnryczo.supabase.co" 
key: str = "sb_publishable_icSbV88WJO-9p7dmgVyRQQ_e9FXP5QO" 
supabase: Client = create_client(url, key)

def relatorio_inscritos():
    print("\n--- RELATORIO GERAL DE INSCRITOS ---")
    try:
        query = supabase.table("inscricoes").select("""
            id,
            atletas ( nome_completo, faixa ),
            categorias_peso ( nome_peso, classe_id )
        """).execute()
        
        if query.data:
            for item in query.data:
                atleta = item['atletas']['nome_completo']
                faixa = item['atletas']['faixa']
                cat_nome = item['categorias_peso']['nome_peso']
                print(f"{atleta} ({faixa}) -> {cat_nome}")
        else:
            print("Nenhuma inscricao encontrada.")
    except Exception as e:
        print(f"Erro ao gerar relatorio: {e}")

def remover_atleta(atleta_id):
    print(f"\n--- Removendo atleta ID: {atleta_id} ---")
    try:
        supabase.table("inscricoes").delete().eq("atleta_id", atleta_id).execute()
        res = supabase.table("atletas").delete().eq("id", atleta_id).execute()
        if res.data:
            print(f"Atleta {atleta_id} removido com sucesso.")
        else:
            print(f"Atleta com ID {atleta_id} nao encontrado.")
    except Exception as e:
        print(f"Erro ao remover: {e}")

if __name__ == "__main__":
    relatorio_inscritos()