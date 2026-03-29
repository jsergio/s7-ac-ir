import time
import tinytuya
from app.loader import load_settings

def capturar():
    config = load_settings()
    cfg = config['gateway']['hub_ir']
    
    d = tinytuya.Device(cfg['id'], cfg['ip'], cfg['key'])
    d.set_version(3.3)
    
    print(f"--- 📡 MODO APRENDIZADO V2: {cfg['nome']} ---")
    
    # 1. Resetar o estado de aprendizado (Enviar comando de "Study")
    # Para muitos Hubs Nova Digital, o DPS 201 com "0" ou "study" inicia o modo
    print("Iniciando modo de estudo...")
    payload = d.generate_payload(tinytuya.CONTROL, {"201": "study"})
    d.send(payload)
    
    time.sleep(1) # Tempo para o Hub respirar

    print("👂 ESCUTANDO... Aponte o controle e aperte o botão AGORA!")
    print("(Tente manter o botão pressionado por 1 segundo)")

    start_time = time.time()
    while (time.time() - start_time) < 20:  # Janela de 20 segundos
        data = d.status()
        
        # Verificamos tanto o DPS 201 quanto o 202 (comum em alguns modelos)
        dps = data.get('dps', {})
        if dps.get('201') and dps['201'] != "study":
            print(f"\n✅ SUCESSO! Código capturado no DPS 201:\n")
            print(dps['201'])
            return
        elif dps.get('202'):
            print(f"\n✅ SUCESSO! Código capturado no DPS 202:\n")
            print(dps['202'])
            return
        
        time.sleep(0.5)
        print(".", end="", flush=True)

    print("\n❌ Nada capturado. Se a luz do Hub não piscou, tente o seguinte:")
    print("1. Coloque o controle MUITO perto do Hub (5cm).")
    print("2. Verifique se a Key no settings.toml está correta.")

if __name__ == "__main__":
    capturar()