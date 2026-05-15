"""
ScoreNÚCLEA — Treinamento do modelo XGBoost para predição de inadimplência
em recebíveis de FIDCs.

Pipeline:
1. Carrega base_boletos + base_auxiliar
2. Enriquece com SELIC (BACEN API) e setor (CNAE -> setor proxy)
3. Constrói target = inadimplente (atraso > 15d OU pagamento ausente)
4. Treina XGBClassifier com 13 features, sem data leakage
5. Avalia AUC + classification report em holdout 20% estratificado
6. Gera resultado_scorenuclea.xlsx com score 0-1000 para cada boleto

Uso: python src/train_model.py
"""
import os
import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    roc_auc_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

sys.path.insert(0, os.path.dirname(__file__))
from cnae_setor import cnae_to_setor, setor_to_crescimento
from selic_client import fetch_selic_mensal


# ---------- Configuração ----------
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
OUT_DIR = PROJECT_DIR / "data"
ASSETS_DIR = PROJECT_DIR / "assets"
ASSETS_DIR.mkdir(exist_ok=True)

RANDOM_STATE = 42
TEST_SIZE = 0.20
DIAS_INADIMPLENCIA = 15  # > 15 dias de atraso = inadimplente

FEATURES_FINAIS = [
    "sacado_indice_liquidez_1m",
    "indicador_liquidez_quantitativo_3m",
    "share_vl_inad_pag_bol_6_a_15d",
    "media_atraso_dias",
    "score_materialidade_evolucao",
    "score_quantidade_v2",
    "score_materialidade_v2",
    "vlr_nominal",
    "dias_para_vencer",
    "especie_enc",
    "selic_diff",
    "crescimento_setor",
    "uf_enc",
]


def carregar_dados():
    print("\n[1/6] Carregando bases...")
    boletos = pd.read_csv(DATA_DIR / "base_boletos_fiap.csv")
    aux = pd.read_csv(DATA_DIR / "base_auxiliar_fiap.csv")
    print(f"   base_boletos: {len(boletos):,} linhas")
    print(f"   base_auxiliar: {len(aux):,} linhas")
    return boletos, aux


def construir_target(boletos):
    """
    Target = inadimplente (1) se:
       - tem dt_pagamento e atraso > 15 dias, OU
       - não tem dt_pagamento (boleto não foi pago)
    IMPORTANTE: dt_pagamento e atraso_dias só são usados para o target;
    NENHUMA feature derivada do pagamento entra no modelo (sem data leakage).
    """
    print(f"\n[2/6] Construindo target (atraso > {DIAS_INADIMPLENCIA} dias)...")
    boletos["dt_vencimento"] = pd.to_datetime(boletos["dt_vencimento"])
    boletos["dt_emissao"] = pd.to_datetime(boletos["dt_emissao"])
    boletos["dt_pagamento"] = pd.to_datetime(boletos["dt_pagamento"], errors="coerce")

    boletos["atraso_dias"] = (
        boletos["dt_pagamento"] - boletos["dt_vencimento"]
    ).dt.days

    boletos["inadimplente"] = (
        (boletos["atraso_dias"] > DIAS_INADIMPLENCIA)
        | (boletos["dt_pagamento"].isna())
    ).astype(int)

    pos_rate = boletos["inadimplente"].mean()
    print(f"   Taxa de inadimplência: {pos_rate:.2%}")
    print(f"   Adimplentes: {(boletos['inadimplente']==0).sum():,}")
    print(f"   Inadimplentes: {boletos['inadimplente'].sum():,}")
    return boletos


def feature_engineering(boletos, aux, selic):
    """Constrói as 13 features finais, sem data leakage."""
    print("\n[3/6] Feature engineering (13 features, sem leakage)...")

    # Join boletos x base_auxiliar pelo beneficiário (cedente)
    df = boletos.merge(
        aux.rename(columns={"id_cnpj": "id_beneficiario"}),
        on="id_beneficiario",
        how="left",
    )

    # Setor + crescimento setorial
    df["setor"] = df["cd_cnae_prin"].apply(cnae_to_setor)
    df["crescimento_setor"] = df["setor"].apply(setor_to_crescimento)

    # dias_para_vencer (sem leakage — usa apenas dt_emissao + dt_vencimento)
    df["dias_para_vencer"] = (
        df["dt_vencimento"] - df["dt_emissao"]
    ).dt.days.fillna(0)

    # Encoding tipo_especie em 3 buckets
    def especie_bucket(s):
        if pd.isna(s):
            return "Outros"
        if str(s).startswith("DM"):
            return "DM"
        if str(s).startswith("DS"):
            return "DS"
        return "Outros"

    df["especie_bucket"] = df["tipo_especie"].apply(especie_bucket)
    le_esp = LabelEncoder()
    df["especie_enc"] = le_esp.fit_transform(df["especie_bucket"])

    # Encoding UF
    df["uf"] = df["uf"].fillna("XX")
    le_uf = LabelEncoder()
    df["uf_enc"] = le_uf.fit_transform(df["uf"].astype(str))

    # SELIC diff — pelo mês de emissão
    df["ano_mes_emissao"] = df["dt_emissao"].dt.to_period("M").astype(str)
    df = df.merge(
        selic[["ano_mes", "selic_diff"]],
        left_on="ano_mes_emissao",
        right_on="ano_mes",
        how="left",
    )
    df["selic_diff"] = df["selic_diff"].fillna(0)

    print(f"   Features construídas: {len(FEATURES_FINAIS)}")
    print(f"   Linhas após merge: {len(df):,}")
    return df, le_esp, le_uf


def treinar_modelo(df):
    print("\n[4/6] Treinando XGBoost...")

    X = df[FEATURES_FINAIS].copy()
    y = df["inadimplente"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=TEST_SIZE,
        stratify=y,
        random_state=RANDOM_STATE,
    )

    # scale_pos_weight automático para desbalanceamento
    neg = (y_train == 0).sum()
    pos = (y_train == 1).sum()
    scale_pos_weight = neg / max(pos, 1)
    print(f"   scale_pos_weight = {scale_pos_weight:.2f} (neg={neg}, pos={pos})")

    model = XGBClassifier(
        n_estimators=300,
        learning_rate=0.03,
        max_depth=6,
        colsample_bytree=0.8,
        subsample=0.85,
        scale_pos_weight=scale_pos_weight,
        random_state=RANDOM_STATE,
        eval_metric="auc",
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    # Avaliação
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    y_pred = (y_pred_proba >= 0.5).astype(int)
    auc = roc_auc_score(y_test, y_pred_proba)

    print(f"\n   AUC-ROC (holdout 20%): {auc:.4f}")
    print("\n   Classification Report:")
    print(classification_report(
        y_test, y_pred,
        target_names=["Adimplente", "Inadimplente"],
        digits=3,
    ))
    cm = confusion_matrix(y_test, y_pred)
    print("   Matriz de Confusão:")
    print(f"                Pred 0    Pred 1")
    print(f"   Real 0    {cm[0][0]:8d}  {cm[0][1]:8d}")
    print(f"   Real 1    {cm[1][0]:8d}  {cm[1][1]:8d}")

    # Salvar métricas em JSON
    metricas = {
        "auc_roc": round(float(auc), 4),
        "n_treino": int(len(y_train)),
        "n_teste": int(len(y_test)),
        "taxa_inadimplencia": round(float(y.mean()), 4),
        "scale_pos_weight": round(float(scale_pos_weight), 2),
        "matriz_confusao": cm.tolist(),
        "classification_report": classification_report(
            y_test, y_pred,
            target_names=["Adimplente", "Inadimplente"],
            output_dict=True, digits=3,
        ),
        "top_features": sorted(
            zip(FEATURES_FINAIS, model.feature_importances_.tolist()),
            key=lambda x: x[1], reverse=True,
        )[:10],
    }
    with open(ASSETS_DIR / "metricas_modelo.json", "w") as f:
        json.dump(metricas, f, indent=2, ensure_ascii=False)
    print(f"\n   Métricas salvas em assets/metricas_modelo.json")

    return model, metricas


def gerar_output(df, model):
    """Aplica o modelo em toda a base e salva o resultado em Excel."""
    print("\n[5/6] Gerando resultado_scorenuclea.xlsx...")

    X_full = df[FEATURES_FINAIS]
    prob_inad = model.predict_proba(X_full)[:, 1]
    score = (1 - prob_inad) * 1000

    def classificar(s):
        if s >= 750:
            return "Baixo"
        if s >= 500:
            return "Médio"
        return "Alto"

    resultado = pd.DataFrame({
        "id_boleto": df["id_boleto"],
        "id_pagador": df["id_pagador"],
        "id_beneficiario": df["id_beneficiario"],
        "setor": df["setor"],
        "uf": df["uf"],
        "dt_emissao": df["dt_emissao"].dt.strftime("%Y-%m-%d"),
        "dt_vencimento": df["dt_vencimento"].dt.strftime("%Y-%m-%d"),
        "vlr_nominal": df["vlr_nominal"].round(2),
        "tipo_especie": df["tipo_especie"],
        "prob_inadimplencia": prob_inad.round(4),
        "score": score.round(0).astype(int),
        "faixa_risco": pd.Series(score).apply(classificar).values,
        "dt_execucao": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
    })

    out_path = OUT_DIR / "resultado_scorenuclea.xlsx"
    resultado.to_excel(out_path, index=False)
    print(f"   Salvo em {out_path}")
    print(f"   Linhas: {len(resultado):,}")
    print("   Distribuição por faixa:")
    for faixa, qtd in resultado["faixa_risco"].value_counts().items():
        print(f"      {faixa:8s}: {qtd:5,} ({qtd/len(resultado):.1%})")
    return resultado


def main():
    boletos, aux = carregar_dados()
    boletos = construir_target(boletos)

    print("\n[*] Buscando SELIC na API BACEN...")
    selic = fetch_selic_mensal(data_inicio="01/01/2019")
    print(f"   {len(selic)} meses de SELIC carregados")

    df, le_esp, le_uf = feature_engineering(boletos, aux, selic)
    model, metricas = treinar_modelo(df)
    resultado = gerar_output(df, model)

    # Salva o modelo treinado para uso pelo dashboard
    import joblib
    model_path = ASSETS_DIR / "model.pkl"
    joblib.dump(model, model_path)
    print(f"\n[6/6] Modelo salvo em {model_path}")
    print(f"\nPipeline concluído!")


if __name__ == "__main__":
    main()
