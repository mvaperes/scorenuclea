"""
Cliente para a API SGS do BACEN (Sistema Gerenciador de Séries Temporais).
Série 432 = Taxa SELIC diária.
"""
import pandas as pd
import requests
from io import StringIO


BACEN_SGS_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{serie}/dados"


def fetch_selic_mensal(data_inicio="01/01/2019", data_fim=None):
    """
    Baixa a série da SELIC diária da API do BACEN e agrega para mensal.
    Retorna DataFrame com colunas: ano_mes, selic_media, selic_diff (var. mês a mês).
    """
    params = {"formato": "json"}
    if data_inicio:
        params["dataInicial"] = data_inicio
    if data_fim:
        params["dataFinal"] = data_fim

    try:
        resp = requests.get(BACEN_SGS_URL.format(serie=432), params=params, timeout=30)
        resp.raise_for_status()
        df = pd.DataFrame(resp.json())
        df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
        df["valor"] = df["valor"].astype(float)
    except Exception as e:
        print(f"[SELIC] Falha na API BACEN ({e}). Usando fallback estático.")
        return _fallback_selic()

    df["ano_mes"] = df["data"].dt.to_period("M").astype(str)
    mensal = df.groupby("ano_mes")["valor"].mean().reset_index()
    mensal.columns = ["ano_mes", "selic_media"]
    mensal["selic_diff"] = mensal["selic_media"].diff().fillna(0)
    return mensal


def _fallback_selic():
    """Dados estáticos de fallback (caso a API esteja indisponível)."""
    # SELIC média mensal aproximada (anualizada / 252 dias úteis)
    data = {
        "ano_mes": pd.period_range("2019-01", "2024-12", freq="M").astype(str).tolist(),
        "selic_media": [
            0.0249, 0.0220, 0.0247, 0.0252, 0.0252, 0.0238, 0.0245, 0.0237,
            0.0211, 0.0193, 0.0186, 0.0179,  # 2019
            0.0162, 0.0153, 0.0146, 0.0123, 0.0115, 0.0086, 0.0085, 0.0078,
            0.0072, 0.0079, 0.0075, 0.0073,  # 2020
            0.0075, 0.0086, 0.0088, 0.0103, 0.0128, 0.0150, 0.0173, 0.0207,
            0.0232, 0.0254, 0.0285, 0.0314,  # 2021
            0.0359, 0.0394, 0.0429, 0.0451, 0.0475, 0.0492, 0.0507, 0.0517,
            0.0517, 0.0517, 0.0517, 0.0517,  # 2022
            0.0517, 0.0509, 0.0509, 0.0509, 0.0509, 0.0509, 0.0509, 0.0488,
            0.0463, 0.0438, 0.0413, 0.0388,  # 2023
            0.0367, 0.0354, 0.0354, 0.0354, 0.0354, 0.0354, 0.0354, 0.0354,
            0.0367, 0.0383, 0.0400, 0.0421,  # 2024
        ],
    }
    df = pd.DataFrame(data)
    df["selic_diff"] = df["selic_media"].diff().fillna(0)
    return df


if __name__ == "__main__":
    df = fetch_selic_mensal()
    print(df.tail(10))
    print(f"\nTotal de meses: {len(df)}")
