# 🏁 STOCK CAR BRASIL ANALYTICS

### Plataforma de Engenharia de Dados, Análise de Desempenho e Inteligência Esportiva

<p align="center">

**Transformando dados do automobilismo brasileiro em informação estratégica.**

</p>

---

## 📌 Sobre o projeto

O **Stock Car Brasil Analytics** é um projeto de Engenharia de Dados e Analytics desenvolvido com o objetivo de coletar, processar, organizar e analisar dados da Stock Car Pro Series.

A solução transforma informações públicas do campeonato em indicadores analíticos, rankings de desempenho e visualizações interativas, permitindo explorar o comportamento dos pilotos e os resultados das provas ao longo da temporada.

O projeto foi desenvolvido utilizando Python, Pandas, Streamlit e Plotly, seguindo uma organização inspirada em arquiteturas de dados modernas, com separação entre ingestão, transformação, armazenamento e apresentação.

A proposta é aproximar a análise esportiva de uma plataforma profissional de inteligência de desempenho, oferecendo uma experiência visual inspirada em soluções como Sofascore e FotMob.

## 🎯 Objetivos

- Automatizar a coleta de dados públicos da Stock Car.
- Construir um pipeline de ingestão e transformação de dados.
- Organizar os dados em camadas de armazenamento.
- Desenvolver indicadores de desempenho dos pilotos.
- Criar métricas próprias de avaliação por corrida e temporada.
- Desenvolver dashboards interativos para exploração dos resultados.
- Aplicar conceitos de Engenharia de Dados, análise estatística e visualização de informações.

## 🏎️ Dashboard analítico

A plataforma possui diferentes módulos de análise:

| Módulo | Descrição |
|---|---|
| Overview | Visão geral da temporada e principais indicadores |
| Campeonato | Análise da classificação e pontuação |
| Pilotos | Exploração individual do desempenho dos competidores |
| Driver Ratings | Avaliação estatística do desempenho dos pilotos |
| Análise de corridas | Investigação dos resultados das provas |
| Comparador | Comparação entre pilotos |
| Central de dados | Consulta e exportação das informações disponíveis |

## ⭐ Sistema de avaliação de desempenho

Um dos principais diferenciais do projeto é a implementação de um sistema próprio de avaliação de desempenho, inspirado nos modelos de classificação utilizados por plataformas esportivas.

### Race Rating

O Race Rating avalia o desempenho relativo de cada piloto em uma corrida, utilizando sua pontuação na prova em comparação com os demais participantes daquela mesma corrida.

A metodologia utiliza a posição relativa dos pilotos entre os resultados numéricos disponíveis e converte essa classificação para uma escala de **0 a 10**.

Empates recebem a mesma classificação relativa.

### Season Rating

O Season Rating representa o desempenho médio do piloto ao longo da temporada.

Seu cálculo utiliza a média dos Race Ratings disponíveis para cada competidor.

### Driver Rating

O projeto também possui um indicador estatístico de desempenho em escala de 0 a 100, construído a partir de quatro dimensões:

- Desempenho: 45%.
- Consistência: 25%.
- Pico de desempenho: 15%.
- Participação: 15%.

Esses indicadores são métricas analíticas desenvolvidas para o projeto, não notas oficiais da Stock Car.

**Nota metodológica:** a base atualmente disponível não contém telemetria, tempos de volta, posições de largada ou dados completos de ultrapassagens. Portanto, os ratings não devem ser interpretados como avaliações baseadas nessas informações. Resultados sem pontuação numérica não recebem Race Rating.

## 🏗️ Arquitetura do projeto

O projeto utiliza uma organização de dados inspirada na arquitetura Medallion.

```text
STOCK-CAR-BRASIL-ANALYTICS/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── bronze/
│   ├── silver/
│   │   └── resultados_provas_2026.csv
│   │
│   └── gold/
│       ├── driver_ratings_2026.csv
│       ├── indicadores_pilotos_2026.csv
│       ├── race_ratings_2026.csv
│       └── season_ratings_2026.csv
│
├── src/
│   ├── ingestion/
│   │   ├── cba_scraper.py
│   │   ├── extract_classification.py
│   │   ├── inspect_pilot.py
│   │   └── inspect_structure.py
│   │
│   ├── storage/
│   │
│   └── transformation/
│       ├── build_driver_rating.py
│       ├── build_gold.py
│       ├── build_race_rating.py
│       └── validate_data.py
│
├── tests/
│
├── logs/
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Camadas de dados

**Bronze — Dados brutos**

Armazena os dados originalmente coletados durante a ingestão. Essa camada é utilizada para preservar informações da fonte antes do processamento.

**Silver — Dados tratados**

Contém os dados estruturados e preparados para análise, com informações de pilotos, provas, circuitos, cidades, datas e pontuação.

**Gold — Dados analíticos**

Contém indicadores consolidados, classificações e avaliações de desempenho utilizadas pelo dashboard.

## ⚙️ Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal |
| Pandas | Manipulação e transformação de dados |
| NumPy | Operações numéricas |
| Requests | Requisições HTTP |
| BeautifulSoup | Extração e interpretação de informações HTML |
| Streamlit | Desenvolvimento do dashboard |
| Plotly | Gráficos e visualizações interativas |
| CSV | Armazenamento dos conjuntos de dados |
| Git e GitHub | Versionamento e publicação do projeto |

## 📊 Dados utilizados

A principal fonte de dados é a Confederação Brasileira de Automobilismo (CBA), por meio de sua página pública de classificação da Stock Car Pro Series.

Fonte: https://www.cba.org.br/campeonato/classificacao/212/261/stock-car-pro-series

### Conjunto de dados analisado

A versão atual do conjunto de dados contém:

- Temporada analisada: 2026.
- Pilotos identificados: 10.
- Registros de resultados: 180.
- Registros com pontuação numérica: 164.
- Registros sem avaliação numérica: 16.
- Corridas avaliadas: 18.

Os números representam a base processada disponível nesta versão do projeto, podendo mudar conforme novas coletas e atualizações.

## 🚀 Como executar o projeto

### 1. Pré-requisitos

- Python instalado.
- Git instalado.
- Visual Studio Code ou outro editor de código.

### 2. Clonar o repositório

```bash
git clone https://github.com/joaocfernandes-dev/STOCK-CAR-BRASIL-ANALYTICS.git
```

### 3. Entrar na pasta

```bash
cd STOCK-CAR-BRASIL-ANALYTICS
```

### 4. Criar o ambiente virtual

```bash
python -m venv .venv
```

### 5. Ativar o ambiente virtual

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 6. Instalar as dependências

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 7. Executar o dashboard

```bash
python -m streamlit run dashboard/app.py
```

Após a inicialização, acesse:

http://localhost:8501

## 📈 Resultados e contribuições

O projeto demonstra a aplicação prática de conceitos de Engenharia de Dados e Analytics em um contexto esportivo real.

Entre os principais resultados alcançados estão:

- Desenvolvimento de um processo automatizado de ingestão de informações.
- Organização de dados em diferentes camadas de processamento.
- Construção de indicadores analíticos de desempenho.
- Implementação de avaliações individuais por corrida e temporada.
- Desenvolvimento de uma plataforma interativa de visualização.
- Criação de ferramentas para comparação e exploração de resultados.

## 🔎 Limitações e trabalhos futuros

O projeto possui oportunidades de evolução para ampliar a precisão e a profundidade das análises.

Entre as melhorias planejadas estão:

- Ampliação do histórico de temporadas.
- Inclusão de posições de largada e chegada.
- Integração de tempos de volta e dados de telemetria, caso disponíveis.
- Análise de ultrapassagens e evolução de posições.
- Evolução dos modelos de avaliação de desempenho.
- Implementação de testes automatizados.
- Automatização da atualização dos dados.
- Expansão das análises comparativas entre pilotos e equipes.

## 👨‍💻 Autores

**João Pedro Fernandes**
**Gabriel Braga**
**Pablo Gondim Cardoso Albino**
**Thiago Raniery**

Estudantes de Engenharia de Dados e Machine Learning.

GitHub: https://github.com/joaocfernandes-dev
GitHub: https://github.com/GabrielBraga-ux
GitHub: https://github.com/pablitocardoso

Repositório: https://github.com/joaocfernandes-dev/STOCK-CAR-BRASIL-ANALYTICS

---

<p align="center">

**STOCK CAR BRASIL ANALYTICS**

*Data Engineering · Sports Analytics · Performance Intelligence*

</p>
