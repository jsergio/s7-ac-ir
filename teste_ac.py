import tinytuya
import json
import time
from app.loader import load_settings

def testar_ar():
    config = load_settings()
    cfg = config['ac']

    hub = tinytuya.OutletDevice(cfg['id'], cfg['ip'], cfg['key'], version=3.4)
    hub.set_socketTimeout(3)

    print(f"--- ❄️ TESTE DE AR (Fujitsu via IR) ---")
    print(f"Hub: {cfg['ip']}")

    # 1. Testar conexão com status
    print("\n🔍 Testando conexão...")
    t0 = time.time()
    status = hub.status()
    elapsed = (time.time() - t0) * 1000
    
    if isinstance(status, dict) and 'Error' in status:
        print(f"❌ Hub OFFLINE ({elapsed:.0f}ms): {status.get('Error')}")
        print("💡 Rode: poetry run python scripts/diagnostico_ac.py")
        return
    
    temp = status.get("dps", {}).get("1", "?")
    print(f"✅ Hub ONLINE ({elapsed:.0f}ms) - Sensor: {temp}")

    # 2. Enviar comando IR (Ligar em 22°C)
    ir_head = cfg['ir_head']
    codigo_ligar_22 = "001$%008028C60008087F900C868008000000047C@^"
    
    comando = json.dumps({
        "control": "send_ir",
        "head": ir_head,
        "key1": codigo_ligar_22,
        "type": 0,
        "delay": 300,
    })

    print(f"\n📡 Enviando: LIGAR 22°C...")
    # Nova conexão para o envio (tinytuya fecha socket após status)
    hub2 = tinytuya.OutletDevice(cfg['id'], cfg['ip'], cfg['key'], version=3.4)
    hub2.set_socketTimeout(3)
    
    t0 = time.time()
    payload = hub2.generate_payload(tinytuya.CONTROL, {"201": comando})
    resposta = hub2.send(payload)
    elapsed = (time.time() - t0) * 1000

    if isinstance(resposta, dict) and 'Error' in resposta:
        print(f"❌ Falha IR ({elapsed:.0f}ms): {resposta.get('Error')}")
    else:
        print(f"✅ IR Enviado ({elapsed:.0f}ms): {resposta}")

    # 3. Desligar após 3 segundos
    print("\n⏳ Aguardando 3s para desligar...")
    time.sleep(3)
    
    codigo_desligar = "001$%003828C600080840BF@^"
    comando_off = json.dumps({
        "control": "send_ir",
        "head": ir_head,
        "key1": codigo_desligar,
        "type": 0,
        "delay": 300,
    })

    hub3 = tinytuya.OutletDevice(cfg['id'], cfg['ip'], cfg['key'], version=3.4)
    hub3.set_socketTimeout(3)
    
    t0 = time.time()
    payload_off = hub3.generate_payload(tinytuya.CONTROL, {"201": comando_off})
    resposta_off = hub3.send(payload_off)
    elapsed = (time.time() - t0) * 1000
    
    if isinstance(resposta_off, dict) and 'Error' in resposta_off:
        print(f"❌ Falha desligar ({elapsed:.0f}ms): {resposta_off.get('Error')}")
    else:
        print(f"✅ Desligado ({elapsed:.0f}ms): {resposta_off}")

if __name__ == "__main__":
    testar_ar()