
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# CONFIGURACAO
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

RESULTS_FILE = ROOT / "data" / "silver" / "resultados_provas_2026.csv"
GOLD_FILE = ROOT / "data" / "gold" / "indicadores_pilotos_2026.csv"

RACE_RATING_FILE = ROOT / "data" / "gold" / "race_ratings_2026.csv"
SEASON_RATING_FILE = ROOT / "data" / "gold" / "season_ratings_2026.csv"

st.set_page_config(
    page_title="Stock Car Analytics",
    page_icon="🏁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# IDENTIDADE VISUAL
# ============================================================

RED = "#E10600"
DARK = "#0B0C12"
PANEL = "#171923"
BORDER = "#303442"
TEXT = "#F5F5F5"
MUTED = "#AAB2C0"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #0B0C12;
    color: #F5F5F5;
}

[data-testid="stSidebar"] {
    background-color: #10121A;
    border-right: 1px solid #303442;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #D7DBE4;
}

h1, h2, h3 {
    color: #F5F5F5 !important;
    font-weight: 800 !important;
}

h1 {
    letter-spacing: -1.5px;
}

p, label, span {
    color: #D7DBE4;
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stMetric"] {
    background: #171923;
    border: 1px solid #303442;
    border-top: 3px solid #E10600;
    border-radius: 10px;
    padding: 19px 20px;
}

[data-testid="stMetricLabel"] {
    color: #AAB2C0 !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 800;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #303442;
    border-radius: 10px;
}

.stButton > button {
    background: #E10600;
    color: white;
    border: none;
    border-radius: 7px;
    font-weight: 700;
}

.stButton > button:hover {
    background: #B90000;
    color: white;
}

hr {
    border-color: #303442;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #303442;
    border-radius: 10px;
}

.eyebrow {
    color: #FF625E;
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
}

.hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    line-height: 1.1;
    color: #FFFFFF;
    margin-bottom: 0.3rem;
}

.hero-red {
    color: #E10600;
}

.hero-description {
    color: #AAB2C0;
    font-size: 1rem;
    max-width: 760px;
    line-height: 1.7;
}

.section-label {
    color: #FF625E;
    font-weight: 800;
    letter-spacing: 2px;
    font-size: 0.75rem;
}

.profile-card {
    background: #171923;
    border: 1px solid #303442;
    border-left: 4px solid #E10600;
    padding: 20px;
    border-radius: 10px;
}

.small-note {
    color: #AAB2C0;
    font-size: 0.82rem;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# CARREGAMENTO DOS DADOS
# ============================================================

@st.cache_data
def load_data():

    results = pd.read_csv(RESULTS_FILE)
    gold = pd.read_csv(GOLD_FILE)

    results["temporada"] = results["temporada"].astype(str)
    gold["temporada"] = gold["temporada"].astype(str)

    results["pontos_prova"] = pd.to_numeric(
        results["pontos_prova"], errors="coerce"
    )

    results["posicao_geral"] = pd.to_numeric(
        results["posicao_geral"], errors="coerce"
    )

    results["pontos_etapa"] = pd.to_numeric(
        results["pontos_etapa"], errors="coerce"
    )

    gold["pontos_somados_provas"] = pd.to_numeric(
        gold["pontos_somados_provas"], errors="coerce"
    )

    gold["media_pontos_prova"] = pd.to_numeric(
        gold["media_pontos_prova"], errors="coerce"
    )

    results["data_formatada"] = pd.to_datetime(
        results["data_prova"],
        dayfirst=True,
        errors="coerce",
    )

    return results, gold

@st.cache_data
def load_rating_data():

    race_ratings = pd.read_csv(RACE_RATING_FILE)
    season_ratings = pd.read_csv(SEASON_RATING_FILE)

    race_ratings["temporada"] = race_ratings["temporada"].astype(str)
    season_ratings["temporada"] = season_ratings["temporada"].astype(str)

    for column in [
        "race_rating",
        "pontos_prova",
        "classificacao_corrida",
    ]:
        if column in race_ratings.columns:
            race_ratings[column] = pd.to_numeric(
                race_ratings[column],
                errors="coerce",
            )

    for column in [
        "season_rating",
        "corridas_avaliadas",
        "melhor_race_rating",
        "pior_race_rating",
        "classificacao_season",
    ]:
        if column in season_ratings.columns:
            season_ratings[column] = pd.to_numeric(
                season_ratings[column],
                errors="coerce",
            )

    race_ratings["data_formatada"] = pd.to_datetime(
        race_ratings["data_prova"],
        dayfirst=True,
        errors="coerce",
    )

    return race_ratings, season_ratings

# Verificacao dos arquivos principais

if not RESULTS_FILE.exists() or not GOLD_FILE.exists():

    st.error(
        "Arquivos de dados nao encontrados. "
        "Verifique as camadas Silver e Gold."
    )

    st.stop()

try:

    df, gold = load_data()

except Exception as error:

    st.error(f"Erro ao carregar os dados: {error}")
    st.stop()

# Carregamento dos ratings

RATING_FILES_EXIST = (
    RACE_RATING_FILE.exists()
    and SEASON_RATING_FILE.exists()
)

if RATING_FILES_EXIST:

    try:

        race_ratings, season_ratings = load_rating_data()
        RATING_LOAD_ERROR = None

    except Exception as error:

        race_ratings = pd.DataFrame()
        season_ratings = pd.DataFrame()
        RATING_LOAD_ERROR = str(error)

else:

    race_ratings = pd.DataFrame()
    season_ratings = pd.DataFrame()
    RATING_LOAD_ERROR = None

# Validacao das colunas principais

required_columns = [
    "temporada",
    "piloto",
    "cidade",
    "circuito",
    "data_prova",
    "numero_prova",
    "pontos_prova",
    "posicao_geral",
    "status_resultado",
    "pontos_etapa",
]

missing = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing:

    st.error(f"Colunas ausentes no CSV Silver: {missing}")
    st.stop()

# ============================================================
# FUNCOES AUXILIARES
# ============================================================

def style_chart(fig, height=390):

    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter",
            color=TEXT,
            size=12,
        ),
        margin=dict(
            l=15,
            r=15,
            t=55,
            b=25,
        ),
        title=dict(
            font=dict(
                size=16,
                color=TEXT,
            ),
            x=0.02,
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(
            gridcolor="#292D38",
            zerolinecolor="#292D38",
        ),
        yaxis=dict(
            gridcolor="#292D38",
            zerolinecolor="#292D38",
        ),
    )

    return fig

def page_header(section, title, description):

    st.markdown(
        f'<div class="eyebrow">{section}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(f"# {title}")

    st.markdown(
        f'<p class="hero-description">{description}</p>',
        unsafe_allow_html=True,
    )

    st.divider()

def get_scored(data):

    return data.dropna(
        subset=["pontos_prova"]
    ).copy()

def get_stage_data(data):

    return data.drop_duplicates(
        subset=[
            "temporada",
            "piloto",
            "circuito",
            "cidade",
            "data_prova",
            "pontos_etapa",
        ]
    ).copy()

# ============================================================
# MENU E FILTROS
# ============================================================

st.sidebar.markdown(
    """
    <div style="padding: 12px 0 22px 0;">
        <div style="font-size: 1.35rem; font-weight: 800;">
            STOCK CAR <span style="color:#E10600;">ANALYTICS</span>
        </div>
        <div style="color:#AAB2C0; font-size:0.7rem;
                    letter-spacing:2px; margin-top:5px;">
            PERFORMANCE DATA PLATFORM
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("### NAVEGACAO")

pages = [
    "Overview",
    "Campeonato",
    "Pilotos",
    "Driver Ratings",
    "Análise de corridas",
    "Comparador",
    "Central de dados",
]

page = st.sidebar.radio(
    "Paginas",
    pages,
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.markdown("### FILTROS")

seasons = sorted(
    df["temporada"].dropna().unique().tolist()
)

selected_season = st.sidebar.selectbox(
    "Temporada",
    seasons,
    index=len(seasons) - 1,
)

season_df = df[
    df["temporada"] == selected_season
].copy()

drivers = sorted(
    season_df["piloto"].dropna().unique().tolist()
)

cities = sorted(
    season_df["cidade"].dropna().unique().tolist()
)

selected_drivers = st.sidebar.multiselect(
    "Pilotos",
    drivers,
    default=drivers,
)

selected_cities = st.sidebar.multiselect(
    "Circuitos / cidades",
    cities,
    default=cities,
)

filtered = season_df[
    season_df["piloto"].isin(selected_drivers)
    & season_df["cidade"].isin(selected_cities)
].copy()

scored = get_scored(filtered)

st.sidebar.divider()

st.sidebar.caption("STOCK CAR ANALYTICS · 2026")
st.sidebar.caption("Plataforma de análise de desempenho")

# ============================================================
# OVERVIEW
# ============================================================

if page == "Overview":

    page_header(
        "01 / VISAO GERAL",
        "Dados em pista.",
        "Performance em analise. Uma visao executiva dos resultados "
        "extraidos da Stock Car Pro Series.",
    )

    st.markdown(
        f"""
        <div class="hero-title">
            STOCK CAR <span class="hero-red">ANALYTICS</span>
        </div>
        <p class="hero-description">
            Inteligencia de dados aplicada ao automobilismo brasileiro.
            Explore resultados, pilotos e desempenho da temporada.
        </p>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:

        st.warning("Nenhum registro corresponde aos filtros.")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Pilotos analisados",
        filtered["piloto"].nunique(),
    )

    c2.metric(
        "Resultados pontuados",
        len(scored),
    )

    c3.metric(
        "Pontos extraidos",
        f"{scored['pontos_prova'].sum():,.1f}",
    )

    c4.metric(
        "Circuitos",
        filtered["cidade"].nunique(),
    )

    st.divider()

    left, right = st.columns([1.6, 1])

    with left:

        st.subheader("Desempenho por piloto")

        ranking = (
            scored.groupby(
                "piloto",
                as_index=False,
            )["pontos_prova"]
            .sum()
            .sort_values(
                "pontos_prova",
                ascending=True,
            )
        )

        fig = px.bar(
            ranking,
            x="pontos_prova",
            y="piloto",
            orientation="h",
            text="pontos_prova",
            color_discrete_sequence=[RED],
        )

        fig.update_traces(
            texttemplate="%{text:.0f}",
            textposition="outside",
        )

        st.plotly_chart(
            style_chart(fig, 470),
            use_container_width=True,
        )

    with right:

        st.subheader("Distribuicao por cidade")

        city_data = (
            scored.groupby(
                "cidade",
                as_index=False,
            )
            .size()
            .sort_values(
                "size",
                ascending=False,
            )
        )

        fig = px.pie(
            city_data,
            names="cidade",
            values="size",
            hole=0.62,
            color_discrete_sequence=[
                RED,
                "#F5F5F5",
                "#777F91",
                "#B83232",
                "#4C5362",
                "#D68A8A",
            ],
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
        )

        st.plotly_chart(
            style_chart(fig, 470),
            use_container_width=True,
        )

    st.divider()

    st.subheader("Indicadores de desempenho")

    avg = (
        scored.groupby(
            "piloto",
            as_index=False,
        )["pontos_prova"]
        .mean()
        .sort_values(
            "pontos_prova",
            ascending=False,
        )
    )

    fig = px.bar(
        avg,
        x="piloto",
        y="pontos_prova",
        color_discrete_sequence=[RED],
        labels={
            "piloto": "Piloto",
            "pontos_prova": "Media de pontos",
        },
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
    )

    st.caption(
        "As pontuacoes sao somas dos resultados extraidos. "
        "Nao representam necessariamente a classificacao oficial."
    )

# ============================================================
# CAMPEONATO
# ============================================================

elif page == "Campeonato":

    page_header(
        "02 / CLASSIFICACAO",
        "Campeonato",
        "Acompanhe a classificacao geral publicada na fonte "
        "e os indicadores calculados a partir dos resultados.",
    )

    if filtered.empty:

        st.warning("Nenhum registro corresponde aos filtros.")
        st.stop()

    classification = (
        filtered.groupby(
            "piloto",
            as_index=False,
        )
        .agg(
            posicao=("posicao_geral", "min"),
            provas_pontuadas=("pontos_prova", "count"),
            pontos_extraidos=("pontos_prova", "sum"),
            media=("pontos_prova", "mean"),
            etapas=("data_prova", "nunique"),
        )
        .sort_values("posicao")
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Pilotos na selecao",
        len(classification),
    )

    c2.metric(
        "Primeira posicao",
        classification.iloc[0]["piloto"],
    )

    c3.metric(
        "Total de pontos extraidos",
        f"{classification['pontos_extraidos'].sum():,.1f}",
    )

    st.subheader("Classificacao geral")

    display = classification.copy()

    display.columns = [
        "Piloto",
        "Posicao publicada",
        "Provas pontuadas",
        "Pontos extraidos",
        "Media por prova",
        "Registros de etapa",
    ]

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Pontuacao extraida")

    fig = px.bar(
        classification.sort_values("pontos_extraidos"),
        x="pontos_extraidos",
        y="piloto",
        orientation="h",
        color="pontos_extraidos",
        color_continuous_scale=[
            "#651010",
            RED,
            "#FF7777",
        ],
        labels={
            "pontos_extraidos": "Pontos extraidos",
            "piloto": "Piloto",
        },
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    st.plotly_chart(
        style_chart(fig, 480),
        use_container_width=True,
    )

    st.info(
        "A posicao publicada pela fonte CBA e apresentada separadamente "
        "da soma analitica dos pontos extraidos."
    )

# ============================================================
# PILOTOS
# ============================================================

elif page == "Pilotos":

    page_header(
        "03 / DESEMPENHO INDIVIDUAL",
        "Central de pilotos",
        "Explore os indicadores individuais e o historico "
        "de resultados de cada competidor.",
    )

    if filtered.empty:

        st.warning("Nenhum piloto disponivel nos filtros.")
        st.stop()

    pilot = st.selectbox(
        "Selecione um piloto",
        sorted(filtered["piloto"].unique()),
    )

    pilot_df = filtered[
        filtered["piloto"] == pilot
    ].copy()

    pilot_scored = get_scored(pilot_df)

    pilot_gold = gold[
        (gold["temporada"] == selected_season)
        & (gold["piloto"] == pilot)
    ]

    if not pilot_gold.empty:

        info = pilot_gold.iloc[0]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Posicao publicada",
            int(pilot_df["posicao_geral"].min()),
        )

        c2.metric(
            "Provas pontuadas",
            int(info["provas_com_pontuacao"]),
        )

        c3.metric(
            "Pontos extraidos",
            f"{info['pontos_somados_provas']:.1f}",
        )

        c4.metric(
            "Media por prova",
            f"{info['media_pontos_prova']:.2f}",
        )

    st.markdown(
        f"""
        <div class="profile-card">
            <div class="eyebrow">DRIVER PROFILE</div>
            <h2 style="margin:8px 0 4px 0;">{pilot}</h2>
            <div style="color:#AAB2C0;">
                Temporada {selected_season} · Perfil estatistico
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Historico de pontuacao por prova")

    timeline = (
        pilot_scored.groupby(
            ["data_prova", "numero_prova"],
            as_index=False,
        )["pontos_prova"]
        .sum()
    )

    timeline["ordem"] = pd.to_datetime(
        timeline["data_prova"],
        dayfirst=True,
        errors="coerce",
    )

    timeline = timeline.sort_values(
        ["ordem", "numero_prova"]
    )

    fig = px.line(
        timeline,
        x="data_prova",
        y="pontos_prova",
        markers=True,
        color_discrete_sequence=[RED],
        labels={
            "data_prova": "Data",
            "pontos_prova": "Pontos",
        },
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
    )

    st.subheader("Resultados registrados")

    st.dataframe(
        pilot_df[
            [
                "data_prova",
                "circuito",
                "cidade",
                "numero_prova",
                "pontos_prova",
                "status_resultado",
            ]
        ].sort_values(
            ["data_prova", "numero_prova"]
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "Esta pagina apresenta estatisticas observadas dos pilotos. "
        "Para consultar as notas individuais e o ranking de desempenho, "
        "acesse a pagina Driver Ratings."
    )

# ============================================================
# DRIVER RATINGS
# ============================================================

elif page == "Driver Ratings":

    page_header(
        "04 / AVALIACAO DE DESEMPENHO",
        "Driver Ratings",
        "Notas por corrida e avaliacao consolidada da temporada. "
        "Uma leitura comparativa do desempenho dos pilotos.",
    )

    if not RATING_FILES_EXIST:

        st.error(
            "Arquivos de Rating nao encontrados. "
            "Execute primeiro: "
            "python -m src.transformation.build_race_rating"
        )

        st.stop()

    if RATING_LOAD_ERROR:

        st.error(
            f"Erro ao carregar os arquivos de Rating: "
            f"{RATING_LOAD_ERROR}"
        )

        st.stop()

    rating_season = season_ratings[
        (season_ratings["temporada"] == selected_season)
        & (season_ratings["piloto"].isin(selected_drivers))
    ].copy()

    race_season = race_ratings[
        (race_ratings["temporada"] == selected_season)
        & (race_ratings["piloto"].isin(selected_drivers))
        & (race_ratings["cidade"].isin(selected_cities))
    ].copy()

    if rating_season.empty:

        st.warning(
            "Nao existem avaliações para os filtros selecionados."
        )

        st.stop()

    rating_season = rating_season.sort_values(
        "season_rating",
        ascending=False,
    )

    # --------------------------------------------------------
    # INDICADORES PRINCIPAIS
    # --------------------------------------------------------

    leader = rating_season.iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Pilotos avaliados",
        rating_season["piloto"].nunique(),
    )

    c2.metric(
        "Lider do ranking",
        leader["piloto"],
    )

    c3.metric(
        "Season Rating",
        f'{leader["season_rating"]:.2f} / 10',
    )

    c4.metric(
        "Race Ratings disponiveis",
        int(race_season["race_rating"].notna().sum()),
    )

    st.divider()

    # --------------------------------------------------------
    # RANKING GERAL
    # --------------------------------------------------------

    st.subheader(
        "Season Rating · Ranking da temporada"
    )

    ranking_chart = px.bar(
        rating_season.sort_values(
            "season_rating",
            ascending=True,
        ),
        x="season_rating",
        y="piloto",
        orientation="h",
        text="season_rating",
        color_discrete_sequence=[RED],
        labels={
            "season_rating": "Season Rating",
            "piloto": "Piloto",
        },
        range_x=[0, 10],
    )

    ranking_chart.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
        cliponaxis=False,
    )

    st.plotly_chart(
        style_chart(
            ranking_chart,
            max(430, len(rating_season) * 42),
        ),
        use_container_width=True,
    )

    st.caption(
        "O Season Rating representa a media dos Race Ratings "
        "disponiveis para cada piloto na temporada."
    )

    st.divider()

    # --------------------------------------------------------
    # PERFIL INDIVIDUAL
    # --------------------------------------------------------

    st.subheader("Analise individual do piloto")

    available_drivers = sorted(
        rating_season["piloto"].dropna().unique().tolist()
    )

    selected_rating_driver = st.selectbox(
        "Selecione um piloto",
        available_drivers,
        key="driver_rating_profile",
    )

    driver_season = rating_season[
        rating_season["piloto"] == selected_rating_driver
    ].iloc[0]

    driver_races = race_season[
        race_season["piloto"] == selected_rating_driver
    ].copy()

    driver_races = driver_races.dropna(
        subset=["race_rating"]
    ).sort_values(
        ["data_formatada", "numero_prova"]
    )

    d1, d2, d3, d4 = st.columns(4)

    d1.metric(
        "Season Rating",
        f'{driver_season["season_rating"]:.2f} / 10',
    )

    d2.metric(
        "Corridas avaliadas",
        int(driver_season["corridas_avaliadas"]),
    )

    d3.metric(
        "Melhor Race Rating",
        f'{driver_season["melhor_race_rating"]:.2f}',
    )

    d4.metric(
        "Pior Race Rating",
        f'{driver_season["pior_race_rating"]:.2f}',
    )

    st.markdown(
        f"""
        <div class="profile-card">
            <div class="eyebrow">DRIVER PERFORMANCE PROFILE</div>
            <h2 style="margin:8px 0 4px 0;">
                {selected_rating_driver}
            </h2>
            <div style="color:#AAB2C0;">
                Temporada {selected_season} · Perfil estatistico
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # EVOLUCAO DAS NOTAS
    # --------------------------------------------------------

    st.subheader("Evolucao do Race Rating")

    if driver_races.empty:

        st.info(
            "Nao existem Race Ratings numericos para este piloto "
            "nos filtros atuais."
        )

    else:

        driver_races["corrida_label"] = (
            driver_races["data_prova"].astype(str)
            + " · Prova "
            + driver_races["numero_prova"].astype(str)
        )

        history_chart = px.line(
            driver_races,
            x="corrida_label",
            y="race_rating",
            markers=True,
            color_discrete_sequence=[RED],
            range_y=[0, 10],
            labels={
                "corrida_label": "Corrida",
                "race_rating": "Race Rating",
            },
            hover_data=[
                "circuito",
                "cidade",
                "pontos_prova",
            ],
        )

        history_chart.update_traces(
            line=dict(width=3),
            marker=dict(size=9),
        )

        st.plotly_chart(
            style_chart(history_chart, 390),
            use_container_width=True,
        )

        # ----------------------------------------------------
        # HISTORICO DE CORRIDAS
        # ----------------------------------------------------

        st.subheader("Historico de avaliacoes")

        columns_to_show = [
            column
            for column in [
                "data_prova",
                "circuito",
                "cidade",
                "numero_prova",
                "pontos_prova",
                "classificacao_corrida",
                "race_rating",
                "status_resultado",
            ]
            if column in driver_races.columns
        ]

        history_table = driver_races[
            columns_to_show
        ].copy()

        history_table = history_table.rename(
            columns={
                "data_prova": "Data",
                "circuito": "Circuito",
                "cidade": "Cidade",
                "numero_prova": "Prova",
                "pontos_prova": "Pontos",
                "classificacao_corrida": "Posicao relativa",
                "race_rating": "Race Rating",
                "status_resultado": "Status",
            }
        )

        st.dataframe(
            history_table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Race Rating": st.column_config.NumberColumn(
                    "Race Rating",
                    format="%.2f / 10",
                )
            },
        )

    st.divider()

    # --------------------------------------------------------
    # RANKING DETALHADO
    # --------------------------------------------------------

    st.subheader("Tabela completa · Season Rating")

    season_display = rating_season.rename(
        columns={
            "classificacao_season": "Posicao",
            "piloto": "Piloto",
            "season_rating": "Season Rating",
            "corridas_avaliadas": "Corridas avaliadas",
            "melhor_race_rating": "Melhor corrida",
            "pior_race_rating": "Pior corrida",
        }
    )

    display_columns = [
        column
        for column in [
            "Posicao",
            "Piloto",
            "Season Rating",
            "Corridas avaliadas",
            "Melhor corrida",
            "Pior corrida",
        ]
        if column in season_display.columns
    ]

    st.dataframe(
        season_display[display_columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "Season Rating": st.column_config.NumberColumn(
                format="%.2f / 10"
            ),
            "Melhor corrida": st.column_config.NumberColumn(
                format="%.2f"
            ),
            "Pior corrida": st.column_config.NumberColumn(
                format="%.2f"
            ),
        },
    )

    # --------------------------------------------------------
    # EXPORTACAO
    # --------------------------------------------------------

    st.download_button(
        "Exportar Race Ratings filtrados",
        data=race_season.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=f"race_ratings_{selected_season}.csv",
        mime="text/csv",
    )

    # --------------------------------------------------------
    # METODOLOGIA
    # --------------------------------------------------------

    st.info(
        "METODOLOGIA: a nota de cada piloto e calculada pela "
        "posicao relativa de sua pontuacao entre os participantes "
        "com pontuacao numerica naquela corrida. Registros sem "
        "pontuacao numerica permanecem sem avaliacao, em vez "
        "de receberem zero artificialmente."
    )

# ============================================================
# ANALISE DE CORRIDAS
# ============================================================

elif page == "Análise de corridas":

    page_header(
        "05 / ANALISE DE ETAPAS",
        "Analise de corridas",
        "Investigue os resultados por circuito, cidade, data e prova.",
    )

    if filtered.empty:

        st.warning("Nenhuma corrida disponivel nos filtros.")
        st.stop()

    stages = get_stage_data(filtered)

    stage_summary = (
        stages.groupby(
            ["data_prova", "cidade", "circuito"],
            as_index=False,
        )
        .agg(
            pilotos=("piloto", "nunique"),
            pontos_etapa=("pontos_etapa", "sum"),
        )
        .sort_values("data_prova")
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Etapas identificadas",
        len(stage_summary),
    )

    c2.metric(
        "Cidades",
        stage_summary["cidade"].nunique(),
    )

    c3.metric(
        "Pilotos",
        filtered["piloto"].nunique(),
    )

    st.subheader("Etapas da temporada")

    fig = px.bar(
        stage_summary,
        x="cidade",
        y="pontos_etapa",
        color_discrete_sequence=[RED],
        hover_data=[
            "data_prova",
            "circuito",
            "pilotos",
        ],
        labels={
            "cidade": "Cidade",
            "pontos_etapa": "Pontos de etapa registrados",
        },
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
    )

    st.subheader("Resultados por prova")

    race_summary = (
        scored.groupby(
            ["data_prova", "cidade", "numero_prova"],
            as_index=False,
        )
        .agg(
            pontos=("pontos_prova", "sum"),
            pilotos=("piloto", "nunique"),
        )
        .sort_values(
            ["data_prova", "numero_prova"]
        )
    )

    fig = px.bar(
        race_summary,
        x="numero_prova",
        y="pontos",
        color="cidade",
        barmode="group",
        hover_data=[
            "data_prova",
            "pilotos",
        ],
        labels={
            "numero_prova": "Numero da prova",
            "pontos": "Soma dos pontos extraidos",
            "cidade": "Cidade",
        },
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
    )

    st.dataframe(
        race_summary,
        use_container_width=True,
        hide_index=True,
    )

# ============================================================
# COMPARADOR
# ============================================================

elif page == "Comparador":

    page_header(
        "06 / COMPARACAO",
        "Comparador de pilotos",
        "Compare indicadores de desempenho entre competidores.",
    )

    available = sorted(
        filtered["piloto"].dropna().unique()
    )

    if len(available) < 2:

        st.warning(
            "Selecione pelo menos dois pilotos nos filtros laterais."
        )

        st.stop()

    col1, col2 = st.columns(2)

    with col1:

        driver_a = st.selectbox(
            "Piloto A",
            available,
            index=0,
        )

    with col2:

        driver_b = st.selectbox(
            "Piloto B",
            available,
            index=1,
        )

    if driver_a == driver_b:

        st.warning("Escolha dois pilotos diferentes.")
        st.stop()

    comparison = (
        get_scored(filtered)
        .groupby(
            "piloto",
            as_index=False,
        )
        .agg(
            pontos=("pontos_prova", "sum"),
            media=("pontos_prova", "mean"),
            melhor=("pontos_prova", "max"),
            provas=("pontos_prova", "count"),
        )
    )

    a = comparison[
        comparison["piloto"] == driver_a
    ].iloc[0]

    b = comparison[
        comparison["piloto"] == driver_b
    ].iloc[0]

    st.markdown("### Comparacao direta")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Pontos extraidos",
        f"{a['pontos']:.1f}",
        f"{a['pontos'] - b['pontos']:+.1f} vs {driver_b}",
    )

    c2.metric(
        "Media por prova",
        f"{a['media']:.2f}",
        f"{a['media'] - b['media']:+.2f} vs {driver_b}",
    )

    c3.metric(
        "Melhor pontuacao",
        f"{a['melhor']:.1f}",
        f"{a['melhor'] - b['melhor']:+.1f} vs {driver_b}",
    )

    comparison_long = pd.DataFrame({
        "Indicador": [
            "Pontos extraidos",
            "Media por prova",
            "Melhor pontuacao",
            "Provas pontuadas",
        ],
        driver_a: [
            a["pontos"],
            a["media"],
            a["melhor"],
            a["provas"],
        ],
        driver_b: [
            b["pontos"],
            b["media"],
            b["melhor"],
            b["provas"],
        ],
    })

    st.subheader("Comparacao de indicadores")

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            name=driver_a,
            x=comparison_long["Indicador"],
            y=comparison_long[driver_a],
            marker_color=RED,
        )
    )

    fig.add_trace(
        go.Bar(
            name=driver_b,
            x=comparison_long["Indicador"],
            y=comparison_long[driver_b],
            marker_color="#858B99",
        )
    )

    fig.update_layout(
        barmode="group"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
    )

    st.dataframe(
        comparison_long,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Os indicadores sao apresentados em suas unidades originais; "
        "nao constituem uma nota geral de habilidade."
    )

# ============================================================
# CENTRAL DE DADOS
# ============================================================

elif page == "Central de dados":

    page_header(
        "07 / GOVERNANCA",
        "Central de dados",
        "Transparencia sobre a origem, estrutura e qualidade "
        "dos dados utilizados na plataforma.",
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Registros Silver",
        len(df),
    )

    c2.metric(
        "Pilotos",
        df["piloto"].nunique(),
    )

    c3.metric(
        "Circuitos",
        df["circuito"].nunique(),
    )

    c4.metric(
        "Temporadas",
        df["temporada"].nunique(),
    )

    st.subheader("Arquitetura de dados")

    arch1, arch2, arch3 = st.columns(3)

    with arch1:

        st.markdown("### BRONZE")
        st.markdown("Dados brutos coletados da fonte CBA.")
        st.caption("HTML e metadados da coleta.")

    with arch2:

        st.markdown("### SILVER")
        st.markdown("Resultados extraidos e estruturados.")
        st.caption("CSV de resultados por prova.")

    with arch3:

        st.markdown("### GOLD")
        st.markdown("Indicadores agregados por piloto.")
        st.caption("Metricas para analise e ratings.")

    st.divider()

    st.subheader("Qualidade dos dados")

    quality = pd.DataFrame({
        "Coluna": df.columns,
        "Valores ausentes": [
            int(df[column].isna().sum())
            for column in df.columns
        ],
        "Percentual ausente": [
            round(
                df[column].isna().mean() * 100,
                2,
            )
            for column in df.columns
        ],
    })

    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True,
    )

    duplicate_count = int(
        df.duplicated().sum()
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Registros duplicados",
        duplicate_count,
    )

    c2.metric(
        "Resultados sem pontuacao numerica",
        int(df["pontos_prova"].isna().sum()),
    )

    st.subheader("Estrutura da camada Gold")

    st.dataframe(
        gold[
            gold["temporada"] == selected_season
        ],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Visualizar dados Silver")

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Exportar dados filtrados",
        data=filtered.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="stock_car_dados_filtrados.csv",
        mime="text/csv",
    )

    st.caption(
        "Fonte dos dados: classificacao publica da CBA. "
        "A plataforma utiliza resultados extraidos e metricas "
        "calculadas, sem substituir os registros oficiais."
    )

# ============================================================
# RODAPE
# ============================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:10px 0 20px 0;">
        <div style="font-weight:800; font-size:1rem;">
            STOCK CAR <span style="color:#E10600;">ANALYTICS</span>
        </div>
        <div style="color:#AAB2C0; font-size:0.75rem; margin-top:5px;">
            DATA ENGINEERING · SPORTS ANALYTICS · PERFORMANCE
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)