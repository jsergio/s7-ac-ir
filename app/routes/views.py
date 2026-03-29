import requests
from flask import Blueprint, render_template, current_app, jsonify

# Criamos o blueprint sem prefixo interno
views_bp = Blueprint('views', __name__)

last_known_temp = "--"

@views_bp.route('/')
def index():
    # Isso busca o arquivo em dashboard/templates/index.html
    return render_template('index.html')

@views_bp.route('/api/ac/temp-up', methods=['POST'])
def ac_temp_up():
    try:
        sucesso = current_app.controle_ac.temp_up()
        return jsonify({
            "status": "sucesso" if sucesso else "erro",
            "temperatura": current_app.controle_ac.temperatura_atual
        })
    except Exception as e:
        print(f"Erro no temp-up: {e}")
        return jsonify({"status": "erro", "temperatura": "--"}), 500

@views_bp.route('/api/ac/temp-down', methods=['POST'])
def ac_temp_down():
    try:
        sucesso = current_app.controle_ac.temp_down()
        return jsonify({
            "status": "sucesso" if sucesso else "erro",
            "temperatura": current_app.controle_ac.temperatura_atual
        })
    except Exception as e:
        print(f"Erro no temp-down: {e}")
        return jsonify({"status": "erro", "temperatura": "--"}), 500

@views_bp.route('/api/ac/toggle', methods=['POST'])
def ac_toggle():
    try:
        estado = current_app.controle_ac.ligar_desligar()
        return jsonify({"status": "ok", "ligado": estado})
    except Exception as e:
        print(f"Erro no toggle AC: {e}")
        return jsonify({"status": "erro", "ligado": False}), 500

@views_bp.route('/api/vent/toggle', methods=['POST'])
def toggle_vent():
    try:
        estado = current_app.ventilador.toggle()
        return jsonify({"status": "ok", "ligado": estado})
    except Exception as e:
        print(f"Erro no toggle vent: {e}")
        return jsonify({"status": "erro", "ligado": False}), 500

@views_bp.route('/api/tomada/toggle', methods=['POST'])
def toggle_tomada():
    try:
        estado = current_app.tomada.toggle()
        return jsonify({"status": "ok", "ligado": estado})
    except Exception as e:
        print(f"Erro no toggle tomada: {e}")
        return jsonify({"status": "erro", "ligado": False}), 500

@views_bp.route('/api/ext/temperatura')
def temperatura_externa():
    global last_known_temp
    try:
        # Coordenadas de Recife
        url = "https://api.open-meteo.com/v1/forecast?latitude=-8.05&longitude=-34.88&current_weather=true"
        response = requests.get(url, timeout=2)
        response.raise_for_status()
        data = response.json()
        temp_ext = data["current_weather"]["temperature"]
        last_known_temp = str(temp_ext)
        return jsonify({"temperatura": temp_ext})
    except Exception as e:
        if last_known_temp != "--":
            return jsonify({"temperatura": f"{last_known_temp} (offline)"})
        return jsonify({"temperatura": "--"})

@views_bp.route('/api/ac/status')
def ac_status():
    try:
        temp_int = current_app.controle_ac.obter_temperatura_ambiente()
        ligado = current_app.controle_ac.ligado
        temp_atual = current_app.controle_ac.temperatura_atual
    except Exception as e:
        print(f"Erro ao ler status do AC: {e}")
        temp_int = "--"
        ligado = False
        temp_atual = "--"
        
    return jsonify({
        "ligado": ligado,
        "temperatura_atual": temp_atual,
        "temperatura_interna": temp_int
    })

@views_bp.route('/api/vent/status')
def vent_status():
    try:
        ligado = current_app.ventilador.ligado
    except Exception as e:
        print(f"Erro ao ler status do vent: {e}")
        ligado = False
        
    return jsonify({
        "ligado": ligado
    })

@views_bp.route('/api/tomada/status')
def tomada_status():
    try:
        ligado = current_app.tomada.ligado
    except Exception as e:
        print(f"Erro ao ler status da tomada: {e}")
        ligado = False
        
    return jsonify({
        "ligado": ligado
    })