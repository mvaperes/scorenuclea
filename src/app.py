"""
Dashboard ScoreNÚCLEA — visualização interativa dos scores de inadimplência.

Stack: Dash + Plotly + Pandas
Roda com: python src/app.py  (porta 8050)
Para deploy: usa o objeto `server` (Flask) com gunicorn.
"""
import os
from pathlib import Path

import dash
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import dcc, html, Input, Output


# ---------- Paleta de cores Núclea ----------
NUCLEA_GREEN = "#00E89B"
NUCLEA_DARK = "#0A0F1F"
NUCLEA_CARD = "#141A2E"
TEXT_LIGHT = "#E8EDF5"
TEXT_MUTED = "#8B92A8"
RISK_COLORS = {
    "Baixo": "#00E89B",   # verde Núclea
    "Médio": "#FFB547",   # amarelo
    "Alto": "#FF4D6D",    # vermelho
}

# ---------- Carregamento dos dados ----------
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_DIR / "data" / "resultado_scorenuclea.xlsx"

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Arquivo {DATA_PATH} não encontrado. "
        "Rode `python src/train_model.py` antes para gerar o resultado."
    )

df = pd.read_excel(DATA_PATH)
df["dt_emissao"] = pd.to_datetime(df["dt_emissao"])
df["dt_vencimento"] = pd.to_datetime(df["dt_vencimento"])
df["ano_mes_emissao"] = df["dt_emissao"].dt.to_period("M").astype(str)

SETORES = sorted(df["setor"].dropna().unique())
FAIXAS = ["Baixo", "Médio", "Alto"]


# ---------- Componentes ----------
def kpi_card(titulo, valor, subtitulo="", cor=NUCLEA_GREEN):
    return html.Div(
        style={
            "background": NUCLEA_CARD,
            "padding": "20px 24px",
            "borderRadius": "12px",
            "borderLeft": f"4px solid {cor}",
            "flex": "1",
            "minWidth": "180px",
        },
        children=[
            html.Div(titulo, style={
                "color": TEXT_MUTED, "fontSize": "12px",
                "textTransform": "uppercase", "letterSpacing": "1px",
            }),
            html.Div(valor, style={
                "color": TEXT_LIGHT, "fontSize": "32px",
                "fontWeight": "700", "marginTop": "8px",
            }),
            html.Div(subtitulo, style={
                "color": TEXT_MUTED, "fontSize": "12px", "marginTop": "4px",
            }),
        ],
    )


# ---------- App ----------
app = dash.Dash(__name__, title="ScoreNÚCLEA — Risco de Recebíveis FIDC")
server = app.server  # exposto para gunicorn

app.layout = html.Div(
    style={
        "background": NUCLEA_DARK,
        "color": TEXT_LIGHT,
        "fontFamily": "'Segoe UI', system-ui, sans-serif",
        "minHeight": "100vh",
        "padding": "24px 32px",
    },
    children=[
        # Header
        html.Div(
            style={"display": "flex", "alignItems": "center",
                   "justifyContent": "space-between", "marginBottom": "24px"},
            children=[
                html.Div([
                    html.H1("ScoreNÚCLEA",
                            style={"color": NUCLEA_GREEN, "margin": 0,
                                   "fontWeight": "700", "fontSize": "32px"}),
                    html.Div("Modelo Preditivo de Risco para Recebíveis · FIDCs",
                             style={"color": TEXT_MUTED, "fontSize": "14px"}),
                ]),
                html.Div("DataSquad · FIAP × Núclea · 2025",
                         style={"color": TEXT_MUTED, "fontSize": "12px"}),
            ],
        ),

        # Filtros
        html.Div(
            style={"display": "flex", "gap": "16px",
                   "marginBottom": "24px", "flexWrap": "wrap"},
            children=[
                html.Div([
                    html.Label("Setor", style={"color": TEXT_MUTED,
                                                "fontSize": "12px"}),
                    dcc.Dropdown(
                        id="filtro-setor",
                        options=[{"label": s, "value": s} for s in SETORES],
                        multi=True,
                        placeholder="Todos os setores",
                        style={"width": "300px", "color": "#000"},
                    ),
                ]),
                html.Div([
                    html.Label("Faixa de Risco", style={"color": TEXT_MUTED,
                                                        "fontSize": "12px"}),
                    dcc.Dropdown(
                        id="filtro-faixa",
                        options=[{"label": f, "value": f} for f in FAIXAS],
                        multi=True,
                        placeholder="Todas as faixas",
                        style={"width": "250px", "color": "#000"},
                    ),
                ]),
                html.Div([
                    html.Label("Período de emissão", style={"color": TEXT_MUTED,
                                                            "fontSize": "12px"}),
                    dcc.DatePickerRange(
                        id="filtro-periodo",
                        min_date_allowed=df["dt_emissao"].min(),
                        max_date_allowed=df["dt_emissao"].max(),
                        start_date=df["dt_emissao"].min(),
                        end_date=df["dt_emissao"].max(),
                        display_format="DD/MM/YYYY",
                        style={"color": "#000"},
                    ),
                ]),
            ],
        ),

        # KPI cards
        html.Div(id="kpi-row",
                 style={"display": "flex", "gap": "16px", "marginBottom": "24px",
                        "flexWrap": "wrap"}),

        # Linha 1: gauge + donut
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr",
                   "gap": "16px", "marginBottom": "16px"},
            children=[
                html.Div(
                    style={"background": NUCLEA_CARD, "borderRadius": "12px",
                           "padding": "16px"},
                    children=[
                        html.H3("Score Médio da Carteira",
                                style={"color": TEXT_LIGHT, "marginTop": 0}),
                        dcc.Graph(id="gauge-score", config={"displayModeBar": False}),
                    ],
                ),
                html.Div(
                    style={"background": NUCLEA_CARD, "borderRadius": "12px",
                           "padding": "16px"},
                    children=[
                        html.H3("Distribuição por Faixa de Risco",
                                style={"color": TEXT_LIGHT, "marginTop": 0}),
                        dcc.Graph(id="donut-risco", config={"displayModeBar": False}),
                    ],
                ),
            ],
        ),

        # Linha 2: histograma + mapa UF
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr",
                   "gap": "16px", "marginBottom": "16px"},
            children=[
                html.Div(
                    style={"background": NUCLEA_CARD, "borderRadius": "12px",
                           "padding": "16px"},
                    children=[
                        html.H3("Distribuição de Scores (0-1000)",
                                style={"color": TEXT_LIGHT, "marginTop": 0}),
                        dcc.Graph(id="hist-score", config={"displayModeBar": False}),
                    ],
                ),
                html.Div(
                    style={"background": NUCLEA_CARD, "borderRadius": "12px",
                           "padding": "16px"},
                    children=[
                        html.H3("Score Médio por UF",
                                style={"color": TEXT_LIGHT, "marginTop": 0}),
                        dcc.Graph(id="bar-uf", config={"displayModeBar": False}),
                    ],
                ),
            ],
        ),

        # Linha 3: setor + valor por setor
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr",
                   "gap": "16px", "marginBottom": "16px"},
            children=[
                html.Div(
                    style={"background": NUCLEA_CARD, "borderRadius": "12px",
                           "padding": "16px"},
                    children=[
                        html.H3("Score Médio por Setor (CNAE)",
                                style={"color": TEXT_LIGHT, "marginTop": 0}),
                        dcc.Graph(id="bar-setor", config={"displayModeBar": False}),
                    ],
                ),
                html.Div(
                    style={"background": NUCLEA_CARD, "borderRadius": "12px",
                           "padding": "16px"},
                    children=[
                        html.H3("Valor Total Exposto por Setor (R$)",
                                style={"color": TEXT_LIGHT, "marginTop": 0}),
                        dcc.Graph(id="bar-valor-setor",
                                  config={"displayModeBar": False}),
                    ],
                ),
            ],
        ),

        # Footer
        html.Div(
            "Modelo: XGBoost · 13 features sem data leakage · Holdout 80/20 estratificado",
            style={"color": TEXT_MUTED, "fontSize": "11px",
                   "marginTop": "24px", "textAlign": "center"},
        ),
    ],
)


# ---------- Helpers ----------
def filtrar(setor, faixa, dt_inicio, dt_fim):
    d = df.copy()
    if setor:
        d = d[d["setor"].isin(setor)]
    if faixa:
        d = d[d["faixa_risco"].isin(faixa)]
    if dt_inicio:
        d = d[d["dt_emissao"] >= pd.to_datetime(dt_inicio)]
    if dt_fim:
        d = d[d["dt_emissao"] <= pd.to_datetime(dt_fim)]
    return d


def empty_fig(msg="Sem dados para os filtros aplicados"):
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False,
                       font={"color": TEXT_MUTED, "size": 14})
    fig.update_layout(
        paper_bgcolor=NUCLEA_CARD, plot_bgcolor=NUCLEA_CARD,
        height=300, margin=dict(t=20, b=20, l=20, r=20),
    )
    return fig


# ---------- Callbacks ----------
@app.callback(
    [Output("kpi-row", "children"),
     Output("gauge-score", "figure"),
     Output("donut-risco", "figure"),
     Output("hist-score", "figure"),
     Output("bar-uf", "figure"),
     Output("bar-setor", "figure"),
     Output("bar-valor-setor", "figure")],
    [Input("filtro-setor", "value"),
     Input("filtro-faixa", "value"),
     Input("filtro-periodo", "start_date"),
     Input("filtro-periodo", "end_date")],
)
def atualizar(setor, faixa, dt_inicio, dt_fim):
    d = filtrar(setor, faixa, dt_inicio, dt_fim)
    if d.empty:
        empty = empty_fig()
        return ([], empty, empty, empty, empty, empty, empty)

    # KPIs
    kpis = [
        kpi_card("Boletos", f"{len(d):,}".replace(",", "."), "na seleção"),
        kpi_card("Score Médio", f"{d['score'].mean():.0f}",
                 "de 1000", cor=NUCLEA_GREEN),
        kpi_card("Valor Exposto",
                 f"R$ {d['vlr_nominal'].sum()/1e6:.1f}M",
                 "valor nominal total"),
        kpi_card("Alto Risco",
                 f"{(d['faixa_risco']=='Alto').sum():,}".replace(",", "."),
                 f"{(d['faixa_risco']=='Alto').mean()*100:.1f}% da carteira",
                 cor="#FF4D6D"),
        kpi_card("Prob. Média de Inad.",
                 f"{d['prob_inadimplencia'].mean()*100:.1f}%",
                 "média ponderada"),
    ]

    # Gauge
    score_medio = d["score"].mean()
    gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score_medio,
        number={"font": {"color": TEXT_LIGHT, "size": 48}},
        gauge={
            "axis": {"range": [0, 1000], "tickcolor": TEXT_MUTED,
                     "tickfont": {"color": TEXT_MUTED}},
            "bar": {"color": NUCLEA_GREEN, "thickness": 0.3},
            "bgcolor": NUCLEA_DARK,
            "steps": [
                {"range": [0, 500], "color": "rgba(255, 77, 109, 0.3)"},
                {"range": [500, 750], "color": "rgba(255, 181, 71, 0.3)"},
                {"range": [750, 1000], "color": "rgba(0, 232, 155, 0.3)"},
            ],
        },
    ))
    gauge.update_layout(paper_bgcolor=NUCLEA_CARD, height=300,
                        margin=dict(t=20, b=20, l=20, r=20))

    # Donut
    dist = d["faixa_risco"].value_counts().reindex(FAIXAS).fillna(0)
    donut = go.Figure(go.Pie(
        labels=dist.index, values=dist.values, hole=0.6,
        marker_colors=[RISK_COLORS[f] for f in dist.index],
        textfont={"color": TEXT_LIGHT, "size": 14},
    ))
    donut.update_layout(paper_bgcolor=NUCLEA_CARD, height=300,
                        margin=dict(t=20, b=20, l=20, r=20),
                        legend={"font": {"color": TEXT_LIGHT}})

    # Histograma
    hist = px.histogram(d, x="score", nbins=20, color="faixa_risco",
                        color_discrete_map=RISK_COLORS,
                        category_orders={"faixa_risco": FAIXAS})
    hist.add_vline(x=d["score"].mean(), line_dash="dash",
                   line_color=TEXT_LIGHT, annotation_text="média",
                   annotation_font_color=TEXT_LIGHT)
    hist.update_layout(
        paper_bgcolor=NUCLEA_CARD, plot_bgcolor=NUCLEA_CARD,
        font={"color": TEXT_LIGHT}, height=300,
        margin=dict(t=20, b=40, l=40, r=20), bargap=0.05,
        xaxis={"title": "Score (0–1000)", "gridcolor": "rgba(139,146,168,0.15)"},
        yaxis={"title": "Boletos", "gridcolor": "rgba(139,146,168,0.15)"},
        legend={"title": ""},
    )

    # Bar UF
    uf_score = d.groupby("uf")["score"].mean().sort_values(ascending=True)
    bar_uf = go.Figure(go.Bar(
        x=uf_score.values, y=uf_score.index, orientation="h",
        marker_color=NUCLEA_GREEN, text=uf_score.values.round(0),
        texttemplate="%{text}", textposition="outside",
        textfont={"color": TEXT_LIGHT},
    ))
    bar_uf.update_layout(
        paper_bgcolor=NUCLEA_CARD, plot_bgcolor=NUCLEA_CARD,
        font={"color": TEXT_LIGHT}, height=300,
        margin=dict(t=20, b=20, l=40, r=40),
        xaxis={"title": "Score médio", "gridcolor": "rgba(139,146,168,0.15)",
               "range": [0, 1100]},
        yaxis={"title": "UF"},
    )

    # Bar Setor
    setor_score = (d.groupby("setor")["score"].mean()
                    .sort_values(ascending=True).tail(10))
    bar_setor = go.Figure(go.Bar(
        x=setor_score.values, y=setor_score.index, orientation="h",
        marker_color=NUCLEA_GREEN, text=setor_score.values.round(0),
        texttemplate="%{text}", textposition="outside",
        textfont={"color": TEXT_LIGHT},
    ))
    bar_setor.update_layout(
        paper_bgcolor=NUCLEA_CARD, plot_bgcolor=NUCLEA_CARD,
        font={"color": TEXT_LIGHT}, height=300,
        margin=dict(t=20, b=20, l=180, r=40),
        xaxis={"title": "Score médio", "gridcolor": "rgba(139,146,168,0.15)",
               "range": [0, 1100]},
        yaxis={"title": ""},
    )

    # Bar Valor Total por Setor
    setor_valor = (d.groupby("setor")["vlr_nominal"].sum()
                    .sort_values(ascending=True).tail(10) / 1e6)
    bar_valor = go.Figure(go.Bar(
        x=setor_valor.values, y=setor_valor.index, orientation="h",
        marker_color="#FFB547",
        text=[f"R$ {v:.1f}M" for v in setor_valor.values],
        textposition="outside", textfont={"color": TEXT_LIGHT},
    ))
    bar_valor.update_layout(
        paper_bgcolor=NUCLEA_CARD, plot_bgcolor=NUCLEA_CARD,
        font={"color": TEXT_LIGHT}, height=300,
        margin=dict(t=20, b=20, l=180, r=40),
        xaxis={"title": "Valor exposto (R$ milhões)",
               "gridcolor": "rgba(139,146,168,0.15)"},
        yaxis={"title": ""},
    )

    return kpis, gauge, donut, hist, bar_uf, bar_setor, bar_valor


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8050))
    app.run(host="0.0.0.0", port=port, debug=False)
