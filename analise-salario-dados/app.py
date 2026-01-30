import streamlit as st
import pandas as pd
import plotly.express as px

# ==============================
# Configuração da página
# ==============================
st.set_page_config(
    page_title="Dashboard de Salários na Área de Dados",
    page_icon="📊",
    layout="wide"
)

# ==============================
# Carregamento dos dados
# ==============================
@st.cache_data
def carregar_dados():
    return pd.read_csv(
        "https://raw.githubusercontent.com/guilhermeonrails/data-jobs/refs/heads/main/salaries.csv"
    )

df = carregar_dados()

# Tradução dos 20 primeiros cargos na tabela de Dados detalhados

traducao_cargos = {
    "Data Scientist": "Cientista de Dados",
    "Data Analyst": "Analista de Dados",
    "Data Engineer": "Engenheiro de Dados",
    "Machine Learning Engineer": "Engenheiro de Machine Learning",
    "ML Engineer": "Engenheiro de Machine Learning",
    "Analytics Engineer": "Engenheiro de Analytics",
    "Research Scientist": "Cientista de Pesquisa",
    "Applied Scientist": "Cientista Aplicado",
    "Business Intelligence Analyst": "Analista de Business Intelligence",
    "BI Analyst": "Analista de BI",
    "Director": "Diretor",
    "Data Science Manager": "Gerente de Ciência de Dados",
    "Head of Data": "Head de Dados",
    "Director of Data Science": "Diretor de Ciência de Dados",
    "Associate": "Associado",
    "Sotware Engineer": "Engenheiro de Software",
    "Software Engineer": "Engenheiro de Software",
    "Consultant": "Consultor",
    "Analyst": "Analista",
    "Sotware Developer": "Desenvolvedor de Software",
    "BI Developer": "Desenvolvedor de BI",
    "Systems Engineer": "Engenheiro de Sistemas",
    "Solutions Engineer": "Engenheiro de Soluções",

    # Tradução dos Top 10 cargos por salário médio 

    "Research Team Lead": "Líder de Equipe de Pesquisa",
    "Analytics Engineering Manager": "Gerente de Engenharia de Analytics",
    "Data Science Tech Lead": "Líder Técnico de Ciência de Dados",
    "Applied AI ML Lead": "Líder de IA Aplicada e ML",
    "Head of Applied AI": "Head de IA Aplicada",
    "Head of Machine Learning": "Head de Machine Learning",
    "Machine Learning Performance Engineer": "Engenheiro de Performance de Machine Learning",
    "Director of Product Management": "Diretor de Gestão de Produtos",
    "Engineering Manager": "Gerente de Engenharia",
    "AWS Data Architect": "Arquiteto de Dados AWS"
}

df["cargo"] = df["job_title"].replace(traducao_cargos)

# Tradução da senioridade

traducao_senioridade = {
    "EN": "Júnior",
    "MI": "Pleno",
    "SE": "Sênior",
    "EX": "Executivo"
}

df["senioridade"] = df["experience_level"].map(traducao_senioridade)

# Tradução do tipo de contrato

traducao_contrato = {
    "FT": "Tempo integral",
    "PT": "Meio período",
    "CT": "Contrato",
    "FL": "Freelancer"
}

df["tipo_contrato"] = df["employment_type"].map(traducao_contrato)

# Tradução do tamanho da empresa

traducao_empresa = {
    "S": "Pequena",
    "M": "Média",
    "L": "Grande"
}

df["tamanho_empresa"] = df["company_size"].map(traducao_empresa)

# Tradução do trabalho remoto
df["tipo_trabalho"] = df["remote_ratio"].map({
    0: "Presencial",
    50: "Híbrido",
    100: "Remoto"
})

# Barra lateral - Filtros

st.sidebar.header("🔍 Filtros")

anos = sorted(df["work_year"].unique())
anos_sel = st.sidebar.multiselect("Ano", anos, default=anos)

senioridade_sel = st.sidebar.multiselect(
    "Senioridade",
    sorted(df["senioridade"].dropna().unique()),
    default=sorted(df["senioridade"].dropna().unique())
)

contrato_sel = st.sidebar.multiselect(
    "Tipo de contrato",
    sorted(df["tipo_contrato"].dropna().unique()),
    default=sorted(df["tipo_contrato"].dropna().unique())
)

tamanho_sel = st.sidebar.multiselect(
    "Tamanho da empresa",
    sorted(df["tamanho_empresa"].dropna().unique()),
    default=sorted(df["tamanho_empresa"].dropna().unique())
)

# Filtragem dos dados

df_filtrado = df[
    (df["work_year"].isin(anos_sel)) &
    (df["senioridade"].isin(senioridade_sel)) &
    (df["tipo_contrato"].isin(contrato_sel)) &
    (df["tamanho_empresa"].isin(tamanho_sel))
]

# Conteúdo principal

st.title("📊 Análise de Salários na Área de Dados")
st.markdown(
    "Projeto de Análise de Dados desenvolvido com Pandas e Streamlit. "
    "Utilize os filtros ao lado para explorar os dados."
)

# Métricas

st.subheader("Métricas gerais (salário anual em USD)")

if not df_filtrado.empty:
    salario_medio = df_filtrado["salary_in_usd"].mean()
    salario_max = df_filtrado["salary_in_usd"].max()
    total_registros = df_filtrado.shape[0]
    cargo_frequente = df_filtrado["cargo"].mode()[0]
else:
    salario_medio = salario_max = total_registros = 0
    cargo_frequente = ""

c1, c2, c3, c4 = st.columns(4)
c1.metric("Salário médio", f"${salario_medio:,.0f}")
c2.metric("Salário máximo", f"${salario_max:,.0f}")
c3.metric("Total de registros", f"{total_registros:,}")
c4.metric("Cargo mais frequente", cargo_frequente)

st.markdown("---")

# Gráficos

st.subheader("Visualizações")

col1, col2 = st.columns(2)

with col1:
    top_cargos = (
        df_filtrado
        .groupby("cargo")["salary_in_usd"]
        .mean()
        .nlargest(10)
        .sort_values()
        .reset_index()
    )

    fig_cargos = px.bar(
        top_cargos,
        x="salary_in_usd",
        y="cargo",
        orientation="h",
        title="Top 10 cargos por salário médio",
        labels={"salary_in_usd": "Salário médio (USD)", "cargo": ""}
    )
    st.plotly_chart(fig_cargos, use_container_width=True)

with col2:
    fig_hist = px.histogram(
        df_filtrado,
        x="salary_in_usd",
        nbins=30,
        title="Distribuição dos salários anuais",
        labels={"salary_in_usd": "Salário anual (USD)"}
    )
    st.plotly_chart(fig_hist, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    trabalho = df_filtrado["tipo_trabalho"].value_counts().reset_index()
    trabalho.columns = ["Tipo de trabalho", "Quantidade"]

    fig_trabalho = px.pie(
        trabalho,
        names="Tipo de trabalho",
        values="Quantidade",
        hole=0.5,
        title="Proporção dos tipos de trabalho"
    )
    st.plotly_chart(fig_trabalho, use_container_width=True)

with col4:
    df_ds = df_filtrado[df_filtrado["cargo"] == "Cientista de Dados"]
    media_pais = (
        df_ds
        .groupby("employee_residence")["salary_in_usd"]
        .mean()
        .reset_index()
    )

    fig_mapa = px.choropleth(
        media_pais,
        locations="employee_residence",
        color="salary_in_usd",
        title="Salário médio de Cientistas de Dados por país",
        labels={"salary_in_usd": "Salário médio (USD)"}
    )
    st.plotly_chart(fig_mapa, use_container_width=True)

# Tabela de dados

st.subheader("Dados detalhados")

df_tabela = df_filtrado[[
    "work_year",
    "cargo",
    "senioridade",
    "tipo_contrato",
    "tamanho_empresa",
    "tipo_trabalho",
    "salary_in_usd",
    "employee_residence"
]].rename(columns={
    "work_year": "Ano",
    "salary_in_usd": "Salário anual (USD)",
    "employee_residence": "País de residência"
})

st.dataframe(df_tabela)