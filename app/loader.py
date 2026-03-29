import os
import toml
import json
from pathlib import Path

# Descobre o caminho absoluto do diretório raiz do projeto (um nível acima de app/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(BASE_DIR, "config")
STATE_FILE = os.path.join(CONFIG_DIR, "state.json")

def load_settings():
    """Carrega as configurações do arquivo TOML na pasta config."""
    # Garante que o TOML seja encontrado via caminho absoluto
    config_path = Path(os.path.join(CONFIG_DIR, "settings.toml"))
    
    if not config_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {config_path.absolute()}")
    
    return toml.load(config_path)

def load_state():
    """Carrega o estado salvo ou retorna defaults."""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Erro ao ler state.json: {e}")
    return {}

def save_state(state_data):
    """Salva o estado parcial em state.json fazendo merge com o existente."""
    try:
        current_state = load_state()
        current_state.update(state_data)
        with open(STATE_FILE, "w") as f:
            json.dump(current_state, f, indent=4)
    except Exception as e:
        print(f"Erro ao salvar state.json: {e}")