"""
ClauseAI - CLI para pruebas del agente.
Uso: python main.py --file ruta/al/contrato.pdf
     python main.py --text "Texto del contrato aquí..."
"""

import argparse
import json
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # Cargar .env antes de importar módulos que usen settings

from clauseai.agent.agent import ClauseAIAgent
from clauseai.core.document_processor import DocumentProcessor, UnsupportedFormatError
from clauseai.config import settings


def setup_logging():
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def print_banner():
    print("""
╔══════════════════════════════════════════╗
║          ClauseAI - MVP v0.1.0           ║
║  Análisis y Negociación de Contratos     ║
╚══════════════════════════════════════════╝
""")


def print_analysis_report(report: dict):
    """Imprime el reporte de análisis de forma legible."""
    print("\n" + "=" * 60)
    print(f"📄 TIPO DE CONTRATO: {report.get('tipo_contrato', 'No identificado').upper()}")
    print(f"👥 PARTES: {', '.join(report.get('partes', []))}")
    print(f"\n📋 RESUMEN:\n   {report.get('resumen_ejecutivo', '')}")

    nivel = report.get("nivel_riesgo_global", "N/A")
    emoji = {"ALTO": "🔴", "MEDIO": "🟡", "BAJO": "🟢"}.get(nivel, "⚪")
    print(f"\n{emoji} NIVEL DE RIESGO GLOBAL: {nivel}")
    print(f"   {report.get('resumen_riesgo_global', '')}")

    clausulas = report.get("clausulas_riesgosas", [])
    if clausulas:
        print(f"\n⚠️  CLÁUSULAS RIESGOSAS ({len(clausulas)} encontradas):\n")
        for c in clausulas:
            nivel_c = c.get("nivel", "?")
            emoji_c = {"ALTO": "🔴", "MEDIO": "🟡", "BAJO": "🟢"}.get(nivel_c, "⚪")
            print(f"  {emoji_c} [{nivel_c}] {c.get('titulo', '')}")
            print(f"     Riesgo: {c.get('riesgo', '')}")
            print(f"     Recomendación: {c.get('recomendacion', '')}\n")

    positivos = report.get("puntos_positivos", [])
    if positivos:
        print("✅ PUNTOS POSITIVOS:")
        for p in positivos:
            print(f"   • {p}")

    print("=" * 60)


def interactive_mode(agent: ClauseAIAgent, last_report: dict = None):
    """Modo conversacional con el agente."""
    print("\n💬 Modo conversacional activo.")
    print("   Comandos disponibles:")
    print("   • 'analizar'         → reporte completo del contrato")
    print("   • 'alternativa N'    → propone redacción alternativa para la cláusula N")
    print("   • 'salir'            → terminar\n")

    # Guardamos el último reporte para referencia rápida de cláusulas
    _last_report = last_report or {}

    while True:
        try:
            user_input = input("Tú: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nHasta luego.")
            break

        if not user_input:
            continue

        if user_input.lower() in ("salir", "exit", "quit"):
            print("Hasta luego.")
            break

        # Comando: analizar
        if user_input.lower() == "analizar":
            print("\nClauseAI: Analizando contrato completo...\n")
            report = agent.quick_analyze()
            _last_report = report
            if "raw_response" in report:
                print(report["raw_response"])
            else:
                print_analysis_report(report)

        # Comando: alternativa N
        elif user_input.lower().startswith("alternativa"):
            parts = user_input.split()
            clausulas = _last_report.get("clausulas_riesgosas", [])

            if len(parts) < 2 or not parts[1].isdigit():
                if clausulas:
                    print(f"\nClauseAI: Especifica el número de cláusula (1 a {len(clausulas)}).")
                    print("Ejemplo: 'alternativa 1'\n")
                else:
                    print("\nClauseAI: Primero ejecuta 'analizar' para ver las cláusulas.\n")
                continue

            idx = int(parts[1]) - 1
            if idx < 0 or idx >= len(clausulas):
                print(f"\nClauseAI: Número inválido. Hay {len(clausulas)} cláusula(s).\n")
                continue

            clausula = clausulas[idx]
            print(f"\nClauseAI: Generando alternativa para '{clausula.get('titulo', '')}'...\n")

            import json as _json
            clause_info = _json.dumps({
                "texto_original": clausula.get("texto_original", ""),
                "riesgo": clausula.get("riesgo", ""),
            })
            from clauseai.agent.tools import propose_alternative
            response = propose_alternative.invoke(clause_info)
            print(response)

        # Pregunta libre al agente
        else:
            print("\nClauseAI: ", end="", flush=True)
            response = agent.chat(user_input)
            print(response)

        print()


def main():
    setup_logging()
    print_banner()

    parser = argparse.ArgumentParser(
        description="ClauseAI - Analiza y negocia contratos con IA"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", "-f", help="Ruta al archivo del contrato (PDF, DOCX, TXT)")
    group.add_argument("--text", "-t", help="Texto del contrato directamente")

    parser.add_argument(
        "--analyze-only", "-a",
        action="store_true",
        help="Solo ejecutar análisis y salir (sin modo interactivo)",
    )
    args = parser.parse_args()

    # ─── Cargar contrato ─────────────────────────────────────────────────
    processor = DocumentProcessor()
    try:
        if args.file:
            print(f"📂 Cargando archivo: {args.file}")
            contract_text = processor.load(args.file)
        else:
            contract_text = processor.load_from_text(args.text)

        chars = len(contract_text)
        print(f"✅ Contrato cargado ({chars:,} caracteres)")

        if chars > settings.max_contract_chars:
            print(f"⚠️  El contrato es muy largo ({chars:,} chars). "
                  f"Se truncará a {settings.max_contract_chars:,} chars.")
            contract_text = contract_text[: settings.max_contract_chars]

    except (FileNotFoundError, UnsupportedFormatError, ValueError) as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

    # ─── Inicializar agente ───────────────────────────────────────────────
    print(f"🤖 Iniciando agente con {settings.llm_provider.upper()} ({settings.active_model})...")
    agent = ClauseAIAgent()
    agent.load_contract(contract_text)

    # ─── Análisis inicial automático ──────────────────────────────────────
    print("\n🔍 Ejecutando análisis inicial del contrato...\n")
    report = agent.quick_analyze()
    if "raw_response" in report:
        print(report["raw_response"])
    else:
        print_analysis_report(report)

    if args.analyze_only:
        return

    # ─── Modo conversacional ──────────────────────────────────────────────
    interactive_mode(agent, last_report=report)


if __name__ == "__main__":
    main()
