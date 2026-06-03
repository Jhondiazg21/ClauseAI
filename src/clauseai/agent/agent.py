"""
Agente principal de ClauseAI.
Orquesta las tools usando ReAct (Reasoning + Acting).
"""

import json
import logging
from typing import Optional

from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory

from clauseai.agent.tools import CLAUSEAI_TOOLS, set_contract_context
from clauseai.agent.llm_factory import get_llm

logger = logging.getLogger(__name__)

# Prompt ReAct adaptado a ClauseAI
REACT_PROMPT = PromptTemplate.from_template("""Eres ClauseAI, un agente experto en análisis de contratos legales.
Tienes acceso a las siguientes herramientas:

{tools}

Para responder, usa el siguiente formato:

Question: la pregunta o solicitud del usuario
Thought: razona qué herramienta usar y por qué
Action: el nombre exacto de la herramienta a usar ({tool_names})
Action Input: el input para la herramienta
Observation: el resultado de la herramienta
... (repite Thought/Action/Action Input/Observation si necesitas más pasos)
Thought: ya tengo la respuesta final
Final Answer: la respuesta completa y clara para el usuario

Historial de conversación:
{chat_history}

Question: {input}
Thought: {agent_scratchpad}""")


class ClauseAIAgent:
    """Agente conversacional para análisis y negociación de contratos."""

    def __init__(self):
        self._executor: Optional[AgentExecutor] = None
        self._memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=False,
        )
        self._contract_loaded = False

    def load_contract(self, text: str) -> None:
        """
        Carga el contrato en el contexto del agente.
        Debe llamarse antes de cualquier interacción.
        """
        set_contract_context(text)
        self._contract_loaded = True
        # Reiniciar memoria al cargar nuevo contrato
        self._memory.clear()
        self._executor = self._build_executor()
        logger.info("Contrato cargado. Agente listo.")

    def chat(self, user_input: str) -> str:
        """
        Procesa un mensaje del usuario y retorna la respuesta del agente.

        Args:
            user_input: Mensaje o pregunta del usuario

        Returns:
            Respuesta del agente como string
        """
        if not self._contract_loaded:
            return (
                "⚠️ No hay ningún contrato cargado. "
                "Por favor carga un contrato primero con load_contract()."
            )

        if self._executor is None:
            self._executor = self._build_executor()

        try:
            result = self._executor.invoke({"input": user_input})
            return result.get("output", "No se pudo generar una respuesta.")
        except Exception as e:
            logger.error(f"Error en el agente: {e}", exc_info=True)
            return f"Error procesando tu solicitud: {str(e)}"

    def quick_analyze(self) -> dict:
        """
        Ejecuta un análisis completo del contrato y retorna el resultado como dict.
        Útil para obtener el reporte inicial sin conversación.
        """
        if not self._contract_loaded:
            raise RuntimeError("No hay contrato cargado.")

        from clauseai.agent.tools import analyze_contract
        raw = analyze_contract.invoke("")

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"raw_response": raw}

    def reset(self) -> None:
        """Reinicia el agente (nueva sesión)."""
        self._memory.clear()
        self._contract_loaded = False
        set_contract_context("")
        logger.info("Agente reiniciado.")

    def _build_executor(self) -> AgentExecutor:
        llm = get_llm()
        agent = create_react_agent(llm, CLAUSEAI_TOOLS, REACT_PROMPT)
        return AgentExecutor(
            agent=agent,
            tools=CLAUSEAI_TOOLS,
            memory=self._memory,
            verbose=True,         # Mostrar razonamiento en consola
            max_iterations=5,     # Evitar loops infinitos
            handle_parsing_errors=True,
        )
