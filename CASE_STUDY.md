# FactCheck — Caso de Estudio (ES) / Case Study (EN)

Autor / Author: Juan Carlos Delgado
Demo en vivo / Live demo: https://factcheck-v2.onrender.com
Portfolio: jcdelgadop.github.io

Nota: proyecto público de verificación de hechos, sin datos de clientes ni empleadores — contrasta afirmaciones contra fuentes periodísticas públicas. / Public fact-checking project, no client or employer data — checks claims against public journalistic sources.

---

## 🇪🇸 Español

### Problema

La desinformación se propaga más rápido que la verificación humana, y las herramientas de fact-checking existentes suelen ser lentas (revisión editorial manual) o poco transparentes sobre sus fuentes. Quien lee una afirmación dudosa en redes o WhatsApp no tiene una forma rápida y confiable de contrastarla contra medios serios sin abrir varias pestañas y comparar por su cuenta.

La v1 (publicada en jcdelgadop.github.io) tenía una limitación real de arquitectura: llamaba a la API de Anthropic directamente desde el navegador, con la clave introducida por el propio usuario — sin backend, sin control de abuso, exponiendo la clave a cualquiera que abriera las herramientas de desarrollador. Por esa razón se mantuvo fuera de candidaturas activas como pieza de portfolio.

### Solución

FactCheck recibe una afirmación en lenguaje natural y devuelve un veredicto estructurado — verificado / sin información / no verificable — con nivel de confianza (0-100%), categoría temática, resumen de 2-3 frases y las fuentes concretas consultadas, contrastando siempre contra varios medios reconocidos (El País, BBC Mundo, Reuters, EFE, El Comercio, CNN en Español, entre otros), nunca contra un único diario.

### Decisiones técnicas de la versión 2

La v2 resolvió el problema de fondo de la v1 (clave expuesta en el navegador) con una reconstrucción completa, no un parche:

**Backend real con Flask:** la clave de Anthropic vive en el servidor (variable de entorno), nunca llega al navegador. El endpoint `/api/verificar` sanea el input (elimina tags HTML y esquemas `javascript:`) y aplica rate limiting simple en memoria (10 segundos entre consultas por IP) para frenar abuso básico sin infraestructura adicional tipo Redis — proporcional al volumen real de un proyecto de portfolio.

**Verificación con búsqueda web real, no memoria del modelo:** cada consulta usa la API de Claude con la herramienta de búsqueda web integrada, así que el veredicto se basa en fuentes actuales, no en el conocimiento estático de entrenamiento del modelo — crítico en un verificador de hechos, donde una afirmación sobre una elección o una cifra económica reciente sería imposible de contrastar solo con memoria.

**Salida estructurada y verificable:** la respuesta exige un JSON con estructura fija (veredicto, confianza, categoría, resumen, fuentes con nombre y URL), no texto libre — permite que la interfaz muestre las fuentes citadas como parte del resultado, no como una afirmación sin respaldo.

**Identidad visual Editorial/Prensa:** dirección visual generada para transmitir seriedad periodística, coherente con el propósito de la herramienta.

**Despliegue en Render con gunicorn:** primer proyecto del portfolio en validar este patrón de hosting, reutilizado después tal cual en PolicyCheck (mismo proveedor, Procfile equivalente), para no fragmentar el stack.

**Incidente de seguridad real y su resolución:** durante el despliegue, la `ANTHROPIC_API_KEY` quedó visible por accidente en una captura de pantalla. Se rotó de inmediato en el panel de Anthropic y se confirmó el funcionamiento con la clave nueva antes de dar el despliegue por cerrado — la prueba práctica de por qué la clave vive en el servidor y no en el cliente.

### Nota sobre derechos de autor

FactCheck opera bajo el derecho de cita (art. 32.1 LPI): consultas puntuales, fragmentos breves citados con atribución a la fuente original, sin almacenar ni republicar artículos completos — el mismo principio que usan verificadores reales como Maldita.es o Newtral. No es press clipping, que sí requiere licencia.

### Impacto

| Métrica | v1 | v2 |
|---|---|---|
| Clave de API | Expuesta en el navegador | Server-side, nunca visible al cliente |
| Fuente del veredicto | Conocimiento estático del modelo | Búsqueda web en tiempo real |
| Formato de salida | Texto libre | JSON estructurado y verificable |
| Apto para candidaturas activas | No (riesgo de seguridad) | Sí |
| Caso real verificado | — | 98-99% de confianza en afirmaciones económicas y electorales recientes |

### Stack técnico

Python 3.10, Flask, API de Claude (Anthropic) con herramienta de búsqueda web integrada, arquitectura backend con variables de entorno server-side, gunicorn, Render (hosting). Identidad visual Editorial/Prensa.

### Estado actual

Desplegado en vivo y verificado de punta a punta: consulta real sobre una afirmación económica (PIB de España, 98% de confianza) y otra electoral (elecciones Vox, 99% de confianza), ambas correctamente clasificadas con fuentes citadas. Clave de API rotada tras una exposición accidental durante el despliegue, confirmada funcionando con la clave nueva. Sin pendientes técnicos.

---

## 🇬🇧 English

### Problem

Misinformation spreads faster than human fact-checking, and existing fact-checking tools tend to be slow (manual editorial review) or opaque about their sources. Someone reading a questionable claim on social media or WhatsApp has no fast, reliable way to cross-check it against serious media without opening several tabs and comparing manually.

V1 (published at jcdelgadop.github.io) had a real architectural limitation: it called the Anthropic API directly from the browser, with the key entered by the user themselves — no backend, no abuse control, exposing the key to anyone who opened developer tools. For that reason it stayed out of active job applications as a portfolio piece.

### Solution

FactCheck takes a claim in natural language and returns a structured verdict — verified / no information / not verifiable — with a confidence level (0-100%), topic category, a 2-3 sentence summary, and the specific sources consulted, always cross-checking against several recognized outlets (El País, BBC Mundo, Reuters, EFE, El Comercio, CNN en Español, among others), never a single publication.

### V2 technical decisions

V2 solved V1's root problem (key exposed in the browser) with a full rebuild, not a patch:

**Real backend with Flask:** the Anthropic key lives on the server (environment variable), never reaching the browser. The `/api/verificar` endpoint sanitizes input (strips HTML tags and `javascript:` schemes) and applies simple in-memory rate limiting (10 seconds between requests per IP) to curb basic abuse without extra infrastructure like Redis — proportional to the real traffic of a portfolio project.

**Verification via real web search, not model memory:** every query uses the Claude API with the built-in web search tool, so the verdict is based on current sources, not the model's static training knowledge — critical for a fact-checker, where a claim about a recent election or economic figure would be impossible to verify from memory alone.

**Structured, verifiable output:** the response requires a fixed-shape JSON (verdict, confidence, category, summary, sources with name and URL), not free text — this lets the interface display the cited sources as part of the result, not as an unsupported claim.

**Editorial/Press visual identity:** a visual direction generated to convey journalistic seriousness, consistent with the tool's purpose.

**Deployment on Render with gunicorn:** the first portfolio project to validate this hosting pattern, later reused as-is in PolicyCheck (same provider, equivalent Procfile), to avoid fragmenting the stack.

**A real security incident and its resolution:** during deployment, `ANTHROPIC_API_KEY` was accidentally exposed in a screenshot. It was rotated immediately in the Anthropic console and confirmed working with the new key before the deployment was considered closed — a real-world demonstration of why the key belongs on the server, not the client.

### Note on copyright

FactCheck operates under the right of quotation (Spanish IP law, art. 32.1 LPI): on-demand queries, short excerpts cited with attribution to the original source, no storing or republishing full articles — the same principle used by real fact-checkers like Maldita.es or Newtral. This is not press clipping, which does require a license.

### Impact

| Metric | v1 | v2 |
|---|---|---|
| API key | Exposed in the browser | Server-side, never visible to the client |
| Verdict source | Static model knowledge | Real-time web search |
| Output format | Free text | Structured, verifiable JSON |
| Fit for active job applications | No (security risk) | Yes |
| Real verified case | — | 98-99% confidence on recent economic and electoral claims |

### Tech stack

Python 3.10, Flask, Claude API (Anthropic) with built-in web search tool, backend architecture with server-side environment variables, gunicorn, Render (hosting). Editorial/Press visual identity.

### Current status

Deployed live and verified end-to-end: a real query on an economic claim (Spain's GDP, 98% confidence) and an electoral one (Vox elections, 99% confidence), both correctly classified with cited sources. API key rotated after an accidental exposure during deployment, confirmed working with the new key. No technical pending items.
