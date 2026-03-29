import sys
import os

sys.path.append(os.getcwd())
from app.loader import load_settings
from app.domain.devices import ControleAC

settings = load_settings()
ac = ControleAC(settings['ac'])

print("Testando status...")
st = ac.obter_temperatura_ambiente()
print("Temperatura ambiente retornada:", st)

print("Testando ligar/desligar...")
res = ac.ligar_desligar()
print("Ligar/Desligar retornou:", res)
