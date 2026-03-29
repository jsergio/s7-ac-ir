import requests
import time

BASE_URL = "http://localhost:8077/api"

endpoints = [
    ("GET", "/ac/status"),
    ("GET", "/vent/status"),
    ("GET", "/tomada/status"),
    ("GET", "/ext/temperatura"),
    ("POST", "/ac/toggle"),
    ("POST", "/vent/toggle"),
    ("POST", "/tomada/toggle"),
]

print("==================================================")
print("🚀 TESTE DE PERFORMANCE E CONECTIVIDADE DA API V6")
print("==================================================")

for method, path in endpoints:
    url = BASE_URL + path
    start_time = time.time()
    try:
        if method == "GET":
            response = requests.get(url, timeout=15)
        else:
            response = requests.post(url, timeout=15)
        
        elapsed = (time.time() - start_time) * 1000
        status_color = "✅" if response.status_code == 200 else "❌"
        
        print(f"{status_color} [{method}] {path:<20} - HTTP {response.status_code} ({elapsed:.2f}ms)")
        try:
            print(f"    ↳ Resposta: {response.json()}")
        except:
            print(f"    ↳ Resposta RAW: {response.text}")
            
    except Exception as e:
        print(f"❌ [{method}] {path:<20} - HTTP ERROR ({elapsed:.2f}ms)")
        print(f"    ↳ Causa: Falha de Timeout ou Conexão ({e})")
        
print("==================================================")
print("Verificação Concluída.")
