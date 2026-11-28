import json
import os
import re
import time
from flask import Flask, request, jsonify, render_template
import requests
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

app = Flask(__name__)

# Diccionario simple para rate limiting en memoria (por IP)
# En producción se usaría Redis o similar
rate_limits = {}
RATE_LIMIT_SECONDS = 10
DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"


def sanitize(text):
    """Limpia el input de tags HTML y esquemas javascript maliciosos."""
    if not text:
        return ""
    # Remover tags HTML
    clean_text = re.sub(r'<[^>]*>', '', text)
    # Remover esquemas javascript:
    clean_text = re.sub(r'(?i)javascript:', '', clean_text)
    return clean_text.strip()


def extract_json_object(raw_text):
    """Extrae un objeto JSON desde texto potencialmente envuelto en markdown."""
    cleaned = re.sub(r'```(?:json)?', '', raw_text or '', flags=re.IGNORECASE).replace('```', '').strip()
    try:
        return json.loads(cleaned)
    except (json.JSONDecodeError, TypeError):
        match = re.search(r'\{[\s\S]*\}', cleaned)
        if not match:
            return None
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None


def extract_grounding_sources(candidate):
    """Extrae fuentes web reales desde groundingMetadata de Gemini."""
    sources = []
    seen = set()
    metadata = candidate.get("groundingMetadata") or {}
    for chunk in metadata.get("groundingChunks") or []:
        web = chunk.get("web") or {}
        url = (web.get("uri") or "").strip()
        title = (web.get("title") or url).strip()
        if not title:
            continue
        key = (title.lower(), url)
        if key in seen:
            continue
        seen.add(key)
        sources.append({"nombre": title, "url": url})
    return sources


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/verificar', methods=['POST'])
def verificar():
    # Obtener API Key de Gemini desde el entorno
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": {"message": "API Key de Gemini no configurada en el servidor."}}), 500

    # Rate limiting simple basado en IP
    client_ip = request.remote_addr
    now = time.time()
    last_check = rate_limits.get(client_ip, 0)

    if now - last_check < RATE_LIMIT_SECONDS:
        wait_time = int(RATE_LIMIT_SECONDS - (now - last_check))
        return jsonify({"error": {"message": f"Espera {wait_time}s entre consultas."}}), 429

    data = request.get_json(silent=True)
    if not data or 'claim' not in data:
        return jsonify({"error": {"message": "No se proporcionó ninguna afirmación para verificar."}}), 400

    raw_claim = data['claim']
    claim = sanitize(raw_claim)

    if not claim or len(claim) < 5:
        return jsonify({"error": {"message": "Ingresa una afirmación válida para verificar."}}), 400

    # Actualizar rate limit
    rate_limits[client_ip] = now

    # Hacer la petición a Gemini API con Google Search grounding
    model = os.environ.get("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }

    prompt = f"""Eres un verificador de hechos profesional para medios en español. Verifica la siguiente afirmación buscando en fuentes confiables (El País, BBC Mundo, Reuters, EFE, El Comercio, CNN en Español y otros medios reconocidos).

Afirmación a verificar: "{claim}"

Responde ÚNICAMENTE con un JSON válido, sin markdown, sin backticks y sin texto adicional antes o después, con esta estructura exacta:
{{
  "veredicto": "verificado" | "sin_informacion" | "no_verificable",
  "confianza": número entre 0 y 100,
  "categoria": "política" | "economía" | "ciencia" | "tecnología" | "salud" | "deportes" | "sociedad" | "otro",
  "resumen": "explicación breve del resultado en 2-3 oraciones",
  "fuentes": [{{"nombre": "nombre del medio", "url": "url si disponible"}}],
  "afirmacion_original": "{claim[:200]}"
}}"""

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "tools": [{"google_search": {}}],
        "generationConfig": {
            "maxOutputTokens": 1500,
            "temperature": 0.1
        }
    }

    try:
        response = requests.post(gemini_url, headers=headers, json=payload, timeout=45)
        if response.status_code in (400, 403, 429):
            # En claves de capa gratuita sin facturación, google_search tiene cuota 0 (429):
            # reintentar automáticamente sin la herramienta google_search
            fallback_payload = {
                "contents": payload["contents"],
                "generationConfig": payload["generationConfig"],
            }
            response = requests.post(gemini_url, headers=headers, json=fallback_payload, timeout=45)
        response_data = response.json()

        if response.status_code != 200:
            err_msg = response_data.get("error", {}).get("message", "Error de la API de Gemini")
            return jsonify({"error": {"message": err_msg}}), response.status_code

        candidates = response_data.get("candidates") or []
        if not candidates:
            return jsonify({"error": {"message": "La API de Gemini no devolvió resultados."}}), 502

        candidate = candidates[0]
        parts = (candidate.get("content") or {}).get("parts") or []
        result_text = "".join(part.get("text", "") for part in parts if isinstance(part, dict))

        parsed = extract_json_object(result_text)
        if isinstance(parsed, dict):
            if not parsed.get("fuentes"):
                grounding_sources = extract_grounding_sources(candidate)
                if grounding_sources:
                    parsed["fuentes"] = grounding_sources
            parsed.setdefault("afirmacion_original", claim[:200])
            result_text = json.dumps(parsed, ensure_ascii=False)

        return jsonify({"result_text": result_text})

    except requests.Timeout:
        return jsonify({"error": {"message": "Tiempo de espera agotado al consultar la API de Gemini."}}), 504
    except Exception as e:
        print(f"Error procesando la solicitud: {e}")
        return jsonify({"error": {"message": "Error al procesar la respuesta del servidor."}}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
