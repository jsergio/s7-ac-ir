# app/controle_ac.py
import json

import tinytuya  # type: ignore


class ControleAC:
    def __init__(self, config):
        self.config = config
        self.hub_id = config["device_id"]
        self.hub_ip = config["device_ip"]
        self.hub_key = config["local_key"]
        self.ir_head = config["ir_head"]
        self.dp_index_ir = str(config["dp_index_ir"])

        # ✅ Correção: versão passada diretamente no construtor
        self.d = tinytuya.OutletDevice(
            dev_id=self.hub_id,
            address=self.hub_ip,
            local_key=self.hub_key,
            version=self.config["protocol_version"],
        )
        # Não precisa de set_version()

        self.ligado = False
        self.temperatura_atual = 24
        print("✅ Controle AC iniciado.")

    def _enviar_comando_ir(self, key1):
        try:
            comando_dict = {
                "control": "send_ir",
                "head": self.ir_head,
                "key1": key1,
                "type": 0,
                "delay": 300,
            }
            comando_json = json.dumps(comando_dict)
            payload = self.d.generate_payload(
                tinytuya.CONTROL, {self.dp_index_ir: comando_json}
            )
            resposta = self.d.send(payload)
            print(f"📤 Enviado IR: {key1[:20]}... → Resposta: {resposta}")
            return True
        except Exception as e:
            print(f"❌ Erro ao enviar IR: {e}")
            return False

    # --- 📋 COMANDOS IR EXTRAÍDOS DO SEU ÚLTIMO LOG ---
    CODIGOS_IR = {
        "desligar": "001$%003828C600080840BF@^",
        "cool": {
            18: "001$%008028C60008087F900C848008000000047E@^",
            19: "001$%008028C60008087F900C8C80080000000476@^",
            20: "001$%008028C60008087F900C828008000000047A@^",
            21: "001$%008028C60008087F900C8A80080000000472@^",
            22: "001$%008028C60008087F900C868008000000047C@^",
            23: "001$%008028C60008087F900C8E80080000000474@^",
            24: "001$%008028C60008087F900C868008000000047C@^",
            99: "001$%008028C60008087F900C8E80080000000474@^",  # Seu "ligar_22" padrão
        },
        "cool_fan": {
            "auto": "001$%008028C60008087F900C868008000000047C@^",
            "low": "001$%008028C60008087F900C0680C8000000043C@^",
            "medium": "001$%008028C60008087F900C06804800000004BC@^",
            "high": "001$%008028C60008087F900C068088000000047C@^",
        },
    }

    # --- 🔌 COMANDOS PÚBLICOS ---
    def desligar(self):
        sucesso = self._enviar_comando_ir(self.CODIGOS_IR["desligar"])
        if sucesso:
            self.ligado = False
        return sucesso

    def ligar_em_22(self):
        sucesso = self._enviar_comando_ir(self.CODIGOS_IR["cool"][99])
        if sucesso:
            self.ligado = True
            self.temperatura_atual = 22
        return sucesso

    def ligar_em(self, temp):
        if temp in self.CODIGOS_IR["cool"]:
            sucesso = self._enviar_comando_ir(self.CODIGOS_IR["cool"][temp])
            if sucesso:
                self.ligado = True
                self.temperatura_atual = temp
            return sucesso
        return False

    def modo_fan_auto(self):
        return self._enviar_comando_ir(self.CODIGOS_IR["cool_fan"]["auto"])

    def modo_fan_low(self):
        return self._enviar_comando_ir(self.CODIGOS_IR["cool_fan"]["low"])

    def modo_fan_medium(self):
        return self._enviar_comando_ir(self.CODIGOS_IR["cool_fan"]["medium"])

    def modo_fan_high(self):
        return self._enviar_comando_ir(self.CODIGOS_IR["cool_fan"]["high"])

    def temp_up(self):
        if self.ligado and self.temperatura_atual < 24:  # ← Aumentado para 24
            self.temperatura_atual += 1
            return self.ligar_em(self.temperatura_atual)
        return False

    def temp_down(self):
        if self.ligado and self.temperatura_atual > 18:  # ← Diminuído para 18
            self.temperatura_atual -= 1
            return self.ligar_em(self.temperatura_atual)
        return False

    def obter_temperatura_ambiente(self):
        try:
            dados = self.d.status()
            temp_ambiente = dados.get("dps", {}).get("1")
            if temp_ambiente:
                return round(float(temp_ambiente), 1)
            return None
        except Exception as e:
            print(f"❌ Erro ao ler temperatura: {e}")
            return None
