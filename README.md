# FactCheck v2

**AI-powered fact-checking tool with server-side security** — takes a claim in natural language and returns a structured verdict (verified / no information / not verifiable), cross-checked in real time against recognized outlets (El País, BBC Mundo, Reuters, EFE, El Comercio, CNN en Español, among others) via live web search, not static model memory.

**Herramienta de verificación de hechos con IA y seguridad server-side** — recibe una afirmación en lenguaje natural y devuelve un veredicto estructurado (verificado / sin información / no verificable), contrastado en tiempo real contra medios reconocidos (El País, BBC Mundo, Reuters, EFE, El Comercio, CNN en Español, entre otros) mediante búsqueda web en vivo, no memoria estática del modelo.

🔗 **Live demo / Demo en vivo:** [factcheck-v2.onrender.com](https://factcheck-v2.onrender.com)
📄 **Full case study (ES/EN) / Caso de estudio completo:** [CASE_STUDY.md](./CASE_STUDY.md)

---

## Features / Funcionalidades

- Structured verdict with confidence level (0-100%), topic category, summary, and named sources with URLs / Veredicto estructurado con nivel de confianza (0-100%), categoría temática, resumen y fuentes citadas con nombre y URL
- Real-time web search on every query — no reliance on the model's training cutoff / Búsqueda web en tiempo real en cada consulta — sin depender del corte de entrenamiento del modelo
- API key kept server-side only, never exposed to the browser (fixes the v1 architecture) / Clave de API solo en el servidor, nunca expuesta al navegador (corrige la arquitectura de la v1)
- Input sanitization (strips HTML tags and `javascript:` schemes) and simple in-memory rate limiting (10s per IP) / Saneamiento de input (elimina tags HTML y esquemas `javascript:`) y rate limiting simple en memoria (10s por IP)

## Tech stack

`Python 3.10` `Flask 3.0` `Claude API` (Anthropic, with built-in web search tool) `gunicorn` · Hosted on **Render** · Editorial/Press visual identity

## Running locally / Ejecutar en local

```bash
pip install -r requirements.txt
cp .env.example .env  # add your ANTHROPIC_API_KEY
python app.py
```

## Data & privacy / Datos y privacidad

Public fact-checking project — no client or employer data. Operates under the right of quotation (Spanish IP law, art. 32.1 LPI): short attributed excerpts, no storing or republishing full articles. / Proyecto público de verificación de hechos — sin datos de clientes ni empleadores. Opera bajo el derecho de cita (art. 32.1 LPI): fragmentos breves con atribución, sin almacenar ni republicar artículos completos.

## Status / Estado

Deployed and verified end-to-end. This is the v2 rebuild of an earlier client-side prototype that exposed the API key in the browser — see [CASE_STUDY.md](./CASE_STUDY.md) for the full breakdown of the problem, the v2 architecture decisions, and a real security incident during deployment (key exposed in a screenshot, rotated immediately).

Desplegado y verificado end-to-end. Es la reconstrucción v2 de un prototipo anterior client-side que exponía la clave de API en el navegador — ver [CASE_STUDY.md](./CASE_STUDY.md) para el detalle completo del problema, las decisiones de arquitectura de la v2, y un incidente de seguridad real durante el despliegue (clave expuesta en una captura, rotada de inmediato).

---

**Author / Autor:** Juan Carlos Delgado — [Portfolio](https://jcdelgadop.github.io) · [LinkedIn](https://linkedin.com/in/juan-carlos-delgado)
