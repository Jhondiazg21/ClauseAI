"""
Tools del agente ClauseAI.
Cada tool encapsula una capacidad específica del agente.
"""

import json
import logging
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# El texto del contrato se inyecta aquí antes de ejecutar el agente
_contract_context: str = ""


def set_contract_context(text: str) -> None:
    """Registra el contrato activo para que las tools puedan accederlo."""
    global _contract_context
    _contract_context = text
    logger.info(f"Contrato cargado en contexto: {len(text)} caracteres")


def get_contract_context() -> str:
    return _contract_context


# ─── Tools ───────────────────────────────────────────────────────────────────

@tool
def analyze_contract(dummy: str = "") -> str:
    """
    Analiza el contrato cargado e identifica cláusulas riesgosas.
    Devuelve un reporte JSON con tipo de contrato, riesgos, nivel global y resumen.
    Usa esta tool cuando el usuario pida analizar, revisar o evaluar el contrato.
    """
    from langchain_core.messages import HumanMessage, SystemMessage
    from clauseai.agent.llm_factory import get_llm
    from clauseai.prompts.templates import ANALYZE_PROMPT, SYSTEM_PROMPT

    contract_text = get_contract_context()
    if not contract_text:
        return "Error: No hay ningún contrato cargado. Por favor carga un contrato primero."

    llm = get_llm()
    messages = [
        SystemMessage(content=SYSTEM_PROMPT.format(contract_text=contract_text)),
        HumanMessage(content=ANALYZE_PROMPT),
    ]

    logger.info("Ejecutando análisis de contrato...")
    response = llm.invoke(messages)

    # Intentar parsear JSON para validar estructura
    try:
        parsed = json.loads(response.content)
        logger.info(f"Análisis completado: {len(parsed.get('clausulas_riesgosas', []))} cláusulas riesgosas encontradas")
    except json.JSONDecodeError:
        logger.warning("La respuesta no es JSON válido, devolviendo texto crudo")

    return response.content


@tool
def propose_alternative(clause_info: str) -> str:
    """
    Propone una redacción alternativa para una cláusula riesgosa.
    Recibe un JSON con 'texto_original' y 'riesgo' de la cláusula.
    Usa esta tool cuando el usuario quiera negociar o mejorar una cláusula específica.

    Args:
        clause_info: JSON string con campos 'texto_original' y 'riesgo'
    """
    from langchain_core.messages import HumanMessage, SystemMessage
    from clauseai.agent.llm_factory import get_llm
    from clauseai.prompts.templates import PROPOSE_ALTERNATIVE_PROMPT, SYSTEM_PROMPT

    contract_text = get_contract_context()

    try:
        data = json.loads(clause_info)
        original = data.get("texto_original", "")
        risk = data.get("riesgo", "")
    except (json.JSONDecodeError, AttributeError):
        # Si no es JSON, tratar el input como texto directo de la cláusula
        original = clause_info
        risk = "No especificado"

    if not original:
        return "Error: Debes proporcionar el texto de la cláusula a mejorar."

    llm = get_llm()
    messages = [
        SystemMessage(content=SYSTEM_PROMPT.format(contract_text=contract_text)),
        HumanMessage(
            content=PROPOSE_ALTERNATIVE_PROMPT.format(
                original_clause=original,
                risk_description=risk,
            )
        ),
    ]

    logger.info("Generando alternativa para cláusula...")
    response = llm.invoke(messages)
    return response.content


@tool
def answer_question(question: str) -> str:
    """
    Responde preguntas en lenguaje natural sobre el contrato cargado.
    Usa esta tool cuando el usuario haga preguntas sobre el contrato
    como '¿puedo rescindir?', '¿qué pasa si...?', '¿cuáles son mis derechos?'.

    Args:
        question: Pregunta del usuario sobre el contrato
    """
    from langchain_core.messages import HumanMessage, SystemMessage
    from clauseai.agent.llm_factory import get_llm
    from clauseai.prompts.templates import ANSWER_QUESTION_PROMPT, SYSTEM_PROMPT

    contract_text = get_contract_context()
    if not contract_text:
        return "Error: No hay ningún contrato cargado."

    llm = get_llm()
    messages = [
        SystemMessage(content=SYSTEM_PROMPT.format(contract_text=contract_text)),
        HumanMessage(content=ANSWER_QUESTION_PROMPT.format(question=question)),
    ]

    logger.info(f"Respondiendo pregunta: {question[:80]}...")
    response = llm.invoke(messages)
    return response.content


# Lista de tools disponibles para el agente
CLAUSEAI_TOOLS = [analyze_contract, propose_alternative, answer_question]
