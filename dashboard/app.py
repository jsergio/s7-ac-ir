import os
import sys
import signal
import time
import threading
from pathlib import Path
from flask import Flask

# Configuração de PATH para manter a arquitetura modular
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app.domain.devices import ControleAC, TomadaSmart
from app.routes.views import views_bp

def background_poller(app):
    """Daemon — lê temperatura do Hub AC a cada 15s."""
    time.sleep(5) 
    while True:
        try:
            if hasattr(app, 'controle_ac'):
                app.controle_ac.atualizar_status_background()
        except Exception as e:
            print(f"⚠️ Erro no Poller: {e}")
        time.sleep(15)

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')

    # DADOS VALIDADOS NO TESTE_AC.PY (HARDCODE)
    config_ac = {
        "id": "ebe5d9ddb4ba033b3dmpx6",
        "ip": "192.168.3.162",
        "key": "OO{N}yM@+=yos9HF",
        "version": 3.4,
        "ir_head": "010f06000000000005000f002f007d003f07d0",
        "dp_index_ir": 201
    }

    config_vent = {
        "id": "ebadc7e891dda09114tpai",
        "ip": "192.168.3.247",
        "key": "a00#ckS<GC?O<1ny",
        "version": 3.5
    }

    config_tomada = {
        "id": "eb687cb635b91df65cxrnc",
        "ip": "192.168.3.219",
        "key": "@/CwuoqWLHglmV:.",
        "version": 3.4
    }

    try:
        # Inicialização dos objetos
        app.controle_ac = ControleAC(config=config_ac)
        app.ventilador = TomadaSmart(config=config_vent, state_key="ventilador_ligado")
        app.tomada = TomadaSmart(config=config_tomada, state_key="tomada_ligada")

        # Inicia Poller
        threading.Thread(target=background_poller, args=(app,), daemon=True).start()
        
        # Teste de Sanidade no Console
        temp_inicial = app.controle_ac.get_temp()
        print(f"✅ Dispositivos inicializados. Sensor AC: {temp_inicial}°C")

    except Exception as e:
        print(f"❌ Erro na inicialização: {e}")

    app.register_blueprint(views_bp)
    return app

if __name__ == "__main__":
    PORTA = 8077
    signal.signal(signal.SIGINT, lambda s, f: sys.exit(0))

    # Limpeza de processos zumbis
    import subprocess
    try:
        result = subprocess.run(["lsof", "-nP", f"-iTCP:{PORTA}", "-t"],
                                capture_output=True, text=True, timeout=3)
        for pid in result.stdout.strip().split("\n"):
            if pid and pid != str(os.getpid()):
                os.kill(int(pid), 9)
                print(f"🧹 Porta {PORTA} liberada (PID {pid}).")
    except Exception:
        pass

    s7_app = create_app()

    print(f"\n--- 🚀 S7 SMART HOME SERVER ---")
    print(f"Acesse: http://192.168.3.236:{PORTA}")
    print(f"-------------------------------\n")

    s7_app.run(host="0.0.0.0", port=PORTA, debug=True, use_reloader=False)