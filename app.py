"""
ClauseAI - Interfaz web con Streamlit.
Ejecutar con: streamlit run app.py
"""

import json
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from clauseai.agent.agent import ClauseAIAgent
from clauseai.core.document_processor import DocumentProcessor, UnsupportedFormatError
from clauseai.config import settings

# ─── Configuración de página ─────────────────────────────────────────────────

st.set_page_config(
    page_title="ClauseAI",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Estilos ─────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .risk-alto  { background:#fee2e2; border-left:4px solid #ef4444; padding:12px; border-radius:6px; margin:8px 0; }
    .risk-medio { background:#fef9c3; border-left:4px solid #eab308; padding:12px; border-radius:6px; margin:8px 0; }
    .risk-bajo  { background:#dcfce7; border-left:4px solid #22c55e; padding:12px; border-radius:6px; margin:8px 0; }
    .badge-alto  { background:#ef4444; color:white; padding:2px 8px; border-radius:12px; font-size:12px; font-weight:bold; }
    .badge-medio { background:#eab308; color:white; padding:2px 8px; border-radius:12px; font-size:12px; font-weight:bold; }
    .badge-bajo  { background:#22c55e; color:white; padding:2px 8px; border-radius:12px; font-size:12px; font-weight:bold; }
    .chat-user { background:#eff6ff; border-radius:10px; padding:10px 14px; margin:6px 0; }
    .chat-ai   { background:#f9fafb; border-radius:10px; padding:10px 14px; margin:6px 0; border:1px solid #e5e7eb; }
</style>
""", unsafe_allow_html=True)

# ─── Estado de sesión ────────────────────────────────────────────────────────

if "agent" not in st.session_state:
    st.session_state.agent = ClauseAIAgent()
if "report" not in st.session_state:
    st.session_state.report = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "contract_loaded" not in st.session_state:
    st.session_state.contract_loaded = False

# ─── Helpers ─────────────────────────────────────────────────────────────────

NIVEL_CONFIG = {
    "ALTO":  ("🔴", "risk-alto",  "badge-alto"),
    "MEDIO": ("🟡", "risk-medio", "badge-medio"),
    "BAJO":  ("🟢", "risk-bajo",  "badge-bajo"),
}

def render_report(report: dict):
    """Renderiza el reporte de análisis en la UI."""
    nivel = report.get("nivel_riesgo_global", "N/A")
    emoji, css_card, css_badge = NIVEL_CONFIG.get(nivel, ("⚪", "risk-bajo", "badge-bajo"))

    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader(f"📄 {report.get('tipo_contrato', 'Contrato').title()}")
        st.caption("**Partes:** " + ", ".join(report.get("partes", [])))
        st.write(report.get("resumen_ejecutivo", ""))
    with col2:
        st.markdown(f"""
        <div style="text-align:center; padding:20px; background:#f9fafb; border-radius:12px;">
            <div style="font-size:40px;">{emoji}</div>
            <div style="font-size:13px; color:#6b7280;">Riesgo global</div>
            <span class="{css_badge}">{nivel}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    clausulas = report.get("clausulas_riesgosas", [])
    if clausulas:
        st.subheader(f"⚠️ Cláusulas riesgosas ({len(clausulas)})")
        for i, c in enumerate(clausulas, 1):
            nivel_c = c.get("nivel", "BAJO")
            emoji_c, css_c, badge_c = NIVEL_CONFIG.get(nivel_c, ("⚪", "risk-bajo", "badge-bajo"))
            with st.expander(f"{emoji_c} [{nivel_c}] {c.get('titulo', f'Cláusula {i}')}", expanded=(nivel_c == "ALTO")):
                st.markdown(f"**Texto original:**\n> {c.get('texto_original', '')}")
                st.markdown(f"**Riesgo:** {c.get('riesgo', '')}")
                st.markdown(f"**Recomendación:** {c.get('recomendacion', '')}")
                if st.button(f"✏️ Proponer redacción alternativa", key=f"alt_{i}"):
                    with st.spinner("Generando alternativa..."):
                        from clauseai.agent.tools import propose_alternative
                        clause_info = json.dumps({
                            "texto_original": c.get("texto_original", ""),
                            "riesgo": c.get("riesgo", ""),
                        })
                        alternativa = propose_alternative.invoke(clause_info)
                    st.markdown("---")
                    st.markdown("### ✏️ Redacción alternativa propuesta")
                    st.markdown(alternativa)

    positivos = report.get("puntos_positivos", [])
    if positivos:
        st.markdown("---")
        st.subheader("✅ Puntos positivos")
        for p in positivos:
            st.markdown(f"• {p}")


# ─── Sidebar ─────────────────────────────────────────────────────────────────

with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/scales.png", width=60)
    st.title("ClauseAI")
    st.caption("*\"Entiende lo que firmas.\"*")
    st.markdown("---")

    st.subheader("📂 Cargar contrato")
    input_method = st.radio("Método de entrada", ["Subir archivo", "Pegar texto"])

    contract_text = None

    if input_method == "Subir archivo":
        uploaded = st.file_uploader(
            "PDF, DOCX o TXT",
            type=["pdf", "docx", "txt"],
            help="Sube el contrato que deseas analizar",
        )
        if uploaded:
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded.name).suffix) as tmp:
                tmp.write(uploaded.read())
                tmp_path = tmp.name
            try:
                processor = DocumentProcessor()
                contract_text = processor.load(tmp_path)
                st.success(f"✅ {uploaded.name} ({len(contract_text):,} caracteres)")
            except UnsupportedFormatError as e:
                st.error(str(e))
    else:
        contract_text = st.text_area(
            "Pega el texto del contrato",
            height=200,
            placeholder="CONTRATO DE SERVICIOS\n\nCláusula 1: ...",
        )

    if contract_text and st.button("🔍 Analizar contrato", type="primary", use_container_width=True):
        with st.spinner("Analizando contrato..."):
            try:
                st.session_state.agent.load_contract(contract_text)
                report = st.session_state.agent.quick_analyze()
                st.session_state.report = report
                st.session_state.chat_history = []
                st.session_state.contract_loaded = True
                st.success("Análisis completado")
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown("---")
    st.caption(f"**Modelo:** {settings.active_model}")
    st.caption(f"**Proveedor:** {settings.llm_provider.upper()}")

    if st.session_state.contract_loaded:
        if st.button("🔄 Nuevo contrato", use_container_width=True):
            st.session_state.agent.reset()
            st.session_state.report = None
            st.session_state.chat_history = []
            st.session_state.contract_loaded = False
            st.rerun()

# ─── Contenido principal ─────────────────────────────────────────────────────

if not st.session_state.contract_loaded:
    st.markdown("## ⚖️ Bienvenido a ClauseAI")
    st.markdown("Sube un contrato en el panel izquierdo para comenzar el análisis.")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("📄 **Cualquier tipo de contrato**\nLaboral, arrendamiento, NDA, servicios, compraventa y más.")
    with col2:
        st.info("🔍 **Detección de riesgos**\nIdentifica cláusulas problemáticas con nivel de riesgo.")
    with col3:
        st.info("✏️ **Redacciones alternativas**\nPropone versiones más favorables para negociar.")
else:
    tab1, tab2 = st.tabs(["📊 Reporte de análisis", "💬 Consultar al agente"])

    with tab1:
        if st.session_state.report:
            if "raw_response" in st.session_state.report:
                st.text(st.session_state.report["raw_response"])
            else:
                render_report(st.session_state.report)

    with tab2:
        st.subheader("💬 Consulta sobre el contrato")
        st.caption("Haz preguntas en lenguaje natural sobre cualquier aspecto del contrato.")

        # Historial de chat
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                with st.chat_message("user"):
                    st.write(msg["content"])
            else:
                with st.chat_message("assistant"):
                    st.write(msg["content"])

        # Input del usuario
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input(
                "Tu pregunta",
                placeholder="¿Puedo rescindir el contrato antes de tiempo? ¿Qué pasa si incumplo la cláusula 2?",
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button("Enviar →", use_container_width=True)

        if submitted and user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with st.spinner("ClauseAI está analizando..."):
                response = st.session_state.agent.chat(user_input)
            st.session_state.chat_history.append({"role": "ai", "content": response})
            st.rerun()
