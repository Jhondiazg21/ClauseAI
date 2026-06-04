# ClauseAI — Guión de Video Presentación
> Duración estimada: 7–9 minutos | Demo en vivo incluida

---

## ANTES DE GRABAR — Checklist

- [ ] Streamlit corriendo en `http://localhost:8501`
- [ ] Contrato de ejemplo copiado y listo para pegar
- [ ] Terminal abierta en la carpeta `clauseai` (por si muestras la CLI)
- [ ] Navegador con la UI en pantalla completa
- [ ] Micrófono probado
- [ ] Grabador de pantalla activo (OBS, Loom, o Windows + G)

---

## PARTE 1 — Introducción al problema (1 min)

> 🎙️ Lo que dices:

"Hola, mi nombre es Jhon y hoy voy a presentar mi proyecto final del curso de LLMs:
**ClauseAI**, un agente especializado en análisis y negociación de contratos legales.

El problema que resuelve es real y muy común: la mayoría de personas firma contratos
sin entender lo que dice. No tienen acceso a un abogado, el lenguaje legal es complejo,
y una cláusula mal negociada puede costar tiempo, dinero o derechos importantes.

ClauseAI actúa como un asistente legal inteligente que lee el contrato por ti,
identifica los riesgos, te los explica en lenguaje simple, y propone redacciones
alternativas más favorables. Funciona para cualquier tipo de contrato: laboral,
arrendamiento, servicios, NDA, compraventa, lo que sea."

---

## PARTE 2 — Arquitectura y metodología (2 min)

> 🎙️ Lo que dices (puedes mostrar el README o un diagrama mientras hablas):

"Hablemos de cómo está construido. ClauseAI usa un patrón de agente llamado **ReAct**,
que significa Reasoning and Acting — el modelo razona sobre qué acción tomar, ejecuta
una herramienta, observa el resultado, y decide si necesita hacer algo más.

El agente tiene tres herramientas especializadas:

**Primera: analyze_contract.** Esta es la herramienta central. Recibe el texto completo
del contrato y devuelve un JSON estructurado con el tipo de contrato, las partes
involucradas, y las cláusulas riesgosas clasificadas por nivel: alto, medio o bajo.

**Segunda: propose_alternative.** Cuando encontramos una cláusula problemática, esta
herramienta genera una redacción alternativa más equilibrada, explica qué cambió y
por qué, y ofrece una versión mínima aceptable en caso de que la contraparte rechace
la propuesta completa.

**Tercera: answer_question.** Permite al usuario hacer preguntas en lenguaje natural
sobre el contrato. Por ejemplo: ¿puedo renunciar sin previo aviso? ¿qué pasa si no
cumplo la cláusula 5? El agente responde basándose exclusivamente en el texto del contrato.

El stack tecnológico es 100% gratuito: usamos **LangChain** como framework del agente,
**Groq con LLaMA 3.3 70B** como modelo de lenguaje, **PyMuPDF** para extraer texto
de PDFs, y **Streamlit** para la interfaz web.

Los prompts están centralizados en un módulo separado, la configuración usa
**pydantic-settings** para leer variables de entorno de forma segura, y el proyecto
sigue buenas prácticas: src layout, entorno virtual, .gitignore que excluye el .env,
tests unitarios, y control de versiones en GitHub."

---

## PARTE 3 — Demo en vivo (3–4 min)

> 🖥️ Cambia a la pantalla de Streamlit

### 3a. Mostrar la pantalla de bienvenida (20 seg)

"Esta es la interfaz de ClauseAI. En el panel izquierdo podemos subir un archivo PDF,
DOCX o TXT, o simplemente pegar el texto del contrato directamente.
Vamos a usar un contrato de prestación de servicios que preparé para la demo."

### 3b. Pegar el contrato y analizar (40 seg)

> *Pega el texto del contrato de ejemplo en el área de texto*
> *Clic en "Analizar contrato"*

"Le damos en 'Analizar contrato' y el agente comienza a trabajar..."

> *Esperar el resultado*

"Como pueden ver, en segundos el agente identificó que es un contrato de servicios
profesionales, detectó el nivel de riesgo global — que en este caso es ALTO —
y encontró varias cláusulas problemáticas."

### 3c. Recorrer el reporte (60 seg)

> *Muestra cada cláusula expandida*

"Aquí vemos la **Cláusula 2**, sobre terminación del contrato. El agente la marcó
como riesgo ALTO porque el contratante puede terminar el contrato en cualquier momento
sin previo aviso y sin indemnización. Eso es una cláusula completamente unilateral.

La **Cláusula 3** también es riesgo ALTO: el contratante puede modificar los honorarios
con solo 24 horas de aviso. Eso no es negociable en términos razonables.

La **Cláusula 6**, la no competencia por 5 años a nivel internacional, es
desproporcionada. El agente lo detecta y recomienda negociarla."

### 3d. Proponer alternativa (50 seg)

> *Clic en "Proponer redacción alternativa" en la Cláusula 2*

"Ahora viene la parte de negociación. Hago clic en 'Proponer redacción alternativa'
para la cláusula de terminación..."

> *Esperar resultado*

"El agente propone una versión equilibrada que incluye un período de preaviso de
30 días y una indemnización proporcional. También entrega una versión mínima aceptable
para cuando la contraparte no acepta todo. Esto es exactamente lo que haría un abogado
en una negociación real."

### 3e. Hacer una pregunta al agente (50 seg)

> *Cambiar al tab "Consultar al agente"*
> *Escribir: "¿Si el contratante cambia mis honorarios mañana, qué puedo hacer?"*

"Ahora vamos al modo conversacional. Le pregunto al agente..."

> *Esperar respuesta*

"Perfecto. El agente cita exactamente la cláusula relevante del contrato, explica
las implicaciones, y recomienda qué hacer. Todo basado exclusivamente en el texto
del contrato que subimos."

---

## PARTE 4 — Reflexión técnica y conclusiones (1 min)

> 🎙️ Lo que dices:

"Quiero destacar algunas decisiones de diseño que tomé durante el desarrollo.

Primero, separé los prompts del código en un módulo propio. Esto es importante porque
los prompts en un agente son tan críticos como el código mismo — necesitan versionarse,
iterarse y mantenerse de forma independiente.

Segundo, diseñé el agente para ser agnóstico al proveedor de LLM. Cambiando una
línea en el archivo de configuración, el sistema funciona con Gemini, Groq, o
cualquier proveedor compatible con LangChain. Eso es resiliencia.

Tercero, el análisis devuelve JSON estructurado, no texto libre. Eso permite que
la interfaz renderice el reporte de forma visual y que en el futuro se pueda
integrar con otras herramientas.

Como trabajo futuro, el agente podría incorporar RAG con una base de conocimiento
legal por país o industria, agregar soporte para comparar múltiples versiones de
un mismo contrato, o integrarse con plataformas de firma digital.

ClauseAI demuestra que con las herramientas correctas y un diseño bien pensado,
es posible construir un agente especializado útil, funcional y profesional usando
únicamente recursos gratuitos. Gracias."

---

## TIPS PARA GRABAR

- Habla despacio, especialmente en la parte técnica
- Cuando hagas la demo, espera a que cargue antes de seguir hablando
- Si el agente tarda, di "mientras el modelo procesa..." y explica qué está haciendo
- No necesitas leer el guión palabra por palabra — úsalo como referencia
- El video puede ser entre 7 y 10 minutos, no te preocupes si pasas los 5

## ESTRUCTURA DE TIEMPO SUGERIDA

| Parte | Contenido | Tiempo |
|---|---|---|
| 1 | Introducción al problema | ~1:00 |
| 2 | Arquitectura y metodología | ~2:00 |
| 3a-b | Demo: cargar contrato | ~1:00 |
| 3c-d | Demo: reporte + alternativas | ~1:30 |
| 3e | Demo: chat con el agente | ~1:00 |
| 4 | Conclusiones | ~1:00 |
| **Total** | | **~7:30** |
