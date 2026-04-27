import streamlit as st
from scipy.stats import poisson

# Configuração da página para o telemóvel e PC
st.set_page_config(page_title="BetAnalyzer Pro", layout="wide")

st.title("⚽ BetAnalyzer Pro: Análise Multiligas")

# Dicionário de configuração das ligas (Fatores de ajuste específicos)
LIGAS = {
    "Brasileirão": {"fator_casa": 1.15, "peso_juiz": 0.65, "mercado": "Cartões/Under"},
    "Bundesliga": {"fator_casa": 1.05, "peso_juiz": 0.40, "mercado": "Over Gols"},
    "Premier League": {"fator_casa": 1.10, "peso_juiz": 0.30, "mercado": "Cantos/Intensidade"},
    "Eliteserien (Noruega)": {"fator_casa": 1.12, "peso_juiz": 0.35, "mercado": "Over Gols/BTTS"}
}

# Seletor de Liga na Barra Lateral
st.sidebar.header("Configuração")
liga_selecionada = st.sidebar.selectbox("Escolha a Liga", list(LIGAS.keys()))
config = LIGAS[liga_selecionada]

st.sidebar.info(f"💡 Foco sugerido para {liga_selecionada}: {config['mercado']}")

# Abas para os mercados
tab1, tab2 = st.tabs(["📊 Gols (Poisson)", "🟨 Cartões/Disciplina"])

with tab1:
    st.header(f"Previsão de Gols - {liga_selecionada}")
    col1, col2 = st.columns(2)
    with col1:
        ataque = st.number_input("Média de Gols (Time Casa)", value=1.8, step=0.1)
        defesa = st.number_input("Média de Gols Sofridos (Visitante)", value=1.4, step=0.1)
    with col2:
        odd_site = st.number_input("Odd da Casa de Apostas (Over 2.5)", value=1.85)

    # Cálculo do Lambda (Expectativa de Gols) ajustado pela liga
    lambda_ajustado = ((ataque + defesa) / 2) * config['fator_casa']
    
    # Probabilidade Poisson para Over 2.5
    prob_over = 1 - (poisson.cdf(2, lambda_ajustado))
    odd_justa = 1 / prob_over if prob_over > 0 else 0

    st.metric("Probabilidade Over 2.5", f"{prob_over:.2%}")
    st.write(f"Sua Odd Justa: **{odd_justa:.2f}**")
    
    if odd_site > odd_justa and odd_justa > 0:
        st.success("🎯 VALOR IDENTIFICADO!")
    else:
        st.error("📉 SEM VALOR MATEMÁTICO")

with tab2:
    st.header(f"Previsão de Cartões - {liga_selecionada}")
    c1, c2 = st.columns(2)
    with c1:
        m_times = st.number_input("Soma das Médias de Cartões dos Times", value=4.5)
        m_juiz = st.number_input("Média de Cartões do Árbitro", value=5.5)
    with c2:
        odd_c_site = st.number_input("Odd da Casa (Over 4.5 Cartões)", value=1.70)

    # Cálculo ponderado: o peso do juiz muda conforme a liga
    lambda_c = (m_times * (1 - config['peso_juiz'])) + (m_juiz * config['peso_juiz'])
    
    # Probabilidade para Over 4.5 Cartões
    prob_c = 1 - (poisson.cdf(4, lambda_c))
    odd_j_c = 1 / prob_c if prob_c > 0 else 0

    st.metric("Probabilidade Over 4.5 Cartões", f"{prob_c:.2%}")
    st.write(f"Sua Odd Justa: **{odd_j_c:.2f}**")

    if odd_c_site > odd_j_c and odd_j_c > 0:
        st.success("✅ VALOR EM CARTÕES!")
    else:
        st.warning("⚠️ ODD BAIXA / RISCO ALTO")
