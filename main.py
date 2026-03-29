from app.loader import load_settings
from app.core import FanPlug, IRHub

def main():
    try:
        config = load_settings()
        print(f"--- {config['info']['projeto']} ---")

        # Instanciando
        ventilador = FanPlug(config['devices']['ventilador'])
        hub_ir = IRHub(config['gateway']['hub_ir'])

        # Teste de Conexão
        print("\n🔍 Testando conexão...")
        
        v_status = ventilador.get_status()
        print(f"[{ventilador.nome}] ONLINE: {'✅' if 'dps' in v_status else '❌'}")

        ir_status = hub_ir.get_status()
        print(f"[{hub_ir.nome}] ONLINE: {'✅' if 'dps' in ir_status else '❌'}")

    except Exception as e:
        print(f"❌ Falha no sistema: {e}")

if __name__ == "__main__":
    main()