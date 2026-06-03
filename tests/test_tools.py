"""Tests unitarios para las tools del agente."""

import pytest
from unittest.mock import MagicMock, patch
from clauseai.agent.tools import set_contract_context, get_contract_context


class TestContractContext:
    def test_set_y_get_contrato(self):
        texto = "Este es el contrato de prueba."
        set_contract_context(texto)
        assert get_contract_context() == texto

    def test_contexto_vacio_por_defecto(self):
        set_contract_context("")
        assert get_contract_context() == ""

    def test_sobreescribe_contrato_anterior(self):
        set_contract_context("Contrato 1")
        set_contract_context("Contrato 2")
        assert get_contract_context() == "Contrato 2"


class TestAnalyzeTool:
    def test_sin_contrato_retorna_error(self):
        from clauseai.agent.tools import analyze_contract
        set_contract_context("")
        result = analyze_contract.invoke("")
        assert "No hay ningún contrato" in result

    @patch("clauseai.agent.tools.get_llm")
    def test_con_contrato_llama_al_llm(self, mock_get_llm):
        from clauseai.agent.tools import analyze_contract

        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(
            content='{"tipo_contrato": "laboral", "clausulas_riesgosas": []}'
        )
        mock_get_llm.return_value = mock_llm

        set_contract_context("Contrato de trabajo entre empresa y empleado.")
        result = analyze_contract.invoke("")

        assert mock_llm.invoke.called
        assert "tipo_contrato" in result


class TestAnswerQuestionTool:
    def test_sin_contrato_retorna_error(self):
        from clauseai.agent.tools import answer_question
        set_contract_context("")
        result = answer_question.invoke("¿Puedo renunciar sin previo aviso?")
        assert "No hay ningún contrato" in result

    @patch("clauseai.agent.tools.get_llm")
    def test_pregunta_llama_al_llm(self, mock_get_llm):
        from clauseai.agent.tools import answer_question

        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(
            content="Según el contrato, puedes renunciar con 30 días de anticipación."
        )
        mock_get_llm.return_value = mock_llm

        set_contract_context("Cláusula de rescisión: 30 días de aviso previo.")
        result = answer_question.invoke("¿Cuántos días debo avisar?")

        assert mock_llm.invoke.called
        assert len(result) > 0
