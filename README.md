# ScoreNÚCLEA

**Modelo Preditivo de Risco para Recebíveis de FIDCs com Machine Learning**

Projeto desenvolvido pela equipe **DataSquad** para o Challenge FIAP × Núclea 2025 (Turma 1TSCOR).

![Dashboard](assets/dashboard_overview.png)

---

## O que é

O **ScoreNÚCLEA** é um modelo de Machine Learning (XGBoost) que prevê a probabilidade de inadimplência de cada boleto cedido a um FIDC (Fundo de Investimento em Direitos Creditórios), atribuindo um score de **0 a 1000** e classificando o boleto em três faixas de risco: **Baixo, Médio e Alto**.

A solução combina dados internos da Núclea (histórico transacional, scores comportamentais, índices de liquidez) com dados externos (taxa SELIC do BACEN, setor CNAE) para enriquecer a análise.

## Métricas do Modelo

Avaliado em holdout 20% estratificado:

| Métrica | Valor |
|---|---|
| **AUC-ROC** | **0,9222** |
| Precisão (Adimplente) | 97,7 % |
| Recall (Adimplente) | 95,8 % |
| Precisão (Inadimplente) | 59,3 % |
| Recall (Inadimplente) | 72,7 % |
| Acurácia geral | 94,0 % |

A taxa real de inadimplência da base é 7,73 %, então a classe positiva é fortemente minoritária. O modelo usa `scale_pos_weight` automático para compensar.

## Arquitetura

```
base_boletos + base_auxiliar (Núclea)
                ↓
       Feature Engineering
   (13 features, sem data leakage)
                ↓
   Enriquecimento Externo
   (SELIC BACEN + CNAE → Setor)
                ↓
       XGBoost Classifier
   (n_estimators=300, lr=0.03)
                ↓
       Score 0-1000 por boleto
                ↓
       Dashboard Dash/Plotly
```

## Stack

- **Python 3.12**
- **XGBoost** — modelo de classificação
- **scikit-learn** — split, métricas, encoding
- **Pandas / NumPy** — manipulação de dados
- **Dash + Plotly** — dashboard interativo
- **API BACEN SGS 432** — SELIC diária
- **Render** (free tier) — deploy

## Estrutura do projeto

```
scorenuclea/
├── src/
│   ├── train_model.py     # pipeline de treino + geração do resultado
│   ├── app.py             # dashboard Dash
│   ├── cnae_setor.py      # mapeamento CNAE → setor + crescimento
│   └── selic_client.py    # cliente da API BACEN
├── data/
│   ├── base_boletos_fiap.csv      # input
│   ├── base_auxiliar_fiap.csv     # input
│   └── resultado_scorenuclea.xlsx # output do modelo (gerado)
├── docs/
│   └── dicionario_de_dados.pdf
├── assets/
│   ├── model.pkl                  # modelo serializado
│   ├── metricas_modelo.json       # métricas de avaliação
│   └── dashboard_*.png            # screenshots
├── requirements.txt
├── Procfile                       # config para deploy Render
├── runtime.txt
└── README.md
```

## Como rodar localmente

```bash
# 1. Clone e entre na pasta
git clone https://github.com/<seu-usuario>/scorenuclea.git
cd scorenuclea

# 2. (Opcional) Crie um virtualenv
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate    # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Treine o modelo (gera resultado_scorenuclea.xlsx)
python src/train_model.py

# 5. Suba o dashboard
python src/app.py
# Abra http://localhost:8050
```

## Deploy no Render (free tier)

1. Crie um repositório GitHub público com este código
2. Acesse [render.com](https://render.com) → **New Web Service**
3. Conecte o repo, selecione **Free tier**
4. Configurações:
   - **Build Command:** `pip install -r requirements.txt && python src/train_model.py`
   - **Start Command:** vazio (usa o `Procfile`)
5. Deploy. URL pública será emitida em ~5 min.

## Features do Modelo (13)

| Feature | Origem | O que captura |
|---|---|---|
| `sacado_indice_liquidez_1m` | Núclea | % de boletos pagos pelo sacado no último mês |
| `indicador_liquidez_quantitativo_3m` | Núclea | % pagos como cedente nos últimos 3 meses |
| `share_vl_inad_pag_bol_6_a_15d` | Núclea | % de boletos com atraso entre 6 e 15 dias |
| `media_atraso_dias` | Núclea | Média histórica de atraso |
| `score_materialidade_evolucao` | Núclea | Score interno (evolução por valor) |
| `score_quantidade_v2` | Núclea | Score interno (quantidade) |
| `score_materialidade_v2` | Núclea | Score interno (valor) |
| `vlr_nominal` | Boleto | Valor nominal |
| `dias_para_vencer` | Boleto | dt_vencimento − dt_emissao |
| `especie_enc` | Boleto | Tipo de espécie (DM/DS/Outros) |
| `selic_diff` | BACEN | Variação mensal da SELIC |
| `crescimento_setor` | CNAE proxy | Índice setorial |
| `uf_enc` | Auxiliar | UF do beneficiário |

### Sem data leakage por construção

`dt_pagamento` e `atraso_dias` foram usados **apenas** para construir o target (`inadimplente = atraso > 15 dias OU pagamento ausente`). Nenhuma feature derivada do pagamento entra no vetor de features.

## Equipe DataSquad

| Nome | RM |
|---|---|
| Fernando Lima Ventre | 568116 |
| Henry Ganhito Trujillo | 567272 |
| Marcos Vinicius Alexandreli Peres | 567369 |

**Turma:** 1TSCOR-2025 · FIAP × Núclea

## Licença

Projeto acadêmico — Challenge FIAP 2025. Dados fornecidos pela Núclea exclusivamente para fins educacionais.
