# ClauseAI 🏛️
> *"Entiende lo que firmas."*

Agente de IA especializado en análisis y negociación de contratos legales. Sirve tanto a empresas como a personas naturales para cualquier tipo de contrato.

## Características (MVP)

- 📄 Soporte para PDF, DOCX y TXT
- 🔍 Análisis automático de cláusulas riesgosas con nivel de riesgo
- ✏️ Propuestas de redacción alternativa
- 💬 Q&A conversacional sobre el contrato
- 🔄 Compatible con Gemini (Google) y Groq (LLaMA) — ambos gratuitos

## Instalación

```bash
# 1. Clonar y entrar al proyecto
cd clauseai

# 2. Crear entorno virtual
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac/Linux
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Edita .env con tu API key de Google AI Studio o Groq
```

## Obtener API Key gratuita

**Opción A — Gemini (recomendado, 1M tokens de contexto):**
1. Ve a https://aistudio.google.com/app/apikey
2. Crea una key gratuita
3. Agrégala en `.env` como `GOOGLE_API_KEY=...`

**Opción B — Groq (más rápido para demos):**
1. Ve a https://console.groq.com
2. Crea una key gratuita
3. Cambia `LLM_PROVIDER=groq` en `.env` y agrega `GROQ_API_KEY=...`

## Uso

```bash
# Analizar un PDF
python main.py --file contrato.pdf

# Analizar texto directo
python main.py --text "CONTRATO DE SERVICIOS entre..."

# Solo análisis sin modo interactivo
python main.py --file contrato.pdf --analyze-only
```

## Tests

```bash
pytest tests/ -v
```

## Estructura del proyecto

```
clauseai/
├── src/clauseai/
│   ├── agent/
│   │   ├── agent.py          # Orquestador principal
│   │   ├── tools.py          # Tools del agente
│   │   └── llm_factory.py    # Factory de LLMs
│   ├── core/
│   │   └── document_processor.py  # Extracción de texto
│   ├── prompts/
│   │   └── templates.py      # Prompts centralizados
│   └── config.py             # Configuración (pydantic-settings)
├── tests/                    # Tests unitarios
├── contracts_sample/         # Contratos de prueba (no subir al repo)
├── main.py                   # CLI
├── requirements.txt
├── pyproject.toml
└── .env.example
```

## Arquitectura

```
Usuario → CLI/UI → ClauseAIAgent
                        ↓
              ReAct Agent (LangChain)
                        ↓
          ┌─────────────┼─────────────┐
   analyze_contract  propose_alt  answer_question
          └─────────────┼─────────────┘
                        ↓
                  LLM (Gemini / Groq)
```
