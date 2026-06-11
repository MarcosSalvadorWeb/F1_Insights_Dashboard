import sqlite3
import pandas as pd
import time
from extract import extract_resultados, extract_calendar

def criar_tabela_por_ano(ano):
    """
    Busca o calendário e os resultados de um ano, junta ambos (JOIN)
    e salva uma tabela única e completa no banco de dados.
    """
    conexao = sqlite3.connect("f1_dados.db")
    nome_tabela = f"resultados_{ano}"
    
    print(f"\n📦 [Iniciando] Criando tabela completa: {nome_tabela}")
    
    # 1. Busca o calendário do ano (Contém: season, round, raceName, date)
    df_calendario = extract_calendar(ano)
    if df_calendario.empty:
        print(f"❌ Não foi possível obter o calendário para o ano {ano}. Cancelando.")
        conexao.close()
        return

    total_rodadas = len(df_calendario)
    
    # 2. Loop para buscar os resultados de cada rodada
    todas_rodadas_resultados = []
    for rodada in range(1, total_rodadas + 1):
        df_corrida = extract_resultados(ano, rodada)
        if not df_corrida.empty:
            todas_rodadas_resultados.append(df_corrida)
        # Pequena pausa entre chamadas para evitar bursts
        time.sleep(0.12)
    # 3. Se encontramos resultados, fazemos o JOIN
    if todas_rodadas_resultados:
        # Junta todos os resultados de pilotos daquele ano em um "tabelão" de resultados
        df_resultados_ano = pd.concat(todas_rodadas_resultados, ignore_index=True)
        # Garantir que 'season' e 'round' estejam no mesmo tipo em ambos os dataframes
        for col in ['season', 'round']:
            if col in df_resultados_ano.columns:
                df_resultados_ano[col] = pd.to_numeric(df_resultados_ano[col], errors='coerce').fillna(0).astype(int)
            if col in df_calendario.columns:
                df_calendario[col] = pd.to_numeric(df_calendario[col], errors='coerce').fillna(ano if col == 'season' else 0).astype(int)

        # O PULO DO GATO: Fazendo o Merge (JOIN) usando 'season' e 'round' como chaves
        df_tabela_completa = pd.merge(
            df_resultados_ano,
            df_calendario[['season', 'round', 'raceName', 'date']], # Pegamos apenas as colunas que queremos do calendário
            on=['season', 'round'], # As colunas que existem em ambas as tabelas
            how='left' # Mantém todos os resultados e traz as infos do calendário correspondente
        )
        
        # 4. Salva a tabela final combinada no Banco de Dados
        try:
            df_tabela_completa.to_sql(nome_tabela, conexao, if_exists="replace", index=False)
            print(f"✅ Sucesso! Tabela '{nome_tabela}' gravada com {len(df_tabela_completa)} linhas (Resultados + Infos da Pista).")
        except Exception as e:
            print(f"[criar_tabela_por_ano] Erro ao gravar tabela {nome_tabela}: {e}")
    else:
        print(f"⚠️ Nenhum resultado de corrida encontrado para o ano {ano}.")
        
    conexao.close()
    
def historico_total(anos):
    """
    Cria ou atualiza as tabelas de resultados para os anos listados.
    """
    for ano in anos:
        print(f"🔄 Processando o ano {ano}...")
        criar_tabela_por_ano(ano)
        time.sleep(1)  # Pequena pausa para evitar sobrecarregar a API
    
def atualizar_2026():
    """
    Olha a última rodada existente na tabela 'resultados_2026'
    e insere apenas as novas rodadas que estão na API.
    """
    conexao = sqlite3.connect("f1_dados.db")
    cursor = conexao.cursor()
    nome_tabela = "resultados_2026"
    
    # 1. Descobrir qual a última rodada que já temos no banco
    try:
        cursor.execute(f"SELECT MAX(round) FROM {nome_tabela}")
        ultima_rodada_banco = cursor.fetchone()[0]
        if ultima_rodada_banco is None:
            ultima_rodada_banco = 0
    except sqlite3.OperationalError:
        # Se a tabela de 2026 ainda não existir, começamos da rodada 0
        ultima_rodada_banco = 0
        
    print(f"🔄 Última rodada registrada no banco para 2026: {ultima_rodada_banco}")
    
    # 2. Verificar quantas rodadas existem no calendário de 2026 atualmente
    df_calendario = extract_calendar(2026)
    total_rodadas_atual = len(df_calendario)
    
    # 3. Se o calendário tiver mais rodadas, vamos buscar apenas as novas
    if total_rodadas_atual > ultima_rodada_banco:
        rodada_inicial = ultima_rodada_banco + 1
        print(f"📥 Buscando novas rodadas na API: da {rodada_inicial} até a {total_rodadas_atual}...")
        
        for rodada in range(rodada_inicial, total_rodadas_atual + 1):
            df_corrida = extract_resultados(2026, rodada)
            
            if not df_corrida.empty:
                # Usamos 'append' para adicionar no final da tabela existente
                df_corrida.to_sql(nome_tabela, conexao, if_exists="append", index=False)
                print(f" ➕ Rodada {rodada} adicionada com sucesso!")
            else:
                print(f" ⏸️ Rodada {rodada} ainda não aconteceu ou não tem resultados na API.")
                break # Para o loop se encontrar uma corrida sem dados futuros
    else:
        print("🏁 A tabela de 2026 já está 100% atualizada com as rodadas disponíveis.")
        
    conexao.close()