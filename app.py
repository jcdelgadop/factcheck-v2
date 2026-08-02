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

def sanitize(text):
    """Limpia el input de tags HTML y esquemas javascript maliciosos."""
    if not text:
        return ""
    # Remover tags HTML
    clean_text = re.sub(r'<[^>]*>', '', text)
    # Remover esquemas javascript:
    clean_text = re.sub(r'(?i)javascript:', '', clean_text)
    return clean_text.strip()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/verificar', methods=['POST'])
def verificar():
    # Obtener API Key de Anthropic desde el entorno
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return jsonify({"error": {"message": "API Key de Anthropic no configurada en el servidor."}}), 500

    # Rate limiting simple basado en IP
    client_ip = request.remote_addr
    now = time.time()
    last_check = rate_limits.get(client_ip, 0)
    
    if now - last_check < RATE_LIMIT_SECONDS:
        wait_time = int(RATE_LIMIT_SECONDS - (now - last_check))
        return jsonify({"error": {"message": f"Espera {wait_time}s entre consultas."}}), 429
        
    data = request.get_json()
    if not data or 'claim' not in data:
        return jsonify({"error": {"message": "No se proporcionó ninguna afirmación para verificar."}}), 400
        
    raw_claim = data['claim']
    claim = sanitize(raw_claim)
    
    if not claim or len(claim) < 5:
        return jsonify({"error": {"message": "Ingresa una afirmación válida para verificar."}}), 400
        
    # Actualizar rate limit
    rate_limits[client_ip] = now
    
    # Hacer la petición a Anthropic
    anthropic_url = "https://api.anthropic.com/v1/messages"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "anthropic-dangerous-direct-browser-access": "true" # Mantenemos por si acaso, aunque ahora llamamos desde backend
    }
    
    payload = {
        "model": "claude-sonnet-4-6", # Mantenido según el original
        "max_tokens": 1500,
        "tools": [{"type": "web_search_20250305", "name": "web_search"}],
        "messages": [{
            "role": "user",
            "content": f"""Eres un verificador de hechos profesional para medios en español. Verifica la siguiente afirmación buscando en fuentes confiables (El País, BBC Mundo, Reuters, EFE, El Comercio, CNN en Español y otros medios reconocidos).

Afirmación a verificar: "{claim}"

Responde ÚNICAMENTE con un JSON válido, sin markdown, sin backticks, con esta estructura exacta:
{{
  "veredicto": "verificado" | "sin_informacion" | "no_verificable",
  "confianza": número entre 0 y 100,
  "categoria": "política" | "economía" | "ciencia" | "tecnología" | "salud" | "deportes" | "sociedad" | "otro",
  "resumen": "explicación breve del resultado en 2-3 oraciones",
  "fuentes": [{{"nombre": "nombre del medio", "url": "url si disponible"}}],
  "afirmacion_original": "{claim[:200]}"
}}"""
        }]
    }
    
    try:
        response = requests.post(anthropic_url, headers=headers, json=payload)
        response_data = response.json()
        
        if response.status_code != 200:
            return jsonify({"error": {"message": response_data.get("error", {}).get("message", "Error de la API de Anthropic")}}), response.status_code
            
        # Extraer el texto de la respuesta de Anthropic
        result_text = ""
        if "content" in response_data:
            for block in response_data["content"]:
                if block.get("type") == "text" and "text" in block:
                    result_text += block["text"]
                    
        # Retornar el texto directo (que debería ser JSON)
        return jsonify({"result_text": result_text})
        
    except Exception as e:
        print(f"Error procesando la solicitud: {e}")
        return jsonify({"error": {"message": "Error al procesar la respuesta del servidor."}}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
