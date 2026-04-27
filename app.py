import streamlit as st
from rag import get_rag_response
import pandas as pd

st.set_page_config(page_title="Assistant Stages ENISo", page_icon="🎓", layout="wide")

# CSS personnalisé
st.markdown("""
<style>
    /* Fond général */
    .stApp {
        background-color: #0f1117;
    }

    /* Titre principal */
    .main-title {
        text-align: center;
        padding: 20px 0 10px 0;
        font-size: 2.2rem;
        font-weight: 700;
        color: #ffffff;
        border-bottom: 2px solid #1DB954;
        margin-bottom: 30px;
    }

    .main-subtitle {
        text-align: center;
        color: #888;
        font-size: 0.95rem;
        margin-top: -25px;
        margin-bottom: 30px;
    }

    /* Cartes métriques */
    .metric-card {
        background: linear-gradient(135deg, #1a1d2e, #16213e);
        border: 1px solid #2a2d3e;
        border-radius: 12px;
        padding: 18px;
        text-align: center;
        margin-bottom: 12px;
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1DB954;
    }

    .metric-label {
        font-size: 0.8rem;
        color: #aaa;
        margin-top: 4px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #13151f;
        border-right: 1px solid #2a2d3e;
    }

    .sidebar-title {
        color: #1DB954;
        font-weight: 700;
        font-size: 1rem;
        margin-bottom: 15px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Messages chat */
    [data-testid="stChatMessage"] {
        background-color: #1a1d2e;
        border-radius: 12px;
        border: 1px solid #2a2d3e;
        margin-bottom: 10px;
        padding: 5px;
    }

    /* Input chat */
    [data-testid="stChatInput"] {
        border-radius: 25px;
        border: 1px solid #1DB954;
    }

    /* Badge statut */
    .badge-valide {
        background-color: #1a3a2a;
        color: #1DB954;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .badge-encours {
        background-color: #3a2a1a;
        color: #f0a500;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .badge-nonaffecte {
        background-color: #3a1a1a;
        color: #e05c5c;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    /* Divider */
    hr {
        border-color: #2a2d3e !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0f1117; }
    ::-webkit-scrollbar-thumb { background: #1DB954; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# Charger les données
df = pd.read_csv("data/stages.csv")

# ── SIDEBAR ──────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">📊 Statistiques</div>', unsafe_allow_html=True)

    total = len(df)
# ✅ Nouveau
    valides = len(df[df['decision'] == 'Validé'])
    en_cours = len(df[df['decision'] == 'Validé sous réserve'])
    non_affectes = len(df[df['decision'] == 'Non affecté'])

    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{total}</div>
            <div class="metric-label">Total étudiants</div>
        </div>
        <div class="metric-card">
            <div class="metric-value" style="color:#1DB954">{valides}</div>
            <div class="metric-label">✅ Stages validés</div>
        </div>
        <div class="metric-card">
            <div class="metric-value" style="color:#f0a500">{en_cours}</div>
            <div class="metric-label">⏳ En cours</div>
        </div>
        <div class="metric-card">
            <div class="metric-value" style="color:#e05c5c">{non_affectes}</div>
            <div class="metric-label">❌ Non affectés</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="sidebar-title">📋 Liste des stages</div>', unsafe_allow_html=True)

    for _, row in df.iterrows():
        if row['decision'] == 'Validé':
            badge = f'<span class="badge-valide">✅ Validé</span>'
        elif row['decision'] == 'Validé sous réserve':
            badge = f'<span class="badge-encours">⚠️ Sous réserve</span>'
        else:
            badge = f'<span class="badge-nonaffecte">❌ Non affecté</span>'

        st.markdown(f"""
            <div style="background:#1a1d2e; border-radius:8px; padding:10px; margin-bottom:8px; border:1px solid #2a2d3e;">
                <div style="color:#fff; font-weight:600; font-size:0.85rem;">👤 {row['prenom']} {row['nom']}</div>
                <div style="color:#aaa; font-size:0.75rem; margin:3px 0;">🏢 {row['organisme']}</div>
                <div style="margin-top:5px;">{badge}</div>
            </div>
        """, unsafe_allow_html=True)

# ── CONTENU PRINCIPAL ────────────────────────────────────
st.markdown('<div class="main-title">🎓 Assistant Direction des Stages – ENISo</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subtitle">Posez vos questions sur les stages et PFE</div>', unsafe_allow_html=True)

# Suggestions de questions
st.markdown("**💡 Suggestions :**")
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("📡 Étudiants en télécom"):
        st.session_state.suggested = "Quels étudiants sont dans le secteur télécom ?"
with col2:
    if st.button("⭐ Meilleures notes"):
        st.session_state.suggested = "Quels étudiants ont une note supérieure à 15 ?"
with col3:
    if st.button("📋 Stages non affectés"):
        st.session_state.suggested = "Quels étudiants ne sont pas encore affectés ?"

st.markdown("---")

# Chat
if "messages" not in st.session_state:
    st.session_state.messages = []

if "suggested" not in st.session_state:
    st.session_state.suggested = ""

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("Ex: Quels étudiants sont en stage chez Telnet ?")

# Gérer les suggestions
if st.session_state.suggested:
    question = st.session_state.suggested
    st.session_state.suggested = ""

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        with st.spinner("Analyse en cours..."):
            reponse = get_rag_response(question)
        st.write(reponse)
        st.session_state.messages.append({"role": "assistant", "content": reponse})