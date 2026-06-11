import sqlite3
import pandas as pd
import time
from transform import criar_tabela_por_ano, historico_total, atualizar_2026

if __name__ == "__main__":
    try:
        # Criar ou atualizar as tabelas de resultados para os anos de 2015 a 2025
        #anos_para_processar = list(range(2015, 2026))
        #historico_total(anos_para_processar)

        # Atualizar os resultados de 2026 (rodadas novas que aparecerem na API)
        atualizar_2026()
    except Exception as e:
        print(f"[main] Erro durante execução: {e}")
    