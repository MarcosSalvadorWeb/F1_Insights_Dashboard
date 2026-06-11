import requests
from requests.exceptions import RequestException
import pandas as pd
from typing import Any
import time
from http import HTTPStatus


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _get_json_with_retries(url: str, context_id: Any, context: str = ""):
    """Faz requisição com retries exponenciais e throttling.

    Retorna o JSON decodificado ou None em caso de falha irreversível.
    """
    max_attempts = 5
    backoff = 1.0
    # status codes que aceitaremos como retryáveis (inclui 439 caso a API use)
    retry_statuses = {HTTPStatus.TOO_MANY_REQUESTS, HTTPStatus.SERVICE_UNAVAILABLE,
                      HTTPStatus.INTERNAL_SERVER_ERROR, HTTPStatus.BAD_GATEWAY,
                      HTTPStatus.GATEWAY_TIMEOUT, 439}

    for attempt in range(1, max_attempts + 1):
        try:
            resp = requests.get(url, timeout=15)
            # Se status OK -> parse e retorna
            if resp.status_code == 200:
                try:
                    data = resp.json()
                except ValueError as e:
                    print(f"[{context}] Erro ao decodificar JSON ({context_id}): {e}")
                    return None
                # pequeno sleep para evitar bursts
                time.sleep(0.12)
                return data

            # Retry para códigos conhecidos
            if resp.status_code in retry_statuses or 500 <= resp.status_code < 600:
                print(f"[{context}] Código {resp.status_code} ao buscar {context_id}, tentativa {attempt}/{max_attempts}. Retentando em {backoff}s...")
            else:
                print(f"[{context}] Código {resp.status_code} não retryável ao buscar {context_id}.")
                return None

        except RequestException as e:
            print(f"[{context}] Erro de conexão ao buscar {context_id} (tentativa {attempt}/{max_attempts}): {e}")

        # espera exponencial antes da próxima tentativa
        time.sleep(backoff)
        backoff *= 2

    print(f"[{context}] Falha após {max_attempts} tentativas ao buscar {context_id} ({url}).")
    return None


def extract_calendar(ano: int) -> pd.DataFrame:
    """Retorna o calendário do ano como DataFrame.

    Em caso de erro de rede ou de resposta inválida retorna DataFrame vazio.
    """
    url = f"http://api.jolpi.ca/ergast/f1/{ano}.json"

    dados_json = _get_json_with_retries(url, ano, context="calendar")
    if dados_json is None:
        return pd.DataFrame()

    races = (
        dados_json.get("MRData", {})
        .get("RaceTable", {})
        .get("Races", [])
    )

    if not races:
        print(f"[extract_calendar] Nenhuma corrida encontrada para o ano {ano}.")
        return pd.DataFrame()

    dados_limpos = []
    for corrida in races:
        season = _safe_int(corrida.get("season", ano), ano)
        rodada = _safe_int(corrida.get("round", 0), 0)
        corrida_info = {
            "season": season,
            "round": rodada,
            "raceName": corrida.get("raceName", ""),
            "date": corrida.get("date", "")
        }
        dados_limpos.append(corrida_info)

    df_corridas = pd.DataFrame(dados_limpos)
    return df_corridas


def extract_resultados(ano: int, rodada: int) -> pd.DataFrame:
    """Retorna os resultados de uma rodada como DataFrame.

    Em caso de erro retorna DataFrame vazio.
    """
    url_resultado = f"http://api.jolpi.ca/ergast/f1/{ano}/{rodada}/results.json"
    dados_json = _get_json_with_retries(url_resultado, f"{ano} r{rodada}", context="result")
    if dados_json is None:
        return pd.DataFrame()

    races = (
        dados_json.get("MRData", {})
        .get("RaceTable", {})
        .get("Races", [])
    )

    if not races:
        # Corrida ainda não ocorreu ou sem dados
        return pd.DataFrame()

    lista_resultados = races[0].get("Results", [])

    resultados_limpos = []
    for resultado in lista_resultados:
        try:
            position = _safe_int(resultado.get("position"), None)
            points = float(resultado.get("points", 0.0))
            driver = resultado.get("Driver", {})
            constructor = resultado.get("Constructor", {})

            info = {
                "season": _safe_int(ano, ano),
                "round": _safe_int(rodada, rodada),
                "position": position,
                "points": points,
                "driverId": driver.get("driverId", ""),
                "driverName": f"{driver.get('givenName','')} {driver.get('familyName','')}".strip(),
                "constructorId": constructor.get("constructorId", ""),
                "constructorName": constructor.get("name", ""),
                "status": resultado.get("status", "")
            }
            resultados_limpos.append(info)
        except Exception as e:
            print(f"[extract_resultados] Erro ao processar resultado ({ano} r{rodada}): {e}")
            continue

    return pd.DataFrame(resultados_limpos)


if __name__ == "__main__":
    # Pequeno teste de sanity
    print("Testando extração do calendário 2021 e resultados da rodada 1")
    df_calendar = extract_calendar(2021)
    print(df_calendar.head())

    df_resultados = extract_resultados(2021, 1)
    print(df_resultados.head())