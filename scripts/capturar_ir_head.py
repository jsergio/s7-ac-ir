"""Captura o ir_head atual do Hub IR.
1. Rode este script
2. Quando ele disser 'AGUARDANDO...', aperte um botão do controle remoto do AC apontando pro Hub
3. O script captura o código IR recebido e mostra o head
"""
import tinytuya
import json
import time

ID   = "ebe5d9ddb4ba033b3dmpx6"
IP   = "192.168.3.162"
KEY  = "OO{N}yM@+=yos9HF"

print("🔌 Conectando ao Hub IR...")
dev = tinytuya.OutletDevice(ID, IP, KEY, version=3.4)
dev.set_socketTimeout(10)  # Timeout longo para esperar sinal IR

# Limpa buffer
dev.status()
time.sleep(0.5)

print("\n📡 AGUARDANDO SINAL IR...")
print("👉 Aponte o controle remoto do AC para o Hub e APERTE UM BOTÃO")
print("   (ligar, desligar, ou qualquer botão)\n")

# Escuta por updates do Hub (quando recebe IR, envia como DPS update)
for tentativa in range(30):  # Tenta por 30 segundos
    try:
        data = dev.receive()
        if data and data.get("dps"):
            print(f"📥 Dados recebidos: {json.dumps(data, indent=2)}")
            
            # O Hub reporta sinais IR recebidos no DPS 201 ou 202
            for dps_key in ["201", "202"]:
                if dps_key in data["dps"]:
                    valor = data["dps"][dps_key]
                    if isinstance(valor, str):
                        try:
                            parsed = json.loads(valor)
                            if "head" in parsed:
                                print(f"\n🎯 IR HEAD CAPTURADO: {parsed['head']}")
                            if "key1" in parsed:
                                print(f"🔑 KEY1 (código IR): {parsed['key1']}")
                            print(f"\n📋 Dados completos: {json.dumps(parsed, indent=2)}")
                        except json.JSONDecodeError:
                            print(f"Valor bruto DPS {dps_key}: {valor}")
            break
        else:
            if tentativa % 5 == 0:
                print(f"   ... esperando sinal IR ({30-tentativa}s restantes)")
    except Exception as e:
        if "timeout" not in str(e).lower():
            print(f"Erro: {e}")

else:
    print("\n⏰ Timeout - nenhum sinal IR recebido.")
    print("   Certifique-se de apontar o controle remoto PARA O HUB (não para o AC)")
