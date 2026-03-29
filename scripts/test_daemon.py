import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import time
from dashboard.app import create_app
import traceback

print("=== STARTING TEST ===")
try:
    app = create_app()
    print("App created successfully.")
except Exception as e:
    print("App creation failed:")
    traceback.print_exc()

print("\n=== TESTING POLL ===")
try:
    app.controle_ac.atualizar_status_background()
    print("Temp interna:", app.controle_ac.obter_temperatura_ambiente())
except Exception as e:
    print("Poller failed:")
    traceback.print_exc()

print("\n=== TESTING VENTILADOR TOGGLE ===")
try:
    print("Vent status:", app.ventilador.toggle())
except Exception as e:
    print("Ventilador toggle failed:")
    traceback.print_exc()

print("\n=== TESTING TOMADA TOGGLE ===")
try:
    print("Tomada status:", app.tomada.toggle())
except Exception as e:
    print("Tomada toggle failed:")
    traceback.print_exc()
