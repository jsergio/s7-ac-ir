import tinytuya
import sys
import toml
import os

CONFIG_PATH = "config/settings.toml"

TARGETS = {
    "ac": {
        "id": "ebe5d9ddb4ba033b3dmpx6", 
        "key": "OO{N}yM@+=yos9HF",
        "version": 3.4
    },
    "ventilador": {
        "id": "ebadc7e891dda09114tpai", 
        "key": "a00#ckS<GC?O<1ny",
        "version": 3.5
    },
    "tomada": {
        "id": "eb687cb635b91df65cxrnc", 
        "key": "@/CwuoqWLHglmV:.",
        "version": 3.4
    }
}

print(f"==================================================")
print(f"🔍 DIAGNÓSTICO E AUTO-PATCH - S7 SMART HOME 🚀")
print(f"==================================================")
print("Aguarde até 20 segundos enquanto sondamos os broadcasts UDP...")
print("Dispositivos procurados: Hub AC e Ventilador T34\n")

try:
    # Removemos o retries=3 para focar compatibilidade pura com a versão tinytuya local
    devices = tinytuya.deviceScan()
    
    encontrados = []
    
    for ip, data in devices.items():
        dev_id = data.get('id', '')
        
        for name, tgt in TARGETS.items():
            if dev_id == tgt['id']:
                print(f"✅ Dispositivo '{name.upper()}' encontrado no IP: {ip}")
                
                # DIAGNÓSTICO DE CHAVE
                dev = tinytuya.OutletDevice(dev_id, ip, tgt['key'], version=tgt['version'])
                dev.set_socketTimeout(2)
                status = dev.status()
                
                if isinstance(status, dict) and 'Error' in status:
                    err = status.get('Error')
                    print(f"❌ Falha de Chave/Comunicação no IP {ip}. Detalhe: {err}")
                    print(f"   ► O IP está CLARAMENTE correto, mas a Chave (Local Key) {tgt['key'][:4]}*** foi REJEITADA pela tomada.")
                else:
                    print(f"🔐 Chave validada com sucesso! Conexão bidirecional perfeita.")
                    
                    # AUTO-PATCH NO TOML
                    if os.path.exists(CONFIG_PATH):
                        with open(CONFIG_PATH, "r") as f:
                            cfg = toml.load(f)
                        if name in cfg:
                            cfg[name]['ip'] = ip
                            with open(CONFIG_PATH, "w") as f:
                                toml.dump(cfg, f)
                            print(f"📝 Auto-Patch: IP do [{name}] atualizado nativamente no settings.toml para {ip}")
                            encontrados.append(name)
                print() # Quebra de linha visual

    faltantes = set(TARGETS.keys()) - set(encontrados)
    if faltantes:
        print(f"\n❌ ATENÇÃO: Dispositivos não encontrados na subnet atual: {', '.join(faltantes)}")

except Exception as e:
    print(f"❌ Erro crítico: {e}")
    sys.exit(1)
