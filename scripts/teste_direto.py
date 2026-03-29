"""Teste direto (sem Flask) — valida se os devices respondem a toggle/IR."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tinytuya

DEVICES = {
    "Hub AC": {
        "id": "ebe5d9ddb4ba033b3dmpx6",
        "ip": "192.168.3.162",
        "key": "OO{N}yM@+=yos9HF",
        "version": 3.4,
    },
    "Ventilador": {
        "id": "ebadc7e891dda09114tpai",
        "ip": "192.168.3.247",
        "key": "a00#ckS<GC?O<1ny",
        "version": 3.5,
    },
    "Tomada": {
        "id": "eb687cb635b91df65cxrnc",
        "ip": "192.168.3.219",
        "key": "@/CwuoqWLHglmV:.",
        "version": 3.4,
    },
}

print("=" * 50)
print("🧪 TESTE DIRETO (SEM FLASK)")
print("=" * 50)

for name, cfg in DEVICES.items():
    print(f"\n--- {name} ({cfg['ip']}) ---")
    
    # Teste 1: Status
    dev = tinytuya.OutletDevice(cfg["id"], cfg["ip"], cfg["key"], version=cfg["version"])
    dev.set_socketTimeout(2)
    t0 = time.time()
    status = dev.status()
    elapsed = (time.time() - t0) * 1000
    
    if isinstance(status, dict) and 'Error' in status:
        print(f"  ❌ STATUS: {elapsed:.0f}ms → {status.get('Error')}")
    else:
        dps1 = status.get("dps", {}).get("1")
        print(f"  ✅ STATUS: {elapsed:.0f}ms → DPS1={dps1}")
    
    # Teste 2: Toggle (vent/tomada)
    if name != "Hub AC":
        dev2 = tinytuya.OutletDevice(cfg["id"], cfg["ip"], cfg["key"], version=cfg["version"])
        dev2.set_socketTimeout(2)
        t0 = time.time()
        try:
            # Lê status, cria novo dev, envia toggle
            if dps1:
                dev2.turn_off(switch=1)
                action = "turn_off"
            else:
                dev2.turn_on(switch=1)
                action = "turn_on"
            elapsed = (time.time() - t0) * 1000
            print(f"  ✅ TOGGLE ({action}): {elapsed:.0f}ms")
            
            # Reverte
            time.sleep(0.5)
            dev3 = tinytuya.OutletDevice(cfg["id"], cfg["ip"], cfg["key"], version=cfg["version"])
            dev3.set_socketTimeout(2)
            if dps1:
                dev3.turn_on(switch=1)
            else:
                dev3.turn_off(switch=1)
            print(f"  ↩️  Revertido")
        except Exception as e:
            elapsed = (time.time() - t0) * 1000
            print(f"  ❌ TOGGLE: {elapsed:.0f}ms → {e}")

print("\n" + "=" * 50)
print("✅ Teste direto concluído.")
